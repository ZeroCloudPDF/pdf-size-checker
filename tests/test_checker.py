import tempfile
import unittest
from pathlib import Path

from pdf_size_checker import check_pdf, parse_size
from pdf_size_checker.cli import main

BASE = (
    b"%PDF-1.4\n1 0 obj\n<</Type/Catalog/Pages 2 0 R>>\nendobj\n"
    b"2 0 obj\n<</Type/Pages/Kids[3 0 R 4 0 R]/Count 2>>\nendobj\n"
)


class Checker(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def make(self, name, size):
        p = Path(self.tmp.name) / name
        p.write_bytes(BASE + b"\n" * (size - len(BASE)))
        return str(p)

    def test_sizes(self):
        self.assertEqual(parse_size("100kb"), 102400)
        self.assertEqual(parse_size("1.5 MB"), 1572864)
        for bad in ["", "abc", "0kb", "-5kb", "10", "5gb"]:
            self.assertIsNone(parse_size(bad))

    def test_boundary(self):
        self.assertTrue(check_pdf(self.make("a.pdf", 102400), "100kb")["fits"])
        self.assertFalse(check_pdf(self.make("b.pdf", 102401), "100kb")["fits"])

    def test_pages(self):
        self.assertEqual(check_pdf(self.make("c.pdf", 500), "1mb")["pages"], 2)

    def test_exit_codes(self):
        self.assertEqual(main([self.make("d.pdf", 1000), "100kb"]), 0)
        self.assertEqual(main([self.make("e.pdf", 300000), "200kb"]), 1)
        self.assertEqual(main([str(Path(self.tmp.name) / "missing.pdf"), "1mb"]), 2)
        self.assertEqual(main([self.make("f.pdf", 500), "huge"]), 2)


if __name__ == "__main__":
    unittest.main()
