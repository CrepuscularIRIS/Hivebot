"""Run on a private Xvfb display. No app install, network or credentials needed."""

import tempfile
from types import SimpleNamespace
from pathlib import Path
from unittest.mock import patch

import notebook

with tempfile.TemporaryDirectory() as temp:
    root = Path(temp)
    signal = root / "appearance"

    def exercise():
        desk = notebook.Desk()
        desk.data["tasks"] = [
            dict(title="测试长标题" * 30, state=i % 3, date="2026-12-27") for i in range(15)
        ]
        for flags in range(8):
            signal.write_bytes(bytes([flags]))
            desk.appearance()
            assert desk.flags == flags
            assert desk.t("Board", "看板") == ("看板" if flags & 2 else "Board")
            assert notebook.Gtk.Settings.get_default().get_property("gtk-enable-animations") == (
                not flags & 4
            )
            for page in range(3):
                desk.show(page)
                desk.win.show_all()
                minimum = desk.win.get_preferred_size()[0]
                assert minimum.width <= 960 and minimum.height <= 600, (
                    flags,
                    page,
                    minimum.width,
                    minimum.height,
                )
            desk.edit(desk.data["tasks"][0])
            assert desk.modal.get_visible()
            title, date, save, cancel, close, delete = desk.editor["controls"]
            def key(name, state=0):
                event = SimpleNamespace(keyval=getattr(notebook.Gdk, "KEY_" + name), state=state)
                assert desk.shortcut(desk.win, event)
            for target in (date, save, cancel, close, delete, title):
                key("Tab")
                assert desk.win.get_focus() == target
            key("ISO_Left_Tab")
            assert desk.win.get_focus() == delete
            key("Tab")
            title.set_text("草稿")
            key("Escape")
            assert desk.editor["warned"] and title.get_text() == "草稿"
            key("n", notebook.Gdk.ModifierType.CONTROL_MASK)
            assert desk.editor["controls"][0] == title
            date.set_text("2027-02-30")
            assert not desk.editor["warned"]
            key("s", notebook.Gdk.ModifierType.CONTROL_MASK)
            assert desk.editor and desk.editor["error"].get_text()
            key("Escape")
            assert desk.editor["warned"]
            key("Escape")
            assert desk.modal is None and desk.editor is None
            assert desk.data["tasks"][0]["title"] != "草稿"
            desk.edit()
            desk.editor["controls"][0].set_text("验收")
            desk.editor["controls"][1].set_text("2027-01-05")
            key("s", notebook.Gdk.ModifierType.CONTROL_MASK)
            assert desk.modal is None
            assert desk.data["tasks"].pop(0) == dict(title="验收", date="2027-01-05", state=0)
        desk.win.destroy()
        print("PASS 8 theme, language and motion combinations × board / notes / calendar and editor")
        print("PASS editor tab order, draft guard, invalid date, cancel, save")

    # Import the same UI code used by the isolated guest, omitting the window manager.
    with (
        patch.object(notebook, "ROOT", root),
        patch.object(notebook, "DB", root / "board.json"),
        patch.object(notebook, "APPEARANCE", signal),
    ):
        notebook.load_gtk()
        exercise()
