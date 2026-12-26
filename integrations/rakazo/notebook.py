"""Small offline desktop app used inside the separate X display. Runs inside bubblewrap."""

import calendar
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path("/work")
APPEARANCE = Path("/app/appearance")
DB = ROOT / "board.json"
COLUMNS = ("待办", "进行中", "已完成")


def program(name):
    extra = Path("/optional/bin") / name
    return str(extra) if extra.is_file() else shutil.which(name)


def write_atomic(file, text):
    with tempfile.NamedTemporaryFile("w", dir=ROOT, delete=False) as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, file)


def markdown(data):
    lines = ["# Hive Desk", ""]
    for i, title in enumerate(COLUMNS):
        lines += ["## " + title, ""]
        for task in data["tasks"]:
            if task["state"] == i:
                lines.append(
                    ("- [x] " if i == 2 else "- [ ] ")
                    + task["title"]
                    + (" · " + task["date"] if task["date"] else "")
                )
        lines.append("")
    return "\n".join(lines + ["## 笔记", "", data["note"], ""])


# Keep the model and export usable in headless tests without a display.
def load_gtk():
    global Gtk, Gdk, GLib, Pango
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gdk, GLib, Gtk, Pango


def start():
    load_gtk()
    if program("fluxbox"):
        config = Path.home() / ".fluxbox"
        config.mkdir(exist_ok=True)
        (config / "init").write_text("session.screen0.toolbar.visible: false\n")
        subprocess.Popen(
            [program("fluxbox"), "-rc", str(config / "init")],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        time.sleep(0.45)
    Desk()
    Gtk.main()


def theme(dark):
    # The two neutral ramps correspond to the Sand light and dark surfaces.
    bg, card, ink, muted, line, lane, soft, hover, accent, done, shadow = (
        (
            "#161616",
            "#272727",
            "#f5f5f5",
            "#ababaf",
            "#373737",
            "#1e1e1e",
            "#323232",
            "#3b3b3b",
            "#68acff",
            "#59c39c",
            0.18,
        )
        if dark
        else (
            "#fafafa",
            "#ffffff",
            "#1a1a1b",
            "#727277",
            "#e4e4e6",
            "#f1f1f2",
            "#ededee",
            "#e5e5e7",
            "#1874e8",
            "#138660",
            0.045,
        )
    )
    return f"""
    * {{font-family: "Ubuntu", "Noto Sans CJK SC", sans-serif; font-size:14px; color:{ink}; outline-offset:-2px;}}
    window, .background {{background:{bg};}}
    button, entry, textview, list, row, scrollbar, viewport {{background:transparent; border:0; padding:0; margin:0;
      min-height:0; min-width:0; box-shadow:none; text-shadow:none; -gtk-icon-shadow:none;}}
    button {{border-radius:18px; transition:background-color 140ms ease;}}
    button:hover {{background:{hover};}}
    button:active {{background:{line};}}
    button:focus {{outline:2px solid {accent};}}
    .muted, .secondary *, .secondary, .subtle * {{color:{muted};font-size:13px;}}
    .title {{font-weight:600;font-size:22px;letter-spacing:-.5px;}}
    .heading {{font-size:15px;font-weight:600;}}
    .small, .small * {{font-size:12px;}}
    .accent {{color:{accent};}}
    .ok {{color:{done};}}
    .danger, .danger * {{color:#de514c;}}
    .rail {{background:{soft}; border-radius:22px;}}
    .selected, .card, .sheet, .outline {{background:{card};border:1px solid {line};
        box-shadow:0 2px 4px rgba(0,0,0,{shadow});border-radius:15px;}}
    .selected,.outline {{border-radius:19px;}}
    .selected * {{font-weight:600;}}
    .lane {{background:{lane};border-radius:20px;}}
    .primary {{background:{ink};border-radius:22px;}}
    .primary * {{color:{bg};font-weight:600;}}
    .primary:hover {{background:alpha({ink},.85);}}
    .count {{font-size:12px;color:{muted};background:alpha({muted},.11);border-radius:10px;}}
    .status {{background:transparent;border:2px solid {muted};border-radius:50%;min-width:0;min-height:0;}}
    .working {{border-color:{accent};background:linear-gradient(to right,{accent} 50%,transparent 50%);}}
    .complete {{background:{done};border:0;}}
    .complete * {{color:{card};font-size:12px;font-weight:bold;}}
    .task * {{font-size:15px;font-weight:500;}}
    .task:hover {{background:transparent;}}
    .task:hover * {{color:{accent};}}
    .action {{background:{soft};border-radius:16px;}}
    .action * {{font-size:13px;}}
    .empty {{border:1px dashed alpha({muted},.35);border-radius:14px;}}
    .empty * {{color:{muted};}}
    .bar {{background:{line}; border-radius:4px;}}
    .progress {{background:{accent};border-radius:4px;}}
    .finished {{background:{done};border-radius:4px;}}
    .divider {{background:{line};}}
    .sheet {{border-radius:22px;}}
    .shade {{background:rgba(0,0,0,.30);}}
    entry {{background:{bg};border:1px solid {line};border-radius:13px;padding:0 12px;font-size:16px;}}
    entry:focus {{border-color:{accent};box-shadow:0 0 0 2px alpha({accent},.13);}}
    textview text {{background:{card};color:{ink};font-size:16px;caret-color:{ink};}}
    selection {{background:alpha({accent},.28);color:{ink};}}
    .day {{background:{card};border:1px solid {line}; border-radius:12px;}}
    .today {{border:1px solid {accent};background:alpha({accent},.10);}}
    .today *, .due * {{color:{accent};font-weight:600;}}
    scrollbar slider {{background:alpha({muted},.5);border-radius:3px;min-width:5px;min-height:18px;}}
    """


def style(widget, classes):
    for name in classes.split():
        widget.get_style_context().add_class(name)
    return widget


def put(parent, widget, x, y, w, h, classes=""):
    style(widget, classes)
    widget.set_size_request(w, h)
    parent.put(widget, x, y)
    return widget


def panel(parent, x, y, w, h, classes=""):
    frame = put(parent, Gtk.Box(), x, y, w, h, classes)
    content = Gtk.Fixed()
    frame.add(content)
    return content


def label(parent, text, x, y, w, h, classes="", align=0):
    widget = Gtk.Label(label=text, xalign=align)
    widget.set_ellipsize(Pango.EllipsizeMode.END)
    return put(parent, widget, x, y, w, h, classes)


def button(parent, title, x, y, w, h, action, classes="", icon=None, tip=None):
    widget = put(parent, Gtk.Button(), x, y, w, h, classes)
    row = Gtk.Box(spacing=7, halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
    if icon:
        row.add(Gtk.Image.new_from_icon_name(icon + "-symbolic", Gtk.IconSize.MENU))
    if title:
        if "task" in classes:
            row.set_halign(Gtk.Align.START)
        text = Gtk.Label(label=title)
        text.set_ellipsize(Pango.EllipsizeMode.END)
        text.set_max_width_chars(max(2, int((w - (26 if icon else 0)) / 9)))
        row.pack_start(text, True, True, 0)
    if tip:
        widget.get_accessible().set_name(tip)
        widget.set_tooltip_text(tip)
    widget.add(row)
    widget.connect("clicked", lambda *_: action())
    return widget


class Desk:
    def __init__(self):
        Gdk.set_program_class("Hive Desk")
        self.win = Gtk.Window(title="Hive Desk", decorated=False, resizable=False)
        self.win.move(0, 0)
        self.win.set_default_size(960, 600)
        self.win.connect("delete-event", lambda *_: True)
        self.win.connect("key-press-event", self.shortcut)
        self.css = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), self.css, 800)
        self.stage = Gtk.Fixed()
        self.win.add(self.stage)
        self.data = json.loads(DB.read_text()) if DB.exists() else {"tasks": [], "note": ""}
        if not DB.exists():
            self.save()
        self.today = datetime.date.today()
        self.month = self.today.replace(day=1)
        self.page = 0
        self.modal = None
        self.editor = None
        self.terminal = None
        self.flags = None
        self.appearance()
        GLib.timeout_add(95, self.appearance)
        self.win.show_all()
        self.win.present()

    def appearance(self):
        signal = APPEARANCE
        flags = (signal.read_bytes() or b"\x00")[0] if signal.exists() else 0
        if flags == self.flags:
            return True
        language_changed = self.flags is None or (flags ^ self.flags) & 2
        if language_changed and self.modal:
            return True
        self.flags = flags
        self.css.load_from_data(theme(flags & 1).encode())
        Gtk.Settings.get_default().set_property("gtk-enable-animations", not flags & 4)
        if language_changed:
            self.build()
        return True

    def t(self, en, zh):
        return zh if self.flags & 2 else en

    def save(self):
        write_atomic(DB, json.dumps(self.data, ensure_ascii=False, indent=2) + "\n")

    def shortcut(self, window, event):
        if event.keyval == Gdk.KEY_Escape:
            self.request_close()
            return True
        if self.editor and event.keyval in (Gdk.KEY_Tab, Gdk.KEY_ISO_Left_Tab):
            controls = [w for w in self.editor["controls"] if w.get_visible() and w.get_sensitive()]
            back = event.keyval == Gdk.KEY_ISO_Left_Tab or event.state & Gdk.ModifierType.SHIFT_MASK
            focus = window.get_focus()
            idx = controls.index(focus) if focus in controls else (0 if back else -1)
            controls[(idx + (-1 if back else 1)) % len(controls)].grab_focus()
            return True
        if event.state & Gdk.ModifierType.CONTROL_MASK:
            if event.keyval == Gdk.KEY_n:
                if not self.modal:
                    self.edit()
                return True
            if event.keyval == Gdk.KEY_s:
                if self.editor:
                    self.editor["submit"]()
                elif not self.modal:
                    self.export()
                return True
        return False

    def export(self):
        self.save()
        with tempfile.NamedTemporaryFile("w", prefix="Hive-", suffix=".md", dir=ROOT, delete=False) as out:
            out.write(markdown(self.data))
        self.status.set_text(self.t("Exported", "已导出") + "   /   " + Path(out.name).name)

    def build(self):
        for child in self.stage.get_children():
            child.destroy()
        t = self.t
        self.tabs = panel(self.stage, 24, 26, 282, 44, "rail")
        if program("xterm") and program("fluxbox"):
            button(
                self.stage,
                t("Terminal", "终端"),
                685,
                28,
                115,
                40,
                self.open_terminal,
                "outline",
                "utilities-terminal",
            )
        button(self.stage, t("New task", "新建任务"), 810, 28, 126, 40, self.edit, "primary", "list-add")
        self.stack = put(self.stage, Gtk.Stack(), 0, 85, 960, 455)
        self.stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.stack.set_transition_duration(175)
        self.pages = [Gtk.Fixed() for _ in range(3)]
        for i, page in enumerate(self.pages):
            self.stack.add_named(page, str(i))
        panel(self.stage, 24, 542, 912, 1, "divider")
        label(self.stage, "✓", 26, 549, 20, 42, "ok")
        self.status = label(
            self.stage, t("Saved on this computer", "已保存在本机"), 48, 549, 565, 42, "muted"
        )
        button(
            self.stage,
            t("Export Markdown", "导出 Markdown"),
            754,
            551,
            182,
            36,
            self.export,
            "outline",
            "document-save",
        )
        self.show(self.page)
        self.stage.show_all()

    def show(self, index):
        t = self.t
        self.page = index
        self.status.set_text(t("Saved on this computer", "已保存在本机"))
        for child in self.tabs.get_children():
            child.destroy()
        for i, title in enumerate(t(("Board", "Notes", "Calendar"), ("看板", "笔记", "日历"))):
            button(
                self.tabs,
                title,
                4 + i * 92,
                4,
                90,
                36,
                lambda n=i: self.show(n),
                "selected" if i == index else "secondary",
            )
        self.tabs.show_all()
        page = self.pages[index]
        for child in page.get_children():
            child.destroy()
        [self.board, self.note, self.dates][index](page)
        page.show_all()
        self.stack.set_visible_child(page)
        if index == 1:
            self.field.grab_focus()

    def open_terminal(self):
        if not self.terminal or self.terminal.poll() is not None:
            self.terminal = subprocess.Popen(
                [
                    program("xterm"),
                    "-geometry",
                    "80x22+80+60",
                    "-bg",
                    "#19191a",
                    "-fg",
                    "#f1f1f1",
                    "-fa",
                    "DejaVu Sans Mono",
                    "-fs",
                    "12",
                    "-title",
                    "Hive Desk Terminal",
                    "-e",
                    "/bin/bash",
                    "--noprofile",
                    "--norc",
                ]
            )

    def board(self, page):
        t = self.t
        items = self.data["tasks"]
        done = sum(i["state"] == 2 for i in items)
        label(page, t("Tasks", "任务看板"), 24, 3, 280, 40, "title")
        label(
            page,
            t(f"{done} of {len(items)} complete", f"已完成 {done} / {len(items)}"),
            530,
            4,
            192,
            38,
            "muted",
            1,
        )
        panel(page, 738, 19, 198, 7, "bar")
        if done:
            panel(
                page,
                738,
                19,
                max(7, round(198 * done / len(items))),
                7,
                "finished" if done == len(items) else "progress",
            )
        for col, name in enumerate(t(("To do", "In progress", "Done"), COLUMNS)):
            tasks = [i for i in items if i["state"] == col]
            frame = panel(page, 24 + 309 * col, 58, 294, 374, "lane")
            indicator = panel(frame, 16, 19, 16, 16, ["status", "status working", "status complete"][col])
            if col == 2:
                label(indicator, "✓", 0, 0, 16, 16, "", 0.5)
            label(frame, name, 40, 10, 100, 34, "heading")
            label(
                frame,
                str(len(tasks)),
                [88, 135, 87][col] if not self.flags & 2 else [80, 95, 95][col],
                17,
                24,
                20,
                "count",
                0.5,
            )
            add = lambda i=col: self.edit(state=i)
            button(frame, "", 246, 10, 34, 34, add, "subtle", "list-add", t("Add task", "添加任务"))
            if not tasks:
                button(frame, t("Add task", "添加任务"), 12, 54, 270, 72, add, "empty", "list-add")
                continue
            scroller = put(frame, Gtk.ScrolledWindow(), 8, 50, 278, 315)
            scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            scroller.set_overlay_scrolling(True)
            cards = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=4)
            scroller.add(cards)
            for task in tasks:
                framebox = style(Gtk.Box(), "card")
                card = Gtk.Fixed()
                framebox.add(card)
                card.set_size_request(270, 94)
                cards.pack_start(framebox, False, False, 0)
                edit = lambda item=task: self.edit(item)
                button(card, task["title"], 12, 9, 206, 32, edit, "task", tip=task["title"])
                button(card, "", 224, 9, 32, 32, edit, "subtle", "document-edit", t("Edit", "编辑"))
                label(card, task["date"] or t("No due date", "未设日期"), 16, 49, 122, 32, "muted")
                action = t(("Start  →", "Complete  ✓", "Reopen"), ("开始 →", "完成 ✓", "重开"))[col]
                button(card, action, 147, 49, 108, 32, lambda item=task: self.move(item), "action")

    def move(self, item):
        item["state"] = (item["state"] + 1) % 3
        self.save()
        self.show(0)

    def dialog(self, title):
        self.dismiss()
        self.modal = put(self.stage, Gtk.EventBox(), 0, 0, 960, 600, "shade")
        self.modal.set_visible_window(True)
        inner = Gtk.Fixed()
        self.modal.add(inner)
        box = panel(inner, 230, 122, 500, 356, "sheet")
        label(box, title, 26, 20, 385, 40, "title")
        self.dialog_close = button(box, "", 440, 20, 36, 36, self.request_close, "subtle", "window-close", self.t("Close", "关闭"))
        return box

    def request_close(self):
        editor = self.editor
        if editor and not editor["warned"] and editor["value"]() != editor["original"]:
            editor["warned"] = True
            editor["error"].set_text(self.t("Unsaved changes. Press Esc again to discard.",
                                            "有未保存的修改。再按一次 Esc 放弃修改。"))
            return
        self.dismiss()

    def dismiss(self):
        if self.modal:
            self.modal.destroy()
            self.modal = None
            self.editor = None

    def edit(self, item=None, state=0, date=""):
        t = self.t
        box = self.dialog(t("Edit task", "编辑任务") if item else t("New task", "新建任务"))
        fields = []
        for idx, key in enumerate(["title", "date"]):
            label(
                box,
                [t("Task name", "任务名称"), t("Due date · Optional", "截止日期 · 可选")][idx],
                26,
                71 + idx * 88,
                440,
                24,
                "muted",
            )
            entry = put(box, Gtk.Entry(), 26, 100 + idx * 88, 446, 44)
            entry.set_placeholder_text("YYYY-MM-DD" if idx else t("What needs doing?", "要完成什么？"))
            entry.set_text(item[key] if item else (date if idx else ""))
            fields.append(entry)
        error = label(box, "", 26, 234, 447, 36, "danger")

        def submit(*_):
            self.editor["warned"] = False
            title, due = (f.get_text().strip() for f in fields)
            if not 0 < len(title) <= 180:
                return error.set_text(t("Use 1 to 180 characters.", "请输入 1 到 180 个字符"))
            try:
                if due:
                    due = datetime.date.fromisoformat(due).isoformat()
            except ValueError:
                return error.set_text(t("Check the date.", "日期无效"))
            if item:
                item.update(title=title, date=due)
            else:
                self.data["tasks"].insert(0, dict(title=title, date=due, state=state))
            self.finish_edit()

        def changed(*_):
            self.editor["warned"] = False
            error.set_text("")

        for entry in fields:
            entry.connect("activate", submit)
            entry.connect("changed", changed)
        controls = fields.copy()
        if item:

            def confirm():
                def remove():
                    self.data["tasks"] = [v for v in self.data["tasks"] if v is not item]
                    self.finish_edit()

                delete.destroy()
                confirmed = button(box, t("Confirm delete", "确认删除"), 20, 284, 138, 42, remove, "danger")
                controls[-1] = confirmed
                confirmed.show_all()
                confirmed.grab_focus()

            delete = button(box, t("Delete", "删除"), 20, 284, 96, 42, confirm, "danger")
        cancel = button(box, t("Cancel", "取消"), 264, 284, 96, 42, self.request_close, "outline")
        save = button(box, t("Save", "保存"), 372, 284, 100, 42, submit, "primary")
        controls.extend([save, cancel, self.dialog_close])
        if item:
            controls.append(delete)
        def value():
            return tuple(field.get_text() for field in fields)
        self.editor = dict(value=value, original=value(), warned=False, error=error,
                           controls=controls, submit=submit)
        self.modal.show_all()
        fields[0].grab_focus()
        GLib.idle_add(fields[0].grab_focus)

    def finish_edit(self):
        self.save()
        self.dismiss()
        self.show(2 if self.page == 2 else 0)

    def note(self, page):
        t = self.t
        label(page, t("Notes", "工作笔记"), 24, 3, 480, 40, "title")
        count = label(page, "", 600, 3, 336, 40, "muted", 1)
        paper = panel(page, 24, 58, 912, 374, "sheet")
        scroller = put(paper, Gtk.ScrolledWindow(), 22, 18, 866, 336)
        field = Gtk.TextView(wrap_mode=Gtk.WrapMode.WORD_CHAR, pixels_below_lines=5)
        scroller.add(field)
        self.field = field
        buf = field.get_buffer()
        buf.set_text(self.data["note"])

        def changed(buf):
            length = buf.get_char_count()
            count.set_text(t(f"{length} characters", f"{length} 字"))
            text = buf.get_text(*buf.get_bounds(), True)
            if text != self.data["note"]:
                self.data["note"] = text
                self.save()
                self.status.set_text(t("Notes saved", "笔记已保存"))

        changed(buf)
        buf.connect("changed", changed)

    def dates(self, page):
        t = self.t

        def change(delta):
            self.month = (self.month + datetime.timedelta(days=delta)).replace(day=1)
            self.show(2)

        label(page, self.month.strftime(t("%B %Y", "%Y 年 %m 月")), 24, 3, 450, 40, "title")
        button(
            page,
            "",
            850,
            4,
            36,
            36,
            lambda: change(-1),
            "outline",
            "go-previous",
            t("Previous month", "上月"),
        )
        button(page, "", 898, 4, 36, 36, lambda: change(32), "outline", "go-next", t("Next month", "下月"))
        for i, name in enumerate(t(calendar.day_abbr, "一二三四五六日")):
            label(page, name, 24 + i * 131, 50, 124, 24, "muted", 0.5)
        weeks = calendar.Calendar().monthdatescalendar(self.month.year, self.month.month)
        height = 354 // len(weeks)
        for j, week in enumerate(weeks):
            for i, day in enumerate(week):
                x, y = 24 + i * 131, 82 + j * height
                if day.month != self.month.month:
                    label(page, str(day.day), x, y, 124, height - 6, "muted", 0.5)
                    continue
                due = day.isoformat()
                items = [v for v in self.data["tasks"] if v["date"] == due]
                title = str(day.day) + ("  ·  " + str(len(items)) if items else "")

                def choose(group=items, date=due):
                    if not group:
                        return self.edit(date=date)
                    box = self.dialog(date)
                    scroller = put(box, Gtk.ScrolledWindow(), 22, 65, 456, 200)
                    listing = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
                    scroller.add(listing)
                    for item in group:
                        row = Gtk.Fixed()
                        listing.add(row)
                        button(row, item["title"], 0, 0, 430, 40, lambda v=item: self.edit(v), "task")
                    button(
                        box,
                        t("New task", "新建任务"),
                        341,
                        284,
                        126,
                        42,
                        lambda: self.edit(date=date),
                        "primary",
                        "list-add",
                    )
                    self.modal.show_all()

                button(
                    page,
                    title,
                    x,
                    y,
                    124,
                    height - 6,
                    choose,
                    "day" + (" today" if day == self.today else "") + (" due" if items else ""),
                )


if __name__ == "__main__":
    start()
