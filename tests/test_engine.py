"""thaki-hwpx 단위 테스트 — 표준 라이브러리 unittest 만(설치 의존 0).

  python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import io
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import thaki_hwpx as T  # noqa: E402
from thaki_hwpx import package as P  # noqa: E402
from thaki_hwpx.__main__ import main as cli  # noqa: E402
from samples import SAMPLES  # noqa: E402


class EngineTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.d = Path(cls.tmp.name)
        cls.built = {n: T.build_hwpx(s["fmt"], s["fields"], s["title"], cls.d / f"{n}.hwpx") for n, s in SAMPLES.items()}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_struct_all_samples(self):
        for n, p in self.built.items():
            r = T.struct_check(p)
            self.assertTrue(r["ok"], (n, r["errors"]))

    def test_mimetype_first_and_stored(self):
        with zipfile.ZipFile(self.built["award"]) as z:
            first = z.infolist()[0]
            self.assertEqual(first.filename, "mimetype")
            self.assertEqual(first.compress_type, zipfile.ZIP_STORED)
            self.assertEqual(z.read("mimetype"), b"application/hwp+zip")

    def test_deterministic_bytes(self):
        s = SAMPLES["gongmun"]
        a = T.build_hwpx(s["fmt"], s["fields"], s["title"], self.d / "a.hwpx").read_bytes()
        b = T.build_hwpx(s["fmt"], s["fields"], s["title"], self.d / "b.hwpx").read_bytes()
        self.assertEqual(a, b)

    def test_fields_roundtrip(self):
        for n in ("gajeong_tongsin", "award", "saenggibu", "gongmun"):
            s = SAMPLES[n]
            self.assertEqual(T.table_pairs(self.built[n]), [(k, v) for k, v in s["fields"]], n)

    def test_special_chars_escaped_and_ctrl_removed(self):
        p = self.built["special_chars"]
        with zipfile.ZipFile(p) as z:
            ET.fromstring(z.read("Contents/section0.xml"))   # well-formed
        pairs = dict(T.table_pairs(p))
        self.assertIn("<A>", pairs[P.clean("notice_no")])
        self.assertNotIn("\x01", pairs["ctrl"])
        self.assertNotIn("\t", pairs["ctrl"])
        self.assertIn("🎓", pairs["emoji"])

    def test_version_attr_matches_hancom_spelling(self):
        with zipfile.ZipFile(self.built["award"]) as z:
            v = ET.fromstring(z.read("version.xml"))
        self.assertIn("tagetApplication", v.attrib)

    def test_check_detects_broken_package(self):
        src = self.built["gongmun"]
        bad = self.d / "bad.hwpx"
        with zipfile.ZipFile(src) as zi, zipfile.ZipFile(bad, "w") as zo:
            for it in zi.infolist():
                data = zi.read(it.filename)
                if it.filename == "Contents/section0.xml":
                    data = data[: len(data) // 2]
                zo.writestr(it, data)
        self.assertFalse(T.struct_check(bad)["ok"])
        missing = self.d / "missing.hwpx"
        with zipfile.ZipFile(src) as zi, zipfile.ZipFile(missing, "w") as zo:
            for it in zi.infolist():
                if it.filename != "Contents/header.xml":
                    zo.writestr(it, zi.read(it.filename))
        self.assertFalse(T.struct_check(missing)["ok"])

    def test_cli_build_and_check(self):
        out = self.d / "cli.hwpx"
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli(["build", str(ROOT / "examples" / "gajeong_tongsin.json"), str(out)])
        self.assertEqual(rc, 0, buf.getvalue())
        with redirect_stdout(io.StringIO()):
            self.assertEqual(cli(["check", str(out)]), 0)


if __name__ == "__main__":
    unittest.main()
