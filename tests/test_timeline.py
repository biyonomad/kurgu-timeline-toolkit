import unittest

from kurgu_timeline.chapters import resolve_chapters
from kurgu_timeline.timemap import out_to_src, src_to_out, to_frame


class TimelineTests(unittest.TestCase):
    intervals = [
        {"src_s": 4, "src_e": 18, "out_s": 0, "out_e": 14, "item": 0},
        {"src_s": 25, "src_e": 53, "out_s": 14, "out_e": 28, "speed": 2, "item": 1},
        {"src_s": 4, "src_e": 18, "out_s": 28, "out_e": 42, "item": 2},
    ]

    def test_rate_and_repeated_sections(self):
        self.assertEqual(src_to_out(self.intervals, 31), 17)
        self.assertEqual(out_to_src(self.intervals, 17), 31)
        self.assertEqual(src_to_out(self.intervals, 4), 0)
        self.assertEqual(src_to_out(self.intervals, 4, item=2), 28)

    def test_gap_and_end(self):
        self.assertIsNone(src_to_out(self.intervals, 22))
        self.assertEqual(src_to_out(self.intervals, 24, snap_s=2), 14)
        self.assertEqual(out_to_src(self.intervals, 42), 18)
        self.assertEqual(to_frame(0.5), 15)

    def test_chapters_enforce_spacing(self):
        valid = [{"title": "Open", "start": 0}, {"title": "Edit", "at_item": 1}, {"title": "Close", "at_item": 2}]
        self.assertEqual([c["start"] for c in resolve_chapters(valid, 42, self.intervals)], [0, 14, 28])
        with self.assertRaises(ValueError):
            resolve_chapters(valid, 35, self.intervals)
