#!/usr/bin/env python3
"""Zero-dependency bilingual writing standards linter (v2.0.0).

Supports .md, .txt, .html/.htm, and .docx documents plus --diff invariant checks.
Loads pattern lexicons from ../lexicons/zh_patterns.json and ../lexicons/en_patterns.json.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from typing import Dict, List, Optional, Sequence, Set, Tuple
import xml.etree.ElementTree as ET
import zipfile

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

SEVERITY_ORDER = {"HARD_ERROR": 0, "WARNING": 1, "STYLE_PREF": 2}
LEXICON_DIR = Path(__file__).resolve().parent.parent / "lexicons"

# Canonical normalization map for EN AI-tell inflections
_EN_TELL_CANON: Dict[str, str] = {
    "delves": "delve",
    "delving": "delve",
    "seamlessly": "seamless",
    "underscores": "underscore",
    "fosters": "foster",
    "empowers": "empower",
    "leveraging": "leverage",
}

# Excluded from automatic US/UK mixing checks (legitimate noun/verb split in UK English)
_AMBIGUOUS_US_UK = {("practice", "practise"), ("license", "licence")}

_CN_NUM_HEADING_RE = re.compile(
    r"^(?:第[一二三四五六七八九十百零\d]+[章节部分篇]"
    r"|[一二三四五六七八九十百]+[、．.]"
    r"|（[一二三四五六七八九十百]+）"
    r"|\([一二三四五六七八九十百]+\))"
)
_ARABIC_HEADING_RE = re.compile(r"^(\d+(?:\.\d+)*)([.．、]?)(?=\s|$|[^\d.])")
_MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
_DIRECTIVE_RE = re.compile(r"<!--\s*(lint-[a-z-]+)(?:\s+([^>]*?))?\s*-->", re.IGNORECASE)
_OVERRIDE_RE = re.compile(r"<!--\s*template-override:|外部模板例外声明", re.IGNORECASE)
_URL_RE = re.compile(r"(?:https?://|mailto:)[^\s)>\]\"']+", re.IGNORECASE)
_MD_LINK_DEST_RE = re.compile(r"\]\([^)\n]*\)")
_INLINE_CODE_RE = re.compile(r"(`+)(?!`)(.+?)(?<!`)\1")

_NEG_HEADER_RE = re.compile(r"反例|错误示例|违规|错误写法|不推荐|\bbad\b", re.IGNORECASE)
_POS_HEADER_RE = re.compile(r"正例|正确|合规|\bgood\b", re.IGNORECASE)
_NEG_ROW_LABEL_RE = re.compile(r"^(?:反例|错误示例|违规|×|❌|bad\s*:)", re.IGNORECASE)
_NEG_LINE_RE = re.compile(
    r"^\s*(?:[-*+>]+\s*|\d+[.)]\s*)?(?:\*\*|__)?(?:反例|错误示例|违规|Bad\s*:|×\s|❌)",
    re.IGNORECASE,
)

# N-01 figure/table patterns
_BARE_REF_CN_RE = re.compile(
    r"(?:详见|参见|见|如)(?:下图|上表|上图|下表)(?!\s*(?:\d|[A-Za-z]-\d))"
)
_BARE_REF_EN_RE = re.compile(
    r"\b(?:as shown (?:below|above)|the (?:table|figure|chart) (?:below|above)|see (?:below|above) (?:table|figure))\b(?!\s+\d)",
    re.IGNORECASE,
)
_CAPTION_RE = re.compile(
    r"^\s*(?:\*\*|__|\*|_)?(表|图|Table|Figure|Fig\.)\s*([A-Za-z]?\d+(?:[-.]\d+)?)(?:\*\*|__|\*|_)?\s*(?:[:：.\s]\s*(.*))?$",
    re.IGNORECASE,
)
_REF_RE = re.compile(r"(表|图|Table|Figure|Fig\.)\s*([A-Za-z]?\d+(?:[-.]\d+)?)", re.IGNORECASE)
_CAPTION_PROSE_VERB_RE = re.compile(
    r"^(?:显示|表明|汇总了|列出了|对比了|说明|可见|给出|统计了|reflects?|shows?|indicates?|compares?|lists?|summarizes?|presents?|illustrates?|reports?)\b",
    re.IGNORECASE,
)

# N-03 SI spacing & pluralized units
_SI_NO_SPACE_RE = re.compile(
    r"(?<![A-Za-z0-9_.\-/])(\d+(?:\.\d+)?)"
    r"(m²|m³|m2|m3|cm²|mm²|km²|cm³|mm³|mm|cm|dm|km|kg|mg|μg|ug"
    r"|kHz|MHz|GHz|Hz|kWh|MWh|Wh|kW|MW|GW|kV|mV|mA|kPa|MPa|GPa|Pa|kN|dB|lm|lx|mol|°C|℃"
    r"|GB|MB|KB|TB|kbps|Mbps|Gbps|bps|ms|μs|ns|min)(?![A-Za-z0-9_])"
)
_SI_SINGLE_NO_SPACE_RE = re.compile(
    r"(?<![A-Za-z0-9_.\-/])(\d+(?:\.\d+)?)(m|g|W|V|A|N|K)(?![A-Za-z0-9_])"
)
_SI_PLURAL_RE = re.compile(
    r"(?<![A-Za-z0-9_])(\d+(?:\.\d+)?)\s*(kgs|kms|cms|mms|mgs|mins|hrs|secs|kWs|MWs|GBs|MBs)(?![A-Za-z0-9_])"
)

# N-04 numeric range hyphen
_HYPHEN_RANGE_RE = re.compile(
    r"(?<![A-Za-z0-9_\-.])(\d+(?:\.\d+)?)\s*(%|°C|℃|mm|cm|km|m|kg|g|kW|MW|W|s|min|h|m²|m³|万元|亿元|元|天|日)?-(\d+(?:\.\d+)?)\s*(%|°C|℃|mm|cm|km|m|kg|g|kW|MW|W|s|min|h|m²|m³|万元|亿元|元|天|日)(?![A-Za-z0-9_])"
)

# Citation detection for E-04
_ADJ_CITE_RE = re.compile(
    r"\[\d+(?:[-,–]\d+)*\]"
    r"|[\(（][^()（）\n]{2,45}(?<!\d)(?:19|20)\d{2}[a-z]?(?!\d)[^()（）\n]{0,15}[\)）]"
    r"|\b(?:GB/T|GB|ISO|IEC|IEEE|ASTM|JGJ|DIN|EN)\s*\d+(?:\.\d+)*(?:[-–]\d{2,4})?\b"
    r"|\bet al\.\s*\(?(?:19|20)\d{2}"
)

# Diff extraction regexes (E-02)
_DIFF_DATE_RE = re.compile(
    r"\b\d{4}-\d{1,2}-\d{1,2}\b|\d{4}年\d{1,2}月(?:\d{1,2}日)?|\b\d{4}-\d{1,2}\b"
)
_DIFF_QTY_RE = re.compile(
    r"(?<![A-Za-z0-9.])\d{1,3}(?:,\d{3})*(?:\.\d+)?\s*"
    r"(?:万元|亿元|元|%|°C|℃|m²|m³|m2|m3|cm²|mm²|km²|mm|cm|km|kg|mg|g|kWh|MWh|kW|MW|W|kV|Hz|kPa|MPa|Pa|kN|dB|GB|MB|TB|s|min|h|日历日|工作日|个月|天|年|人|名|项|套|台|次|倍)"
    r"|(?<![A-Za-z0-9.])\d+(?:\.\d+)?\s*"
    r"(?:万元|亿元|元|%|°C|℃|m²|m³|m2|m3|cm²|mm²|km²|mm|cm|km|kg|mg|g|kWh|MWh|kW|MW|W|kV|Hz|kPa|MPa|Pa|kN|dB|GB|MB|TB|s|min|h|日历日|工作日|个月|天|年|人|名|项|套|台|次|倍)"
)
_DIFF_BARE_NUM_RE = re.compile(r"(?<![A-Za-z0-9_.\-])\d{1,3}(?:,\d{3})*(?:\.\d+)?(?![A-Za-z0-9_])")
_DIFF_CITE_BRACKET_RE = re.compile(r"\[\d+(?:[-,–]\d+)*\]")
_DIFF_CITE_STD_RE = re.compile(
    r"\b(?:GB/T|GB|ISO|IEC|IEEE|ASTM|JGJ|DIN|EN)\s*\d+(?:\.\d+)*(?:[-–]\d{2,4})?\b"
)
_DIFF_CITE_AUTH_RE = re.compile(
    r"[\(（][A-Za-z\u4e00-\u9fff][^\n()（）]{0,40}(?<!\d)(?:19|20)\d{2}[a-z]?(?!\d)[\)）]"
)
_DIFF_DISPLAY_MATH_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
_DIFF_INLINE_MATH_RE = re.compile(r"(?<!\$)\$(?!\s|\$)([^$\n]{1,120}?)(?<!\s|\$)\$(?!\$)")

_CN_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")
_EN_WORD_RE = re.compile(r"\b[A-Za-z]+(?:['’][A-Za-z]+)?\b")


@dataclass
class Issue:
    rule: str
    severity: str
    line: int
    message: str
    excerpt: str = ""

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


@dataclass
class Heading:
    line: int  # 1-based
    level: int
    text: str
    system: Optional[str]  # "arabic", "zh_official", None
    num_tuple: Optional[Tuple[int, ...]]
    has_trailing_dot: bool


def load_lexicons(lexicon_dir: Optional[Path] = None) -> Tuple[dict, dict]:
    base = lexicon_dir or LEXICON_DIR
    zh = json.loads((base / "zh_patterns.json").read_text(encoding="utf-8"))
    en = json.loads((base / "en_patterns.json").read_text(encoding="utf-8"))
    return zh, en


class _HTMLExtractor(HTMLParser):
    """Minimal stdlib HTML to heading/line extractor preserving table rows."""

    _SKIP_TAGS = {"script", "style", "noscript", "template"}
    _BLOCK_TAGS = {"p", "div", "li", "blockquote", "pre", "figcaption", "caption"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lines: List[str] = []
        self._skip_depth = 0
        self._buf: List[str] = []
        self._heading_level = 0
        self._in_tr = False
        self._in_cell = False
        self._cells: List[str] = []
        self._cell_buf: List[str] = []

    def _flush_buf(self, prefix: str = "") -> None:
        text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
        self._buf.clear()
        if text:
            self.lines.append(f"{prefix}{text}")

    def handle_starttag(self, tag: str, attrs: List[Tuple[str, Optional[str]]]) -> None:
        t = tag.lower()
        if t in self._SKIP_TAGS:
            self._skip_depth += 1
            return
        if self._skip_depth:
            return
        if t in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self._flush_buf()
            self._heading_level = int(t[1])
        elif t == "tr":
            self._flush_buf()
            self._in_tr = True
            self._cells = []
        elif t in {"td", "th"} and self._in_tr:
            self._in_cell = True
            self._cell_buf = []
        elif t == "br":
            if self._in_cell:
                self._cell_buf.append(" ")
            else:
                self._flush_buf()
        elif t in self._BLOCK_TAGS and not self._in_cell:
            self._flush_buf()

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in self._SKIP_TAGS:
            if self._skip_depth > 0:
                self._skip_depth -= 1
            return
        if self._skip_depth:
            return
        if t in {"h1", "h2", "h3", "h4", "h5", "h6"} and self._heading_level:
            self._flush_buf(prefix="#" * self._heading_level + " ")
            self._heading_level = 0
        elif t in {"td", "th"} and self._in_cell:
            cell = re.sub(r"\s+", " ", "".join(self._cell_buf)).strip()
            self._cells.append(cell)
            self._cell_buf.clear()
            self._in_cell = False
        elif t == "tr" and self._in_tr:
            if any(self._cells):
                self.lines.append("| " + " | ".join(self._cells) + " |")
            self._cells = []
            self._in_tr = False
        elif t in self._BLOCK_TAGS and not self._in_cell:
            self._flush_buf()

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        if self._in_cell:
            self._cell_buf.append(data)
        else:
            self._buf.append(data)

    def finalize(self) -> List[str]:
        self._flush_buf()
        return self.lines


def _local_tag(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def _docx_paragraph_info(p_elem: ET.Element) -> Tuple[int, str]:
    """Extract (heading_level, text) from a Word XML paragraph element."""
    level = 0
    texts: List[str] = []
    for child in p_elem:
        lt = _local_tag(child.tag)
        if lt == "pPr":
            for prop in child:
                plt = _local_tag(prop.tag)
                if plt == "pStyle":
                    for k, v in prop.attrib.items():
                        if _local_tag(k) == "val":
                            m = re.match(r"^(?:heading|标题)\s*([1-6])$", v.strip(), re.IGNORECASE)
                            if m:
                                level = int(m.group(1))
                elif plt == "outlineLvl" and level == 0:
                    for k, v in prop.attrib.items():
                        if _local_tag(k) == "val" and v.isdigit():
                            lvl = int(v) + 1
                            if 1 <= lvl <= 6:
                                level = lvl
        else:
            for elem in child.iter():
                elt = _local_tag(elem.tag)
                if elt == "t" and elem.text:
                    texts.append(elem.text)
                elif elt == "tab":
                    texts.append("\t")
                elif elt == "br":
                    texts.append("\n")
    return level, "".join(texts).strip()


def _extract_docx_lines(path: Path) -> List[str]:
    lines: List[str] = []
    with zipfile.ZipFile(path, "r") as zf:
        xml_bytes = zf.read("word/document.xml")
    root = ET.fromstring(xml_bytes)
    body = None
    for elem in root.iter():
        if _local_tag(elem.tag) == "body":
            body = elem
            break
    if body is None:
        return lines

    for child in body:
        lt = _local_tag(child.tag)
        if lt == "p":
            lvl, text = _docx_paragraph_info(child)
            if not text:
                lines.append("")
                continue
            prefix = "#" * lvl + " " if 1 <= lvl <= 6 else ""
            lines.append(f"{prefix}{text}")
        elif lt == "tbl":
            for tr in child:
                if _local_tag(tr.tag) != "tr":
                    continue
                row_cells: List[str] = []
                for tc in tr:
                    if _local_tag(tc.tag) != "tc":
                        continue
                    cell_parts: List[str] = []
                    for p in tc:
                        if _local_tag(p.tag) == "p":
                            _, t = _docx_paragraph_info(p)
                            if t:
                                cell_parts.append(t)
                    row_cells.append(" ".join(cell_parts).strip())
                if any(row_cells):
                    lines.append("| " + " | ".join(row_cells) + " |")
    return lines


def load_document(path: Path) -> List[str]:
    suffix = path.suffix.lower()
    if suffix in {".html", ".htm"}:
        parser = _HTMLExtractor()
        parser.feed(path.read_text(encoding="utf-8-sig"))
        parser.close()
        return parser.finalize()
    if suffix == ".docx":
        return _extract_docx_lines(path)
    return path.read_text(encoding="utf-8-sig").splitlines()


def _split_md_table_row(line: str) -> List[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def _is_md_separator_row(cells: Sequence[str]) -> bool:
    return bool(cells) and all(re.match(r"^:?-{2,}:?$", c.strip()) for c in cells)


def _strip_inline_code_and_urls(line: str) -> str:
    s = _INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
    s = _MD_LINK_DEST_RE.sub(lambda m: "]()" + " " * max(0, len(m.group(0)) - 3), s)
    s = _URL_RE.sub(lambda m: " " * len(m.group(0)), s)
    return s


def _parse_rule_ids(arg: Optional[str]) -> Set[str]:
    if not arg:
        return {"*"}
    tokens = re.split(r"[\s,;]+", arg.strip())
    return {t.upper() for t in tokens if t} or {"*"}


def preprocess_lines(
    raw_lines: Sequence[str],
    *,
    mask_inline_code: bool = True,
    mask_neg_examples: bool = True,
) -> Tuple[List[str], List[Set[str]], bool, Set[int]]:
    """Return (masked_lines, disabled_rules_per_line, s06_override, neg_example_lines)."""
    n = len(raw_lines)
    s06_override = any(_OVERRIDE_RE.search(ln) for ln in raw_lines[:40])

    masked: List[str] = list(raw_lines)
    disabled: List[Set[str]] = [set() for _ in range(n)]
    neg_lines: Set[int] = set()

    # 1. Strip YAML frontmatter (preserving line numbers)
    start_idx = 0
    if n > 0 and raw_lines[0].strip() == "---":
        for i in range(1, min(n, 60)):
            if raw_lines[i].strip() in {"---", "..."}:
                for j in range(0, i + 1):
                    masked[j] = ""
                start_idx = i + 1
                break

    # 2. Fenced code blocks, HTML comments, and lint directives
    in_fence = False
    fence_char = ""
    fence_len = 0
    in_comment = False
    ignore_block = False
    pending_disable: Set[str] = set()

    for i in range(start_idx, n):
        line = masked[i]
        if in_fence:
            fm = _FENCE_RE.match(line)
            if fm and fm.group(1)[0] == fence_char and len(fm.group(1)) >= fence_len:
                in_fence = False
            masked[i] = ""
            continue

        fm = _FENCE_RE.match(line)
        if fm and not in_comment:
            in_fence = True
            fence_char = fm.group(1)[0]
            fence_len = len(fm.group(1))
            masked[i] = ""
            continue

        # Handle directives inside HTML comments before stripping
        if pending_disable and line.strip():
            disabled[i].update(pending_disable)
            pending_disable.clear()

        for dm in _DIRECTIVE_RE.finditer(line):
            cmd = dm.group(1).lower()
            arg = dm.group(2)
            stripped_without = _DIRECTIVE_RE.sub("", line).strip()
            if cmd == "lint-ignore-start":
                ignore_block = True
            elif cmd == "lint-ignore-end":
                ignore_block = False
                disabled[i].add("*")
            elif cmd == "lint-ignore":
                disabled[i].add("*")
                if not stripped_without:
                    pending_disable.add("*")
            elif cmd == "lint-disable":
                rules = _parse_rule_ids(arg)
                disabled[i].update(rules)
                if not stripped_without:
                    pending_disable.update(rules)
            elif cmd == "lint-disable-next-line":
                rules = _parse_rule_ids(arg)
                pending_disable.update(rules)

        if ignore_block:
            disabled[i].add("*")

        # Strip HTML comments (single or multi-line)
        out = ""
        pos = 0
        while pos < len(line):
            if in_comment:
                end = line.find("-->", pos)
                if end == -1:
                    pos = len(line)
                else:
                    in_comment = False
                    pos = end + 3
            else:
                beg = line.find("<!--", pos)
                if beg == -1:
                    out += line[pos:]
                    pos = len(line)
                else:
                    out += line[pos:beg]
                    end = line.find("-->", beg + 4)
                    if end == -1:
                        in_comment = True
                        pos = len(line)
                    else:
                        pos = end + 3

        if mask_inline_code and out:
            out = _strip_inline_code_and_urls(out)
        elif out:
            out = _URL_RE.sub(lambda m: " " * len(m.group(0)), out)
        masked[i] = out

    # 3. Mask labeled negative-example lines and table columns
    if mask_neg_examples:
        i = 0
        while i < n:
            s = masked[i].strip()
            if s.startswith("|") and s.count("|") >= 2:
                # Parse contiguous Markdown table block
                table_start = i
                table_indices: List[int] = []
                while i < n and masked[i].strip().startswith("|") and masked[i].strip().count("|") >= 2:
                    table_indices.append(i)
                    i += 1
                neg_cols: Set[int] = set()
                if len(table_indices) >= 2:
                    hdr_cells = _split_md_table_row(masked[table_indices[0]])
                    sep_cells = _split_md_table_row(masked[table_indices[1]])
                    if _is_md_separator_row(sep_cells):
                        for ci, cell in enumerate(hdr_cells):
                            if _NEG_HEADER_RE.search(cell) and not _POS_HEADER_RE.search(cell):
                                neg_cols.add(ci)
                        data_rows = table_indices[2:]
                    else:
                        data_rows = table_indices
                else:
                    data_rows = table_indices

                for ri in data_rows:
                    cells = _split_md_table_row(masked[ri])
                    if cells and _NEG_ROW_LABEL_RE.search(cells[0]):
                        neg_lines.add(ri)
                        masked[ri] = ""
                        continue
                    if neg_cols:
                        new_cells = [
                            "" if ci in neg_cols else c for ci, c in enumerate(cells)
                        ]
                        if not any(c.strip() for c in new_cells):
                            neg_lines.add(ri)
                        masked[ri] = "| " + " | ".join(new_cells) + " |"
                _ = table_start
                continue

            if _NEG_LINE_RE.search(masked[i]):
                neg_lines.add(i)
                masked[i] = ""
            i += 1

    return masked, disabled, s06_override, neg_lines


def _is_disabled(disabled: Sequence[Set[str]], line_idx: int, rule: str) -> bool:
    if line_idx < 0 or line_idx >= len(disabled):
        return False
    ds = disabled[line_idx]
    return "*" in ds or rule.upper() in ds


def _excerpt(text: str, limit: int = 80) -> str:
    t = re.sub(r"\s+", " ", text).strip()
    return t if len(t) <= limit else t[: limit - 1] + "…"


def _parse_headings(
    masked_lines: Sequence[str], disabled: Sequence[Set[str]]
) -> List[Heading]:
    headings: List[Heading] = []
    for idx, line in enumerate(masked_lines):
        m = _MD_HEADING_RE.match(line)
        if not m:
            continue
        level = len(m.group(1))
        text = m.group(2).strip()
        system: Optional[str] = None
        num_tuple: Optional[Tuple[int, ...]] = None
        has_trailing_dot = False

        am = _ARABIC_HEADING_RE.match(text)
        if am:
            parts = tuple(int(p) for p in am.group(1).split("."))
            if parts[0] <= 99:
                system = "arabic"
                num_tuple = parts
                has_trailing_dot = am.group(2) in {".", "．", "、"}
        elif _CN_NUM_HEADING_RE.match(text):
            system = "zh_official"

        _ = disabled
        headings.append(
            Heading(
                line=idx + 1,
                level=level,
                text=text,
                system=system,
                num_tuple=num_tuple,
                has_trailing_dot=has_trailing_dot,
            )
        )
    return headings


def _s_sev(base: str, override: bool, rule: str) -> Tuple[str, str]:
    if override and rule in {"S-01", "S-02", "S-03"}:
        return "STYLE_PREF", "[S-06 override] "
    return base, ""


def _check_structure(
    headings: Sequence[Heading],
    disabled: Sequence[Set[str]],
    s06_override: bool,
) -> List[Issue]:
    issues: List[Issue] = []
    s01_lines: Set[int] = set()
    s02_lines: Set[int] = set()

    # S-02: Skipped Markdown heading levels
    prev_h: Optional[Heading] = None
    for h in headings:
        if prev_h is not None and h.level > prev_h.level + 1:
            if not _is_disabled(disabled, h.line - 1, "S-02"):
                sev, note = _s_sev("HARD_ERROR", s06_override, "S-02")
                issues.append(
                    Issue(
                        "S-02",
                        sev,
                        h.line,
                        f"{note}Heading level skipped: H{prev_h.level} -> H{h.level}",
                        _excerpt(h.text),
                    )
                )
                s02_lines.add(h.line)
        prev_h = h

    # S-01: Markdown heading hierarchy orphan subdivisions (ignore top-level H1)
    children_map: Dict[int, List[Heading]] = defaultdict(list)
    stack: List[Heading] = []
    for h in headings:
        while stack and stack[-1].level >= h.level:
            stack.pop()
        if stack:
            children_map[stack[-1].line].append(h)
        stack.append(h)

    for parent in headings:
        if parent.level < 2:
            continue
        kids = children_map.get(parent.line, [])
        if len(kids) == 1:
            lone = kids[0]
            if not _is_disabled(disabled, lone.line - 1, "S-01"):
                sev, note = _s_sev("HARD_ERROR", s06_override, "S-01")
                issues.append(
                    Issue(
                        "S-01",
                        sev,
                        lone.line,
                        f"{note}Orphan subdivision: single H{lone.level} under H{parent.level} ({_excerpt(parent.text, 30)})",
                        _excerpt(lone.text),
                    )
                )
                s01_lines.add(lone.line)

    # Decimal numbering checks (S-01, S-02, S-03)
    seen_tuples: Set[Tuple[int, ...]] = set()
    by_prefix: Dict[Tuple[int, ...], List[Heading]] = defaultdict(list)
    for h in headings:
        if h.system != "arabic" or h.num_tuple is None:
            continue
        t = h.num_tuple
        if len(t) >= 3 and t[:-1] not in seen_tuples and h.line not in s02_lines:
            if not _is_disabled(disabled, h.line - 1, "S-02"):
                sev, note = _s_sev("HARD_ERROR", s06_override, "S-02")
                parent_str = ".".join(str(x) for x in t[:-1])
                cur_str = ".".join(str(x) for x in t)
                issues.append(
                    Issue(
                        "S-02",
                        sev,
                        h.line,
                        f"{note}Skipped numbering level: {cur_str} appears without parent {parent_str}",
                        _excerpt(h.text),
                    )
                )
                s02_lines.add(h.line)
        seen_tuples.add(t)
        by_prefix[t[:-1]].append(h)

        # S-03: trailing dot
        if h.has_trailing_dot and not _is_disabled(disabled, h.line - 1, "S-03"):
            sev, note = _s_sev("HARD_ERROR", s06_override, "S-03")
            num_str = ".".join(str(x) for x in t)
            issues.append(
                Issue(
                    "S-03",
                    sev,
                    h.line,
                    f"{note}Trailing punctuation after heading number {num_str}",
                    _excerpt(h.text),
                )
            )

    # S-01 decimal orphan check
    for prefix, group in by_prefix.items():
        if len(prefix) >= 1:
            distinct_nums = {h.num_tuple[-1] for h in group if h.num_tuple is not None}
            if len(distinct_nums) == 1:
                lone = group[0]
                if lone.line not in s01_lines and not _is_disabled(disabled, lone.line - 1, "S-01"):
                    sev, note = _s_sev("HARD_ERROR", s06_override, "S-01")
                    num_str = ".".join(str(x) for x in (lone.num_tuple or ()))
                    issues.append(
                        Issue(
                            "S-01",
                            sev,
                            lone.line,
                            f"{note}Orphan decimal subdivision: {num_str} has no sibling",
                            _excerpt(lone.text),
                        )
                    )
                    s01_lines.add(lone.line)

    # S-03 discontinuous / non-monotonic sibling numbers
    for prefix, group in by_prefix.items():
        prev_num: Optional[int] = None
        seen_nums: Set[int] = set()
        for h in group:
            assert h.num_tuple is not None
            cur = h.num_tuple[-1]
            num_str = ".".join(str(x) for x in h.num_tuple)
            if cur in seen_nums:
                if not _is_disabled(disabled, h.line - 1, "S-03"):
                    sev, note = _s_sev("HARD_ERROR", s06_override, "S-03")
                    issues.append(
                        Issue("S-03", sev, h.line, f"{note}Duplicate heading number: {num_str}", _excerpt(h.text))
                    )
            elif prev_num is None and prefix != () and cur != 1:
                if not _is_disabled(disabled, h.line - 1, "S-03"):
                    sev, note = _s_sev("HARD_ERROR", s06_override, "S-03")
                    issues.append(
                        Issue("S-03", sev, h.line, f"{note}Subdivision numbering starts at {num_str} instead of 1", _excerpt(h.text))
                    )
            elif prev_num is not None and cur != prev_num + 1:
                if not _is_disabled(disabled, h.line - 1, "S-03"):
                    sev, note = _s_sev("HARD_ERROR", s06_override, "S-03")
                    issues.append(
                        Issue("S-03", sev, h.line, f"{note}Discontinuous heading numbering: {prev_num} -> {cur} ({num_str})", _excerpt(h.text))
                    )
            seen_nums.add(cur)
            prev_num = cur

    # S-03 mixed numbering systems at same heading level
    by_level: Dict[int, List[Heading]] = defaultdict(list)
    for h in headings:
        if h.level >= 2 and h.system is not None:
            by_level[h.level].append(h)
    for lvl, group in by_level.items():
        systems = {h.system for h in group}
        if "arabic" in systems and "zh_official" in systems:
            # Flag the first heading of the minority/later system
            first_sys = group[0].system
            offender = next(h for h in group if h.system != first_sys)
            if not _is_disabled(disabled, offender.line - 1, "S-03"):
                sev, note = _s_sev("HARD_ERROR", s06_override, "S-03")
                issues.append(
                    Issue(
                        "S-03",
                        sev,
                        offender.line,
                        f"{note}Mixed Arabic and Chinese official numbering at heading level H{lvl}",
                        _excerpt(offender.text),
                    )
                )

    # S-04: heading depth > 4
    for h in headings:
        depth = max(h.level, len(h.num_tuple) if h.num_tuple else 0)
        if depth > 4 and not _is_disabled(disabled, h.line - 1, "S-04"):
            issues.append(
                Issue("S-04", "WARNING", h.line, f"Heading depth exceeds limit of 4 (depth={depth})", _excerpt(h.text))
            )

    return issues


def _norm_kind(kind: str) -> str:
    low = kind.lower()
    if low == "fig.":
        return "Figure"
    if low == "figure":
        return "Figure"
    if low == "table":
        return "Table"
    return kind


def _check_figures_and_tables(
    masked_lines: Sequence[str], disabled: Sequence[Set[str]]
) -> List[Issue]:
    issues: List[Issue] = []
    captions: List[Tuple[int, str, str, str]] = []  # (line_idx, kind, num_str, text)

    for idx, line in enumerate(masked_lines):
        s = line.strip()
        if not s or _MD_HEADING_RE.match(s) or s.startswith("|"):
            continue
        cm = _CAPTION_RE.match(s)
        if cm:
            rest = (cm.group(3) or "").strip()
            is_prose = (
                len(s) > 95
                or s.endswith(("。", "；", ";"))
                or (":" not in s and "：" not in s and bool(_CAPTION_PROSE_VERB_RE.match(rest)))
            )
            if not is_prose:
                kind = _norm_kind(cm.group(1))
                num_str = cm.group(2)
                captions.append((idx, kind, num_str, s))
                continue

        # Bare unnumbered references (only on non-caption prose lines)
        if not _is_disabled(disabled, idx, "N-01"):
            bm = _BARE_REF_CN_RE.search(line) or _BARE_REF_EN_RE.search(line)
            if bm:
                issues.append(
                    Issue(
                        "N-01",
                        "HARD_ERROR",
                        idx + 1,
                        f"Bare unnumbered figure/table reference: '{bm.group(0)}' (cite explicit ID)",
                        _excerpt(line),
                    )
                )

    # Check cite-before-appear and sequential numbering
    seen_seq: Dict[str, List[Tuple[int, int, str]]] = defaultdict(list)
    for cap_idx, kind, num_str, cap_text in captions:
        if not _is_disabled(disabled, cap_idx, "N-01"):
            cited_before = False
            for j in range(cap_idx):
                lj = masked_lines[j]
                if not lj or _MD_HEADING_RE.match(lj):
                    continue
                for rm in _REF_RE.finditer(lj):
                    if _norm_kind(rm.group(1)) == kind and rm.group(2) == num_str:
                        cited_before = True
                        break
                if cited_before:
                    break
            if not cited_before:
                issues.append(
                    Issue(
                        "N-01",
                        "HARD_ERROR",
                        cap_idx + 1,
                        f"{kind} {num_str} appears before being cited in body text",
                        _excerpt(cap_text),
                    )
                )
        if num_str.isdigit():
            seen_seq[kind].append((cap_idx, int(num_str), cap_text))

    for kind, items in seen_seq.items():
        expected = 1
        seen_ids: Set[int] = set()
        for cap_idx, num_val, cap_text in items:
            if not _is_disabled(disabled, cap_idx, "N-01"):
                if num_val in seen_ids:
                    issues.append(
                        Issue("N-01", "HARD_ERROR", cap_idx + 1, f"Duplicate caption ID: {kind} {num_val}", _excerpt(cap_text))
                    )
                elif num_val != expected:
                    issues.append(
                        Issue(
                            "N-01",
                            "HARD_ERROR",
                            cap_idx + 1,
                            f"Non-sequential {kind} numbering: expected {expected}, found {num_val}",
                            _excerpt(cap_text),
                        )
                    )
            seen_ids.add(num_val)
            expected = num_val + 1

    return issues


def _overlaps_any(span: Tuple[int, int], protected_spans: Sequence[Tuple[int, int]]) -> bool:
    s, e = span
    return any(not (e <= ps or s >= pe) for ps, pe in protected_spans)


def _find_phrase_spans(line: str, phrases: Sequence[str], *, case_insensitive: bool = False) -> List[Tuple[int, int]]:
    spans: List[Tuple[int, int]] = []
    hay = line.lower() if case_insensitive else line
    for ph in phrases:
        needle = ph.lower() if case_insensitive else ph
        if not needle:
            continue
        start = 0
        while True:
            pos = hay.find(needle, start)
            if pos == -1:
                break
            spans.append((pos, pos + len(needle)))
            start = pos + 1
    return spans


def _is_in_suffix_blocklist(line: str, start: int, end: int, term: str, blocklist: Dict[str, List[str]]) -> bool:
    for compound in blocklist.get(term, []):
        lo = max(0, start - len(compound) + 1)
        hi = min(len(line), end + len(compound))
        seg = line[lo:hi]
        pos = 0
        while True:
            found = seg.find(compound, pos)
            if found == -1:
                break
            cs = lo + found
            ce = cs + len(compound)
            if cs <= start and end <= ce:
                return True
            pos = found + 1
    return False


def _split_paragraphs(masked_lines: Sequence[str]) -> List[Tuple[int, str]]:
    """Group consecutive prose lines into (start_line_1based, text) paragraphs."""
    paras: List[Tuple[int, str]] = []
    buf: List[str] = []
    start_line = 0
    for idx, line in enumerate(masked_lines):
        s = line.strip()
        if not s or _MD_HEADING_RE.match(s) or s.startswith("|") or re.match(r"^(?:[-*+]\s|\d+[.)]\s)", s):
            if buf:
                paras.append((start_line, " ".join(buf)))
                buf = []
            continue
        if not buf:
            start_line = idx + 1
        buf.append(s)
    if buf:
        paras.append((start_line, " ".join(buf)))
    return paras


def _check_rhythm(masked_lines: Sequence[str], disabled: Sequence[Set[str]]) -> List[Issue]:
    issues: List[Issue] = []
    en_abbrev_re = re.compile(r"\b(?:e\.g|i\.e|et al|vs|Dr|Mr|Ms|Mrs|Prof|Fig|Eq|Ref|No|p|pp)\.", re.IGNORECASE)

    for start_line, para in _split_paragraphs(masked_lines):
        cn_count = len(_CN_CHAR_RE.findall(para))
        en_words = len(_EN_WORD_RE.findall(para))

        if cn_count >= 30 and cn_count >= en_words * 2:
            if _is_disabled(disabled, start_line - 1, "ZH-08"):
                continue
            sents = [s.strip() for s in re.split(r"[。！？；]", para) if len(_CN_CHAR_RE.findall(s)) >= 8]
            lengths = [len(_CN_CHAR_RE.findall(s)) for s in sents]
            for i in range(0, len(lengths) - 3):
                win = lengths[i : i + 4]
                mean = sum(win) / 4.0
                if mean > 0 and all(abs(x - mean) / mean <= 0.15 for x in win):
                    issues.append(
                        Issue(
                            "ZH-08",
                            "STYLE_PREF",
                            start_line,
                            f"4+ consecutive CN sentences have nearly identical length (counts={win})",
                            _excerpt(para),
                        )
                    )
                    break
        elif en_words >= 28:
            if _is_disabled(disabled, start_line - 1, "EN-06"):
                continue
            cleaned = en_abbrev_re.sub(lambda m: m.group(0).replace(".", ""), para)
            sents = [s.strip() for s in re.split(r"[.!?](?=\s|$)", cleaned) if len(_EN_WORD_RE.findall(s)) >= 6]
            lengths = [len(_EN_WORD_RE.findall(s)) for s in sents]
            for i in range(0, len(lengths) - 3):
                win = lengths[i : i + 4]
                mean = sum(win) / 4.0
                if mean > 0 and all(abs(x - mean) / mean <= 0.15 for x in win):
                    issues.append(
                        Issue(
                            "EN-06",
                            "STYLE_PREF",
                            start_line,
                            f"4+ consecutive EN sentences have nearly identical length (words={win})",
                            _excerpt(para),
                        )
                    )
                    break
    return issues


def _lint_lines(
    raw_lines: Sequence[str],
    zh_lex: dict,
    en_lex: dict,
    *,
    draft: bool = False,
    dialect: str = "auto",
) -> List[Issue]:
    masked, disabled, s06_override, _ = preprocess_lines(raw_lines)
    issues: List[Issue] = []

    # Structural rules
    headings = _parse_headings(masked, disabled)
    issues.extend(_check_structure(headings, disabled, s06_override))

    # Figure / table rules (N-01)
    issues.extend(_check_figures_and_tables(masked, disabled))

    # Prepare lexicon patterns
    zh_buzz = zh_lex.get("buzzwords", [])
    zh_weak_re = [re.compile(p) for p in zh_lex.get("weak_verb_regexes", [])]
    zh_protected = zh_lex.get("protected_terms", [])
    zh_neg_re = [re.compile(p) for p in zh_lex.get("negative_parallelism_regexes", [])]
    zh_vague = zh_lex.get("vague_attributions", [])
    zh_conj = zh_lex.get("conjunction_watch", [])
    zh_syn_groups = zh_lex.get("synonym_groups", [])
    zh_suffix_block: Dict[str, List[str]] = zh_lex.get("suffix_blocklist", {})
    zh_placeholders = zh_lex.get("placeholders", [])

    en_tells = en_lex.get("ai_tell_words", [])
    en_domain_exc = en_lex.get("domain_exceptions", [])
    en_nom: Dict[str, str] = en_lex.get("nominalizations", {})
    en_meta = en_lex.get("metadiscourse_openers", [])
    en_neg_re = [re.compile(p, re.IGNORECASE) for p in en_lex.get("negative_parallelism_regexes", [])]
    en_copula = en_lex.get("copula_avoidance", [])
    en_vague = en_lex.get("vague_attributions", [])
    us_uk_pairs: List[Tuple[str, str]] = [
        (str(pair[0]).lower(), str(pair[1]).lower())
        for pair in en_lex.get("us_uk_pairs", [])
        if len(pair) == 2 and (str(pair[0]).lower(), str(pair[1]).lower()) not in _AMBIGUOUS_US_UK
    ]

    # Compile placeholder patterns
    ph_patterns: List[Tuple[str, re.Pattern[str]]] = []
    for ph in zh_placeholders:
        if ph == "待补":
            ph_patterns.append((ph, re.compile(r"(?<![有还需])待补(?![充完])")))
        elif re.match(r"^[A-Z]+$", ph):
            ph_patterns.append((ph, re.compile(rf"\b{re.escape(ph)}\b")))
        else:
            ph_patterns.append((ph, re.compile(re.escape(ph))))
    ph_patterns.append(("XX", re.compile(r"(?<![A-Za-z0-9_])XX(?![A-Za-z0-9_])")))

    # Collectors for doc-wide rules
    en_tell_hits: List[Tuple[int, str, str, str]] = []  # (line_idx, canon, matched, line)
    us_hits: List[Tuple[int, str, str]] = []
    uk_hits: List[Tuple[int, str, str]] = []
    syn_hits: List[Dict[str, List[int]]] = [defaultdict(list) for _ in zh_syn_groups]

    for idx, line in enumerate(masked):
        if not line.strip():
            continue
        is_heading = bool(_MD_HEADING_RE.match(line))

        # N-03 SI spacing & pluralized units
        if not _is_disabled(disabled, idx, "N-03"):
            for m in _SI_NO_SPACE_RE.finditer(line):
                issues.append(
                    Issue("N-03", "WARNING", idx + 1, f"Missing space between value and SI unit: '{m.group(0)}' -> '{m.group(1)} {m.group(2)}'", _excerpt(line))
                )
            for m in _SI_SINGLE_NO_SPACE_RE.finditer(line):
                tok = m.group(0)
                if re.match(r"^[248]K$", tok):
                    continue
                issues.append(
                    Issue("N-03", "WARNING", idx + 1, f"Missing space between value and SI unit: '{tok}' -> '{m.group(1)} {m.group(2)}'", _excerpt(line))
                )
            for m in _SI_PLURAL_RE.finditer(line):
                issues.append(
                    Issue("N-03", "WARNING", idx + 1, f"Pluralized SI unit symbol: '{m.group(0)}' (unit symbols must not take 's')", _excerpt(line))
                )

        # N-04 hyphen range with units / percent
        if not _is_disabled(disabled, idx, "N-04"):
            for m in _HYPHEN_RANGE_RE.finditer(line):
                issues.append(
                    Issue("N-04", "WARNING", idx + 1, f"Use en dash (–) or wave dash (～) for numeric range: '{m.group(0)}'", _excerpt(line))
                )

        # N-08 unresolved placeholders
        if not _is_disabled(disabled, idx, "N-08"):
            ph_sev = "WARNING" if draft else "HARD_ERROR"
            for label, pat in ph_patterns:
                if pat.search(line):
                    issues.append(
                        Issue("N-08", ph_sev, idx + 1, f"Unresolved placeholder found: {label}", _excerpt(line))
                    )
                    break

        # E-04 vague attributions (CN/EN)
        if not _is_disabled(disabled, idx, "E-04"):
            for term in zh_vague:
                pos = line.find(term)
                if pos != -1:
                    window = line[max(0, pos - 20) : pos + len(term) + 80]
                    if not _ADJ_CITE_RE.search(window):
                        issues.append(
                            Issue("E-04", "WARNING", idx + 1, f"Vague attribution without citation: '{term}'", _excerpt(line))
                        )
            for term in en_vague:
                m = re.search(rf"\b{re.escape(term)}\b", line, re.IGNORECASE)
                if m:
                    window = line[max(0, m.start() - 20) : m.end() + 80]
                    if not _ADJ_CITE_RE.search(window):
                        issues.append(
                            Issue("E-04", "WARNING", idx + 1, f"Vague attribution without citation: '{m.group(0)}'", _excerpt(line))
                        )

        # ZH-05 weak verb + nominalization (respect protected_terms)
        if not _is_disabled(disabled, idx, "ZH-05"):
            prot_spans = _find_phrase_spans(line, zh_protected)
            for pat in zh_weak_re:
                for m in pat.finditer(line):
                    if not _overlaps_any(m.span(), prot_spans):
                        issues.append(
                            Issue("ZH-05", "WARNING", idx + 1, f"Weak verb / nominalization: '{m.group(0)}'", _excerpt(line))
                        )

        # ZH-09 buzzwords
        if not _is_disabled(disabled, idx, "ZH-09"):
            prot_spans = _find_phrase_spans(line, zh_protected)
            for bw in zh_buzz:
                for span in _find_phrase_spans(line, [bw]):
                    if not _overlaps_any(span, prot_spans):
                        issues.append(
                            Issue("ZH-09", "WARNING", idx + 1, f"Avoid vague buzzword: '{bw}'", _excerpt(line))
                        )
                        break

        # ZH-10 negative parallelism
        if not _is_disabled(disabled, idx, "ZH-10"):
            for pat in zh_neg_re:
                m = pat.search(line)
                if m:
                    issues.append(
                        Issue("ZH-10", "WARNING", idx + 1, f"Formulaic negative parallelism: '{m.group(0)}'", _excerpt(line))
                    )
                    break

        # ZH-12 synonym drift tracking (skip headings)
        if not is_heading and not _is_disabled(disabled, idx, "ZH-12"):
            for gi, group in enumerate(zh_syn_groups):
                for term in group:
                    pos = 0
                    while True:
                        found = line.find(term, pos)
                        if found == -1:
                            break
                        if not _is_in_suffix_blocklist(line, found, found + len(term), term, zh_suffix_block):
                            syn_hits[gi][term].append(idx + 1)
                        pos = found + len(term)

        # EN-01 nominalizations
        if not _is_disabled(disabled, idx, "EN-01"):
            for phrase, repl in en_nom.items():
                if re.search(rf"\b{re.escape(phrase)}\b", line, re.IGNORECASE):
                    issues.append(
                        Issue("EN-01", "WARNING", idx + 1, f"Unpack nominalization: '{phrase}' -> '{repl}'", _excerpt(line))
                    )

        # EN-03 metadiscourse openers
        if not _is_disabled(disabled, idx, "EN-03"):
            for phrase in en_meta:
                if re.search(rf"(?:^|[.!?]\s+){re.escape(phrase)}", line, re.IGNORECASE):
                    issues.append(
                        Issue("EN-03", "WARNING", idx + 1, f"Cut metadiscourse opener: '{phrase}'", _excerpt(line))
                    )

        # EN-07 AI-tell words (respect domain_exceptions)
        if not _is_disabled(disabled, idx, "EN-07"):
            exc_spans = _find_phrase_spans(line, en_domain_exc, case_insensitive=True)
            for word in en_tells:
                for m in re.finditer(rf"\b{re.escape(word)}\b", line, re.IGNORECASE):
                    if _overlaps_any(m.span(), exc_spans):
                        continue
                    lw = word.lower()
                    canon = _EN_TELL_CANON.get(lw, lw)
                    en_tell_hits.append((idx, canon, m.group(0), line))

        # EN-08 negative parallelism & copula avoidance
        if not _is_disabled(disabled, idx, "EN-08"):
            hit_en08 = False
            for pat in en_neg_re:
                m = pat.search(line)
                if m:
                    issues.append(
                        Issue("EN-08", "WARNING", idx + 1, f"Formulaic negative parallelism: '{m.group(0).strip()}'", _excerpt(line))
                    )
                    hit_en08 = True
                    break
            if not hit_en08:
                for cp in en_copula:
                    m = re.search(rf"\b{re.escape(cp)}\b", line, re.IGNORECASE)
                    if m:
                        issues.append(
                            Issue("EN-08", "WARNING", idx + 1, f"Copula avoidance: '{m.group(0)}' (prefer 'is'/'are')", _excerpt(line))
                        )
                        break

        # EN-10 US/UK spelling tracking
        if not _is_disabled(disabled, idx, "EN-10"):
            for us, uk in us_uk_pairs:
                for m in re.finditer(rf"\b{re.escape(us)}\b", line, re.IGNORECASE):
                    if not m.group(0).isupper():
                        us_hits.append((idx + 1, m.group(0), line))
                for m in re.finditer(rf"\b{re.escape(uk)}\b", line, re.IGNORECASE):
                    if not m.group(0).isupper():
                        uk_hits.append((idx + 1, m.group(0), line))

    # ZH-03 conjunction overload per paragraph
    for start_line, para in _split_paragraphs(masked):
        if _is_disabled(disabled, start_line - 1, "ZH-03"):
            continue
        cn_chars = len(_CN_CHAR_RE.findall(para))
        if cn_chars < 30:
            continue
        hits = sum(para.count(c) for c in zh_conj)
        if hits >= 3 and hits * 120 >= 3 * cn_chars:
            issues.append(
                Issue(
                    "ZH-03",
                    "WARNING",
                    start_line,
                    f"Conjunction overload: {hits} markers in {cn_chars} CN chars ({hits * 120 / cn_chars:.1f} per 120 chars)",
                    _excerpt(para),
                )
            )

    # ZH-12 emit synonym drift issues
    for gi, term_map in enumerate(syn_hits):
        if len(term_map) >= 2:
            summary = ", ".join(f"{t}({len(ls)}x)" for t, ls in term_map.items())
            secondary_terms = list(term_map.items())[1:]
            first_sec_term, first_sec_lines = secondary_terms[0]
            issues.append(
                Issue(
                    "ZH-12",
                    "WARNING",
                    first_sec_lines[0],
                    f"Synonym drift across document: {summary} (pick one consistent term)",
                    f"First variant '{first_sec_term}' at line {first_sec_lines[0]}",
                )
            )

    # EN-07 emit AI-tell issues (cluster threshold: WARNING if >=2 distinct tells)
    if en_tell_hits:
        distinct = {canon for _, canon, _, _ in en_tell_hits}
        sev = "WARNING" if len(distinct) >= 2 else "STYLE_PREF"
        seen_line_canon: Set[Tuple[int, str]] = set()
        for idx, canon, matched, line in en_tell_hits:
            if (idx, canon) in seen_line_canon:
                continue
            seen_line_canon.add((idx, canon))
            issues.append(
                Issue(
                    "EN-07",
                    sev,
                    idx + 1,
                    f"AI-tell expression ({len(distinct)} distinct in doc): '{matched}'",
                    _excerpt(line),
                )
            )

    # EN-10 emit US/UK dialect issues
    if dialect == "auto":
        if us_hits and uk_hits:
            offenders = uk_hits if len(uk_hits) <= len(us_hits) else us_hits
            maj = "US" if len(uk_hits) <= len(us_hits) else "UK"
            other = "UK" if maj == "US" else "US"
            seen_en10: Set[Tuple[int, str]] = set()
            for ln, word, text in offenders:
                if (ln, word.lower()) in seen_en10:
                    continue
                seen_en10.add((ln, word.lower()))
                issues.append(
                    Issue("EN-10", "HARD_ERROR", ln, f"Mixed US/UK spelling: {other} '{word}' in predominantly {maj} document", _excerpt(text))
                )
    elif dialect == "us":
        for ln, word, text in uk_hits:
            issues.append(Issue("EN-10", "HARD_ERROR", ln, f"UK spelling '{word}' violates --dialect us", _excerpt(text)))
    elif dialect == "uk":
        for ln, word, text in us_hits:
            issues.append(Issue("EN-10", "HARD_ERROR", ln, f"US spelling '{word}' violates --dialect uk", _excerpt(text)))

    # ZH-08 / EN-06 rhythm check
    issues.extend(_check_rhythm(masked, disabled))

    issues.sort(key=lambda x: (SEVERITY_ORDER.get(x.severity, 9), x.line, x.rule))
    return issues


def _norm_qty(s: str) -> str:
    return re.sub(r"[\s,]+", "", s)


def _extract_invariants(
    raw_lines: Sequence[str], zh_lex: dict, en_lex: dict
) -> Dict[str, Counter]:
    masked, _, _, _ = preprocess_lines(
        raw_lines, mask_inline_code=False, mask_neg_examples=False
    )
    text = "\n".join(masked)

    quantities: Counter = Counter()
    citations: Counter = Counter()
    math_spans: Counter = Counter()
    modals: Counter = Counter()

    # Track consumed spans for quantities/dates/citations so bare numbers don't double-count
    consumed_text = text

    # 1. Math spans
    for m in _DIFF_DISPLAY_MATH_RE.finditer(text):
        math_spans[re.sub(r"\s+", " ", m.group(1).strip())] += 1
    no_disp = _DIFF_DISPLAY_MATH_RE.sub(" ", text)
    for m in _DIFF_INLINE_MATH_RE.finditer(no_disp):
        inner = m.group(1).strip()
        if not re.match(r"^[\d,.\s]+$", inner):
            math_spans[re.sub(r"\s+", " ", inner)] += 1

    # 2. Citations
    for pat in (_DIFF_CITE_BRACKET_RE, _DIFF_CITE_STD_RE, _DIFF_CITE_AUTH_RE):
        for m in pat.finditer(consumed_text):
            val = re.sub(r"\s+", " ", m.group(0).strip())
            # Skip Markdown task checkboxes or link texts if bracketed
            citations[val] += 1
        consumed_text = pat.sub(" ", consumed_text)

    # 3. Dates & quantities with units/currency/percent
    for m in _DIFF_DATE_RE.finditer(consumed_text):
        quantities[m.group(0).strip()] += 1
    consumed_text = _DIFF_DATE_RE.sub(" ", consumed_text)

    for m in _DIFF_QTY_RE.finditer(consumed_text):
        quantities[_norm_qty(m.group(0))] += 1
    consumed_text = _DIFF_QTY_RE.sub(" ", consumed_text)

    # Also capture remaining standalone numbers (>= 2 digits or decimals)
    for m in _DIFF_BARE_NUM_RE.finditer(consumed_text):
        val = m.group(0).replace(",", "")
        if len(val) >= 2 or "." in val:
            quantities[val] += 1

    # 4. Modals & epistemic invariants (greedy longest-match!)
    zh_modals = sorted(set(zh_lex.get("modal_invariants", [])), key=len, reverse=True)
    if zh_modals:
        zh_modal_re = re.compile("|".join(re.escape(w) for w in zh_modals))
        for m in zh_modal_re.finditer(text):
            modals[m.group(0)] += 1

    en_modals = sorted(set(en_lex.get("modal_invariants", [])), key=len, reverse=True)
    if en_modals:
        en_modal_re = re.compile(
            r"\b(?:" + "|".join(re.escape(w) for w in en_modals) + r")\b",
            re.IGNORECASE,
        )
        for m in en_modal_re.finditer(text):
            modals[m.group(0).lower()] += 1

    return {
        "quantities": quantities,
        "citations": citations,
        "math_spans": math_spans,
        "modals": modals,
    }


def diff_lines(
    before_lines: Sequence[str],
    after_lines: Sequence[str],
    zh_lex: dict,
    en_lex: dict,
) -> List[Issue]:
    inv_before = _extract_invariants(before_lines, zh_lex, en_lex)
    inv_after = _extract_invariants(after_lines, zh_lex, en_lex)
    issues: List[Issue] = []

    labels = {
        "quantities": "numeric/date/unit",
        "citations": "citation/standard",
        "math_spans": "formula/math",
        "modals": "modal/epistemic",
    }
    for cat in ("quantities", "citations", "math_spans", "modals"):
        missing = inv_before[cat] - inv_after[cat]
        added = inv_after[cat] - inv_before[cat]
        if not missing and not added:
            continue
        label = labels[cat]
        if missing:
            parts = [f"{k} (x{v})" if v > 1 else k for k, v in missing.items()]
            issues.append(
                Issue(
                    "E-02",
                    "HARD_ERROR",
                    1,
                    f"Revision invariant missing [{label}]: {', '.join(parts)}",
                )
            )
        if added:
            parts = [f"{k} (x{v})" if v > 1 else k for k, v in added.items()]
            issues.append(
                Issue(
                    "E-02",
                    "HARD_ERROR",
                    1,
                    f"Revision invariant added/shifted [{label}]: {', '.join(parts)}",
                )
            )
    return issues


def _summary(issues: Sequence[Issue]) -> Dict[str, int]:
    counts = {"HARD_ERROR": 0, "WARNING": 0, "STYLE_PREF": 0}
    for iss in issues:
        counts[iss.severity] = counts.get(iss.severity, 0) + 1
    return counts


def _format_text(issues: Sequence[Issue], title: str) -> str:
    counts = _summary(issues)
    lines = [
        f"writing-lint: {title}",
        f"Summary: {counts['HARD_ERROR']} HARD_ERROR, {counts['WARNING']} WARNING, {counts['STYLE_PREF']} STYLE_PREF",
    ]
    for iss in issues:
        loc = f"L{iss.line}"
        extra = f" | {iss.excerpt}" if iss.excerpt else ""
        lines.append(f"[{iss.severity}] {iss.rule} {loc}: {iss.message}{extra}")
    if not issues:
        lines.append("PASS: no issues found.")
    return "\n".join(lines)


def _run_selftest(zh_lex: dict, en_lex: dict) -> int:
    # 1. Structure + N-01/03/08 + ZH rules
    sample_bad = [
        "# 投标方案",
        "## 1. 总则",
        "#### 1.1.1 孤立跳级",
        "如下图所示，面积为120m²，待补内容[待确认]。",
        "我们对方案进行了评估，赋能业务闭环。",
        "客户提交需求后，使用方确认结果。",
    ]
    res = _lint_lines(sample_bad, zh_lex, en_lex)
    rules = {i.rule for i in res}
    for req in ("S-01", "S-02", "S-03", "N-01", "N-03", "N-08", "ZH-05", "ZH-09", "ZH-12"):
        assert req in rules, f"selftest expected {req}, got {rules}"

    # 2. --draft downgrades N-08
    res_draft = _lint_lines(["数据[待确认]"], zh_lex, en_lex, draft=True)
    n08 = [i for i in res_draft if i.rule == "N-08"]
    assert n08 and all(i.severity == "WARNING" for i in n08), f"expected draft WARNING, got {n08}"

    # 3. S-06 override downgrades S-01/S-02/S-03
    res_ovr = _lint_lines(["<!-- template-override: tender -->", "# T", "### 1.1.1 X"], zh_lex, en_lex)
    s_issues = [i for i in res_ovr if i.rule in {"S-01", "S-02", "S-03"}]
    assert s_issues and all(i.severity == "STYLE_PREF" for i in s_issues), f"S-06 override failed: {s_issues}"

    # 4. Suffix guard + domain exception + ambiguous practice/licence
    sample_ok = [
        "# Clean Report",
        "## 1 Overview",
        "客户端发起请求，客户确认无误。检查点已记录，检查结果一致。",
        "We analyze landscape architecture using robust optimization.",
        "The practice requires a license.",
    ]
    res_ok = _lint_lines(sample_ok, zh_lex, en_lex)
    bad_ok = [i for i in res_ok if i.severity in {"HARD_ERROR", "WARNING"}]
    assert not bad_ok, f"unexpected false positives: {bad_ok}"

    # 5. EN-10 dialect mixing
    res_en = _lint_lines(["We analyze data and optimise layouts."], zh_lex, en_lex)
    assert any(i.rule == "EN-10" and i.severity == "HARD_ERROR" for i in res_en), f"EN-10 failed: {res_en}"

    # 6. Diff greedy longest-match + invariant drift
    inv = _extract_invariants(["不能排除风险，不应忽略，可能延迟。"], zh_lex, en_lex)
    assert inv["modals"].get("不能排除") == 1 and inv["modals"].get("能", 0) == 0, f"greedy fail: {inv['modals']}"
    assert inv["modals"].get("不应") == 1 and inv["modals"].get("应", 0) == 0, f"greedy fail: {inv['modals']}"
    assert inv["modals"].get("可能") == 1 and inv["modals"].get("可", 0) == 0, f"greedy fail: {inv['modals']}"

    d_issues = diff_lines(
        ["预算 120 万元，详见 [1]。方案宜分期推进，可能延误。"],
        ["方案必须分期推进，必然延误。"],
        zh_lex,
        en_lex,
    )
    joined = "\n".join(i.message for i in d_issues)
    for tok in ("120万元", "[1]", "宜", "必须", "可能", "必然"):
        assert tok in joined, f"diff missing '{tok}': {joined}"

    print("SELFTEST PASS: all assertions succeeded.")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Zero-dependency bilingual scientific & professional writing linter."
    )
    parser.add_argument("input", nargs="?", help="File to lint (.md, .txt, .html, .docx)")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--draft", action="store_true", help="Downgrade N-08 placeholders to WARNING")
    parser.add_argument("--dialect", choices=("auto", "us", "uk"), default="auto")
    parser.add_argument("--diff", nargs=2, metavar=("BEFORE", "AFTER"), help="Run E-02 revision invariant diff")
    parser.add_argument("--selftest", action="store_true", help="Run built-in smoke tests")
    args = parser.parse_args(argv)

    zh_lex, en_lex = load_lexicons()

    if args.selftest:
        return _run_selftest(zh_lex, en_lex)

    if args.diff:
        p_before, p_after = Path(args.diff[0]), Path(args.diff[1])
        before_lines = load_document(p_before)
        after_lines = load_document(p_after)
        issues = diff_lines(before_lines, after_lines, zh_lex, en_lex)
        if args.format == "json":
            print(
                json.dumps(
                    {
                        "mode": "diff",
                        "before": str(p_before),
                        "after": str(p_after),
                        "summary": _summary(issues),
                        "issues": [i.to_dict() for i in issues],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            print(_format_text(issues, f"diff {p_before} -> {p_after}"))
        return 1 if any(i.severity == "HARD_ERROR" for i in issues) else 0

    if not args.input:
        parser.error("Provide an input file path, --diff BEFORE AFTER, or --selftest.")

    target = Path(args.input)
    raw_lines = load_document(target)
    issues = _lint_lines(raw_lines, zh_lex, en_lex, draft=args.draft, dialect=args.dialect)

    if args.format == "json":
        print(
            json.dumps(
                {
                    "mode": "lint",
                    "file": str(target),
                    "summary": _summary(issues),
                    "issues": [i.to_dict() for i in issues],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(_format_text(issues, str(target)))

    return 1 if any(i.severity == "HARD_ERROR" for i in issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
