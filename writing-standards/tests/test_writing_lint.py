#!/usr/bin/env python3
"""Unit tests for writing-standards/scripts/writing_lint.py (stdlib unittest)."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

TESTS_DIR = Path(__file__).resolve().parent
FIXTURES_DIR = TESTS_DIR / "fixtures"
SCRIPT_PATH = TESTS_DIR.parent / "scripts" / "writing_lint.py"


def run_lint(*args: str) -> subprocess.CompletedProcess[str]:
    """Invoke writing_lint.py via subprocess using the active Python interpreter."""
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _run_json(*args: str) -> tuple[subprocess.CompletedProcess[str], dict]:
    proc = run_lint(*args, "--format", "json")
    payload = json.loads(proc.stdout)
    return proc, payload


def _build_minimal_docx(path: Path) -> None:
    """Create a minimal valid .docx archive in memory using stdlib zipfile."""
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        "</Relationships>"
    )
    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body>"
        '<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>测试文档</w:t></w:r></w:p>'
        '<w:p><w:pPr><w:pStyle w:val="Heading3"/></w:pPr><w:r><w:t>1.1.1 跳过层级与尾点</w:t></w:r></w:p>'
        "<w:p><w:r><w:t>该区域面积为120m²，通过系统赋能实现自动化。</w:t></w:r></w:p>"
        '<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:t>2. 尾点测试</w:t></w:r></w:p>'
        "</w:body>"
        "</w:document>"
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/document.xml", document_xml)


class WritingLintTests(unittest.TestCase):
    def test_bad_tender_orphan_fixture(self) -> None:
        proc, data = _run_json(str(FIXTURES_DIR / "bad_tender_orphan.md"))
        self.assertEqual(proc.returncode, 1)
        rules = {item["rule"] for item in data["issues"]}
        for expected in ("S-01", "S-02", "S-03", "N-01", "N-03", "N-08", "ZH-05", "ZH-09", "ZH-12"):
            self.assertIn(expected, rules, f"missing {expected} in {rules}")
        n08 = [i for i in data["issues"] if i["rule"] == "N-08"]
        self.assertTrue(all(i["severity"] == "HARD_ERROR" for i in n08))

    def test_good_bilingual_report_fixture(self) -> None:
        proc, data = _run_json(str(FIXTURES_DIR / "good_bilingual_report.md"))
        self.assertEqual(proc.returncode, 0, f"unexpected error output: {data['issues']}")
        self.assertEqual(data["summary"]["HARD_ERROR"], 0, f"HARD_ERRORs: {data['issues']}")
        self.assertEqual(data["summary"]["WARNING"], 0, f"WARNINGs: {data['issues']}")

    def test_bad_en_paper_fixture(self) -> None:
        proc, data = _run_json(str(FIXTURES_DIR / "bad_en_paper.md"))
        self.assertEqual(proc.returncode, 1)
        rules = {item["rule"] for item in data["issues"]}
        for expected in ("EN-10", "EN-07", "EN-08", "EN-01", "E-04", "N-01"):
            self.assertIn(expected, rules, f"missing {expected} in {rules}")
        en10 = [i for i in data["issues"] if i["rule"] == "EN-10"]
        self.assertTrue(all(i["severity"] == "HARD_ERROR" for i in en10))
        en07 = [i for i in data["issues"] if i["rule"] == "EN-07"]
        self.assertTrue(all(i["severity"] == "WARNING" for i in en07))

    def test_diff_invariant_drift_fixtures(self) -> None:
        proc, data = _run_json(
            "--diff",
            str(FIXTURES_DIR / "diff_before.md"),
            str(FIXTURES_DIR / "diff_after_drift.md"),
        )
        self.assertEqual(proc.returncode, 1)
        self.assertEqual(data["mode"], "diff")
        self.assertGreater(data["summary"]["HARD_ERROR"], 0)
        joined = "\n".join(item["message"] for item in data["issues"])
        for token in ("120万元", "[1]", "可能", "必然", "宜", "必须"):
            self.assertIn(token, joined, f"diff missing '{token}': {joined}")

    def test_diff_identical_passes(self) -> None:
        target = str(FIXTURES_DIR / "diff_before.md")
        proc, data = _run_json("--diff", target, target)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(len(data["issues"]), 0)

    def test_draft_vs_release_n08(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "draft.md"
            doc.write_text("# 标题\n\n交期为 [待确认]。\n", encoding="utf-8")

            proc_rel, data_rel = _run_json(str(doc))
            self.assertEqual(proc_rel.returncode, 1)
            rel_n08 = [i for i in data_rel["issues"] if i["rule"] == "N-08"]
            self.assertTrue(rel_n08 and all(i["severity"] == "HARD_ERROR" for i in rel_n08))

            proc_drf, data_drf = _run_json(str(doc), "--draft")
            self.assertEqual(proc_drf.returncode, 0)
            drf_n08 = [i for i in data_drf["issues"] if i["rule"] == "N-08"]
            self.assertTrue(drf_n08 and all(i["severity"] == "WARNING" for i in drf_n08))

    def test_s06_override_downgrades_structural_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "override.md"
            doc.write_text(
                "<!-- template-override: tender -->\n# 投标响应\n### 1.1.1 模板强制子节\n",
                encoding="utf-8",
            )
            proc, data = _run_json(str(doc))
            self.assertEqual(proc.returncode, 0)
            s_issues = [i for i in data["issues"] if i["rule"] in {"S-01", "S-02", "S-03"}]
            self.assertTrue(s_issues)
            for item in s_issues:
                self.assertEqual(item["severity"], "STYLE_PREF")
                self.assertIn("S-06 override", item["message"])

    def test_suffix_guard_prevents_false_positives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "suffix.md"
            doc.write_text(
                "# 术语测试\n\n用户在客户端提交工单。检查点正常，后台校验完毕。\n",
                encoding="utf-8",
            )
            proc, data = _run_json(str(doc))
            self.assertEqual(proc.returncode, 0)
            zh12 = [i for i in data["issues"] if i["rule"] == "ZH-12"]
            self.assertEqual(zh12, [], f"unexpected ZH-12 false positive: {zh12}")

    def test_html_document_lint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "sample.html"
            doc.write_text(
                "<html><head><style>.x{color:red;}</style></head>"
                "<body><script>const s = '赋能 120m²';</script>"
                "<h1>标题</h1><h3>跳过二级</h3>"
                "<p>机房面积120m²，布置如下图。</p></body></html>",
                encoding="utf-8",
            )
            proc, data = _run_json(str(doc))
            self.assertEqual(proc.returncode, 1)
            rules = {item["rule"] for item in data["issues"]}
            for expected in ("S-02", "N-01", "N-03"):
                self.assertIn(expected, rules, f"HTML missing {expected}: {rules}")
            self.assertNotIn("ZH-09", rules, "script contents should be ignored")

    def test_docx_in_memory_lint(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "sample.docx"
            _build_minimal_docx(doc)
            proc, data = _run_json(str(doc))
            self.assertEqual(proc.returncode, 1)
            rules = {item["rule"] for item in data["issues"]}
            for expected in ("S-02", "S-03", "N-03", "ZH-09"):
                self.assertIn(expected, rules, f"DOCX missing {expected}: {rules}")

    def test_dialect_explicit_flags(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            us_doc = Path(tmp) / "us.md"
            us_doc.write_text("# Notes\n\nWe analyze thermal comfort.\n", encoding="utf-8")
            proc_uk, data_uk = _run_json(str(us_doc), "--dialect", "uk")
            self.assertEqual(proc_uk.returncode, 1)
            self.assertTrue(any(i["rule"] == "EN-10" for i in data_uk["issues"]))

            uk_doc = Path(tmp) / "uk.md"
            uk_doc.write_text("# Notes\n\nWe optimise thermal comfort.\n", encoding="utf-8")
            proc_us, data_us = _run_json(str(uk_doc), "--dialect", "us")
            self.assertEqual(proc_us.returncode, 1)
            self.assertTrue(any(i["rule"] == "EN-10" for i in data_us["issues"]))

    def test_selftest_cli(self) -> None:
        proc = run_lint("--selftest")
        self.assertEqual(proc.returncode, 0, f"stderr={proc.stderr}")
        self.assertIn("SELFTEST PASS", proc.stdout)


if __name__ == "__main__":
    unittest.main()
