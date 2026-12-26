"""Run on a private Xvfb display. No app install, network or credentials needed."""

import tempfile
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
            desk.dismiss()
        desk.win.destroy()
        print("PASS 8 theme, language and motion combinations × board / notes / calendar and editor")

    # Import the same UI code used by the isolated guest, omitting the window manager.
    with (
        patch.object(notebook, "ROOT", root),
        patch.object(notebook, "DB", root / "board.json"),
        patch.object(notebook, "APPEARANCE", signal),
    ):
        notebook.load_gtk()
        exercise()
