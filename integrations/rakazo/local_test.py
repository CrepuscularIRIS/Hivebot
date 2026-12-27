"""Exercise the display protocol without touching a real screen."""
import unittest
from screen import input_args
from notebook import markdown


class LocalTests(unittest.TestCase):
    def test_display_bounds_and_protocol(self):
        for request in [
            dict(op="click", x=True, y=8),
            dict(op="click", x=960, y=8),
            dict(op="drag", x=0, y=0, end={"x": 0, "y": -1}),
            dict(op="key", key="alt+F4"),
            dict(op="text", text="bad\nline"),
            dict(op="text", text="x" * 513),
            dict(op="exec"),
        ]:
            with self.assertRaises(ValueError):
                input_args(request)
        self.assertEqual(input_args(dict(op="text", text="--help"))[-2:], ["--", "--help"])
        self.assertEqual(input_args(dict(op="click", x=959, y=599, right=True))[-1], "3")

    def test_export(self):
        data = {
            "note": "已复核",
            "tasks": [
                {"state": 0, "title": "准备", "date": "2026-12-26"},
                {"state": 2, "title": "演示", "date": ""},
            ],
        }
        text = markdown(data)
        self.assertIn("- [ ] 准备 · 2026-12-26", text)
        self.assertIn("- [x] 演示", text)
        self.assertTrue(text.endswith("已复核\n"))


if __name__ == "__main__":
    unittest.main()
