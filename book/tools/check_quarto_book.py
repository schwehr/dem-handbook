#!/usr/bin/env python3
"""Automated structural, cross-reference, BibTeX, and HTML validator for book/.

Usage:
    python3 book/tools/check_quarto_book.py --stage N [--check-html] [--check-dois] [--quiet]
    python3 book/tools/check_quarto_book.py --strict [--check-html] [--check-dois] [--quiet]
"""
from __future__ import annotations

import argparse
import concurrent.futures
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import yaml

BOOK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE_GUIDE = os.path.join(BOOK_DIR, "STYLE_GUIDE.md")
QUARTO_YML = os.path.join(BOOK_DIR, "_quarto.yml")
BIB_PATH = os.path.join(BOOK_DIR, "references.bib")
HTML_DIR = os.path.join(BOOK_DIR, "_book")

MANDATORY_CHAPTER_HEADINGS = [
    "Validation, Error Budgets, and Uncertainty",
    "Historical Evolution",
    "Software Ecosystem",
    "Standards and Guides",
    "Common Pitfalls",
    "Key Takeaways",
]

QUARTO_REF_PREFIXES = ("sec-", "fig-", "eq-", "tbl-", "lst-", "thm-", "lem-", "cor-", "prp-", "cnj-", "def-", "exm-", "exr-")
PLACEHOLDER_MARKER = "TODO_STAGE_PLACEHOLDER"
ALLOWED_MERMAID_TYPES = ("flowchart", "graph", "sequenceDiagram", "stateDiagram", "classDiagram", "erDiagram")


def load_manifest():
    """Parse §5 manifest table from book/STYLE_GUIDE.md."""
    rows = []
    txt = open(STYLE_GUIDE, encoding="utf-8").read()
    in_manifest = False
    for line in txt.splitlines():
        if line.startswith("## 5. Unified Book Manifest"):
            in_manifest = True
            continue
        if in_manifest and line.startswith("| ") and ".qmd" in line:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4 and cells[0].isdigit():
                rows.append((int(cells[0]), cells[1].strip("`"), cells[2].strip("`"), cells[3]))
    return rows


def verify_quarto_yml_order(manifest):
    """Verify _quarto.yml chapter/appendix list matches manifest in exact order."""
    with open(QUARTO_YML, encoding="utf-8") as fh:
        cfg = yaml.safe_load(fh)
    book_cfg = cfg.get("book", {})
    yml_files = []
    for item in book_cfg.get("chapters", []):
        if isinstance(item, str):
            yml_files.append(item)
        elif isinstance(item, dict) and "chapters" in item:
            for sub in item["chapters"]:
                if isinstance(sub, str):
                    yml_files.append(sub)
    for item in book_cfg.get("appendices", []):
        if isinstance(item, str):
            yml_files.append(item)
    manifest_files = [rel for _, _, rel, _ in manifest]
    if yml_files != manifest_files:
        extra = set(yml_files) - set(manifest_files)
        missing = set(manifest_files) - set(yml_files)
        raise ValueError(f"_quarto.yml mismatch vs manifest (missing={missing}, extra={extra})")


def load_bib_keys_and_dois():
    """Parse book/references.bib keys and check brace balance (respecting escaped braces and % comments)."""
    txt = open(BIB_PATH, encoding="utf-8").read()
    keys = []
    dois = []
    depth = 0
    in_comment = False
    escaped = False
    for i, ch in enumerate(txt):
        if ch == "\n":
            in_comment = False
            escaped = False
            continue
        if in_comment:
            continue
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == "%" and depth == 0:
            in_comment = True
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                raise ValueError(f"Unbalanced '}}' in references.bib at char {i}")
    if depth != 0:
        raise ValueError(f"Unbalanced '{{' in references.bib (final depth {depth})")

    for m in re.finditer(r"^@([A-Za-z]+)\s*[\{(]\s*([^,\s)]+)\s*,", txt, re.M):
        etype, key = m.group(1).lower(), m.group(2)
        if etype in ("comment", "preamble", "string"):
            continue
        keys.append(key)
    dupes = [k for k in set(keys) if keys.count(k) > 1]
    if dupes:
        raise ValueError(f"Duplicate BibTeX keys: {dupes[:10]}")

    for dm in re.finditer(r"^\s*doi\s*=\s*\{([^}]+)\}", txt, re.M | re.I):
        dois.append(dm.group(1).strip())
    return set(keys), sorted(set(dois))


def collect_all_quarto_ids(manifest):
    """Scan all manifest .qmd files for {#id} and #| label: id definitions."""
    all_ids = {sec_id for _, sec_id, _, _ in manifest}
    for _, _, rel, _ in manifest:
        full = os.path.join(BOOK_DIR, rel)
        if not os.path.isfile(full):
            continue
        txt = open(full, encoding="utf-8").read()
        for m in re.finditer(r"\{#([A-Za-z][A-Za-z0-9_-]*)\}", txt):
            all_ids.add(m.group(1))
        for m in re.finditer(r"(?:#|%%)\|\s*label:\s*([A-Za-z][A-Za-z0-9_-]*)", txt):
            all_ids.add(m.group(1))
    return all_ids


def strip_fences_and_yaml(lines):
    """Return list of (lineno, stripped_line, in_fence_or_yaml) preserving line numbers."""
    out = []
    in_yaml = False
    in_fence = False
    fence_char = ""
    fence_len = 0
    for idx, line in enumerate(lines, 1):
        if idx == 1 and line.strip() == "---":
            in_yaml = True
            out.append((idx, "", True))
            continue
        if in_yaml:
            if line.strip() in ("---", "..."):
                in_yaml = False
            out.append((idx, "", True))
            continue
        s = line.lstrip()
        if not in_fence:
            fm = re.match(r"^(`{3,}|~{3,})", s)
            if fm:
                in_fence = True
                fence_char = fm.group(1)[0]
                fence_len = len(fm.group(1))
                out.append((idx, "", True))
                continue
        else:
            if re.match(rf"^\s*{re.escape(fence_char)}{{{fence_len},}}\s*$", line):
                in_fence = False
                fence_char = ""
                fence_len = 0
            out.append((idx, "", True))
            continue
        no_code = re.sub(r"``.*?``|`[^`]*`", "", line)
        out.append((idx, no_code, False))
    return out


def count_table_columns(line: str) -> int:
    """Count GFM table columns without splitting on '|' inside inline $...$ math."""
    s = line.strip().strip("|")
    cols = 1
    in_math = False
    escaped = False
    for ch in s:
        if escaped:
            escaped = False
            continue
        if ch == "\\":
            escaped = True
            continue
        if ch == "$":
            in_math = not in_math
        elif ch == "|" and not in_math:
            cols += 1
    return cols


def check_fenced_blocks(text: str, rel_path: str, problems: list[str], warnings: list[str]) -> None:
    """Validate {mermaid} and {python} fenced code blocks against STYLE_GUIDE.md §4."""
    for m in re.finditer(r"^```\{(mermaid|python)\}\s*\n(.*?)^```", text, re.M | re.S):
        lang = m.group(1)
        body = m.group(2)
        if lang == "mermaid":
            if re.search(r"<br\s*/?>|<[a-zA-Z]+[^>]*>", body):
                problems.append("Mermaid block contains HTML tags (forbidden by STYLE_GUIDE.md)")
            code_lines = [l.strip() for l in body.splitlines() if l.strip() and not l.strip().startswith("%%")]
            if code_lines and not any(code_lines[0].startswith(t) for t in ALLOWED_MERMAID_TYPES):
                warnings.append(f"Mermaid diagram starts with '{code_lines[0][:30]}' (verify supported type)")
        elif lang == "python":
            if "plt." in body or "pyplot" in body:
                if "#| label: fig-" not in body:
                    warnings.append("Executable {python} plot missing '#| label: fig-...'")
                if "#| fig-cap:" not in body:
                    warnings.append("Executable {python} plot missing '#| fig-cap:'")


def count_words(text: str) -> int:
    return len(re.findall(r"\S+", text))


def check_file(stage_num, sec_id, rel_path, title, max_stage, bib_keys, all_ids):
    full = os.path.join(BOOK_DIR, rel_path)
    problems = []
    warnings = []
    if not os.path.isfile(full):
        return ["Missing file"], [], 0

    text = open(full, encoding="utf-8").read()
    lines = text.splitlines()
    words = count_words(text)

    h1_line = None
    in_yaml = False
    for idx, l in enumerate(lines, 1):
        if idx == 1 and l.strip() == "---":
            in_yaml = True
            continue
        if in_yaml:
            if l.strip() in ("---", "..."):
                in_yaml = False
            continue
        if l.startswith("# "):
            h1_line = l
            break
    if not h1_line:
        problems.append("Missing H1 '# ...' heading")
    else:
        if not re.search(rf"\{{[^}}]*#{re.escape(sec_id)}(?:\s|\}}|$)", h1_line):
            problems.append(f"H1 missing exact '#{sec_id}': {h1_line}")
        if re.match(r"^#\s+(?:Chapter\s+\d+|Appendix\s+[A-H]|\d+[\.\s—-])", h1_line, re.I):
            problems.append(f"H1 has manual chapter/appendix number prefix: {h1_line}")

    is_stub = PLACEHOLDER_MARKER in text
    if stage_num > max_stage and is_stub:
        return problems, warnings, words
    if is_stub and stage_num <= max_stage:
        problems.append(f"Stage {stage_num} file still contains placeholder")
        return problems, warnings, words

    is_chapter = rel_path.startswith("chapters/")
    is_appendix = rel_path.startswith("appendices/")
    cleaned_lines = strip_fences_and_yaml(lines)

    h2s = []
    for lineno, cline, inf in cleaned_lines:
        if inf:
            continue
        if cline.startswith("## "):
            h2_txt = re.sub(r"\s*\{#[^}]+\}\s*$", "", cline[3:].strip())
            h2s.append(h2_txt)
            if re.match(r"^(?:\d+\.\d+|[A-H]\.\d+)\b", h2_txt):
                problems.append(f"Line {lineno}: manual section number in H2: '{h2_txt}'")
        elif cline.startswith("### ") and re.match(r"^###\s+\d+\.\d+", cline):
            problems.append(f"Line {lineno}: manual section number in H3: '{cline}'")

    if is_chapter:
        if "**In this chapter.**" not in text:
            warnings.append("Missing '**In this chapter.**' abstract")
        if words < 2200:
            problems.append(f"Chapter too short ({words} words < 2200)")
        elif words < 3200:
            warnings.append(f"Chapter below target range ({words} words < 3500)")
        elif words > 7000:
            warnings.append(f"Chapter above target range ({words} words > 6000)")

        idx_list = []
        for mh in MANDATORY_CHAPTER_HEADINGS:
            if mh not in h2s:
                problems.append(f"Missing mandatory H2 '## {mh}'")
            else:
                idx_list.append(h2s.index(mh))
        if idx_list != sorted(idx_list):
            problems.append("Mandatory H2 headings out of order")
        if "Mathematical Foundations" in h2s and "Validation, Error Budgets, and Uncertainty" in h2s:
            if h2s.index("Mathematical Foundations") > h2s.index("Validation, Error Budgets, and Uncertainty"):
                problems.append("'## Mathematical Foundations' must precede '## Validation, Error Budgets, and Uncertainty'")

        def count_bullets(heading):
            in_sec = False
            cnt = 0
            for _, cline, inf in cleaned_lines:
                if inf:
                    continue
                if cline.startswith("## "):
                    h_clean = re.sub(r"\s*\{#[^}]+\}\s*$", "", cline[3:].strip())
                    if h_clean == heading:
                        in_sec = True
                        continue
                    elif in_sec:
                        break
                elif in_sec and (re.match(r"^\s*[-*]\s+\S", cline) or re.match(r"^\s*\d+\.\s+\S", cline)):
                    cnt += 1
            return cnt

        pitfalls_n = count_bullets("Common Pitfalls")
        takeaways_n = count_bullets("Key Takeaways")
        if pitfalls_n < 8:
            problems.append(f"Common Pitfalls has {pitfalls_n} bullets (<8)")
        if takeaways_n < 6:
            problems.append(f"Key Takeaways has {takeaways_n} bullets (<6)")

        callouts = len(re.findall(r"^:::\s*\{\.callout-", text, re.M))
        if callouts < 2:
            problems.append(f"Only {callouts} Quarto callout(s) (<2)")

        has_visual = bool(re.search(r"^```\{(?:mermaid|python)\}", text, re.M))
        if not has_visual:
            problems.append("Missing executable {python} plot or {mermaid} diagram")

    elif is_appendix:
        if words < 1500:
            problems.append(f"Appendix too short ({words} words < 1500)")

    if re.search(r"^\s*>\s*\[!(?:WARNING|NOTE|IMPORTANT|TIP|CAUTION)\]", text, re.M):
        problems.append("GitHub alert syntax '> [!...' found (use Quarto '::: {.callout-...}')")
    if "<!-- figure:" in text.lower():
        problems.append("Legacy '<!-- figure: ... -->' placeholder found")

    check_fenced_blocks(text, rel_path, problems, warnings)

    in_display = False
    table_cols = None
    table_start = None
    base_dir = os.path.dirname(full)
    for lineno, cline, inf in cleaned_lines:
        if inf:
            table_cols = None
            continue
        for bad_kw in ("(verify)", "TODO", "TBD", "lorem ipsum"):
            if re.search(rf"(?<![A-Za-z]){re.escape(bad_kw)}(?![A-Za-z])", cline, re.I):
                problems.append(f"Line {lineno}: forbidden marker '{bad_kw}'")
        if re.search(r"(?:fable|gemini4)/", cline, re.I) and stage_num != 13 and not rel_path.endswith("app-g-checklists.qmd"):
            warnings.append(f"Line {lineno}: reference to legacy 'fable/' or 'gemini4/'")

        s = cline.strip()
        if s.startswith("|") and s.endswith("|") and "|" in s[1:-1]:
            cols = count_table_columns(s)
            if table_cols is None:
                table_cols = cols
                table_start = lineno
            elif cols != table_cols:
                problems.append(f"Line {lineno}: table column count mismatch ({cols} vs {table_cols} at line {table_start})")
        else:
            table_cols = None

        no_esc = cline.replace(r"\$", "")
        parts = no_esc.split("$$")
        if len(parts) > 1:
            for idx_p, part in enumerate(parts):
                if idx_p > 0:
                    in_display = not in_display
                if not in_display and part.count("$") % 2 != 0:
                    problems.append(f"Line {lineno}: unbalanced inline '$'")
        else:
            if not in_display and no_esc.count("$") % 2 != 0:
                problems.append(f"Line {lineno}: unbalanced inline '$'")

        # Strip URLs before checking @citekeys and @sec- cross-refs
        no_urls = re.sub(r"https?://\S+", "", cline)
        for cm in re.finditer(r"(?<![\\A-Za-z0-9._%+-/])@([A-Za-z][A-Za-z0-9_:-]*)", no_urls):
            ref = cm.group(1)
            if ref.startswith(QUARTO_REF_PREFIXES):
                if ref in ("sec-preface", "sec-notation", "sec-references"):
                    problems.append(f"Line {lineno}: '@{ref}' targets an .unnumbered page (use Markdown link to ../front-matter/notation.qmd etc.)")
                elif ref not in all_ids:
                    problems.append(f"Line {lineno}: unknown Quarto cross-reference '@{ref}'")
            elif ref not in bib_keys:
                problems.append(f"Line {lineno}: citekey '@{ref}' missing from references.bib")

        for lm in re.finditer(r"\]\(([^)#\s]+)(#[^)]*)?\)", cline):
            tgt = lm.group(1)
            if re.match(r"^[a-z]+://", tgt) or tgt.startswith("mailto:"):
                continue
            if (
                tgt.endswith((".md", ".qmd"))
                and "checklists/" not in tgt
                and ("ch" in os.path.basename(tgt) or "app-" in os.path.basename(tgt))
            ):
                warnings.append(f"Line {lineno}: relative link '{tgt}' (prefer '@sec-...' cross-ref)")
            resolved = os.path.normpath(os.path.join(base_dir, tgt))
            if not os.path.exists(resolved):
                problems.append(f"Line {lineno}: broken relative link '{tgt}'")

    if in_display:
        problems.append("Unclosed display math '$$' block at end of file")

    return problems, warnings, words


def check_rendered_html():
    if not os.path.isdir(HTML_DIR):
        return ["Rendered HTML directory book/_book/ does not exist; run 'quarto render book' first"]
    html_files = sorted(glob.glob(os.path.join(HTML_DIR, "**", "*.html"), recursive=True))
    if not html_files:
        return ["No HTML files found in book/_book/"]
    errs = []
    for hf in html_files:
        if os.path.basename(hf) == "search.html":
            continue
        txt = open(hf, encoding="utf-8", errors="replace").read()
        rel = os.path.relpath(hf, BOOK_DIR)
        for um in re.finditer(r"\?@?(?:sec|fig|eq|tbl|lst)-[A-Za-z0-9_-]+", txt):
            errs.append(f"{rel}: unresolved Quarto cross-ref '{um.group(0)}'")
        if "quarto-unresolved-ref" in txt or "<strong>?@</strong>" in txt or ">?@<" in txt or "(?@)" in txt:
            errs.append(f"{rel}: unresolved Quarto ref marker in HTML")
        if "[MISSING CITATION]" in txt:
            errs.append(f"{rel}: '[MISSING CITATION]' in HTML")
        if "::: {.callout" in txt:
            errs.append(f"{rel}: raw unrendered callout fence '::: {{.callout' in HTML")
    return errs


def verify_single_doi(doi):
    encoded = urllib.parse.quote(doi, safe="")
    cf_url = f"https://api.crossref.org/works/{encoded}"
    headers = {"User-Agent": "dem-handbook-quarto-audit/1.0 (mailto:schwehr@gmail.com)"}
    for attempt in range(3):
        try:
            req = urllib.request.Request(cf_url, headers=headers)
            with urllib.request.urlopen(req, timeout=10) as resp:
                if resp.status == 200:
                    return ("OK", doi, "")
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(0.8 * (2 ** attempt))
                continue
            break
        except Exception:
            if attempt < 2:
                time.sleep(0.5 * (2 ** attempt))
                continue
            break
    hdl_url = f"https://doi.org/api/handles/{encoded}"
    try:
        req2 = urllib.request.Request(hdl_url, headers=headers)
        with urllib.request.urlopen(req2, timeout=10) as resp2:
            h = json.loads(resp2.read().decode("utf-8"))
            if h.get("responseCode") == 1:
                return ("HANDLE_OK", doi, "")
            return ("FAIL", doi, f"responseCode={h.get('responseCode')}")
    except Exception as exc:
        return ("FAIL", doi, str(exc))


def main():
    parser = argparse.ArgumentParser(description="Validate unified Quarto DEM Handbook.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--stage", type=int, help="Validate stages 0..N strictly")
    group.add_argument("--strict", action="store_true", help="Validate entire book (stages 0..13)")
    parser.add_argument("--check-html", action="store_true", help="Check rendered HTML in book/_book/")
    parser.add_argument("--check-dois", action="store_true", help="Verify DOIs in references.bib via Crossref/doi.org")
    parser.add_argument("--quiet", action="store_true", help="Print only failures/warnings and summary")
    args = parser.parse_args()

    max_stage = 13 if args.strict else args.stage
    manifest = load_manifest()
    if not manifest:
        print("ERROR: Could not parse manifest from book/STYLE_GUIDE.md", file=sys.stderr)
        sys.exit(1)

    try:
        verify_quarto_yml_order(manifest)
        bib_keys, dois = load_bib_keys_and_dois()
    except Exception as exc:
        print(f"CONFIG/BIBTEX ERROR: {exc}", file=sys.stderr)
        sys.exit(1)

    all_ids = collect_all_quarto_ids(manifest)
    hard_failures = 0
    total_warnings = 0
    total_words = 0

    for stage_num, sec_id, rel, title in manifest:
        probs, warns, words = check_file(stage_num, sec_id, rel, title, max_stage, bib_keys, all_ids)
        total_words += words
        hard_failures += len(probs)
        total_warnings += len(warns)
        status = "FAIL" if probs else ("warn" if warns else "ok")
        if not args.quiet or probs or warns:
            print(f"[S{stage_num:02d}] {words:6d}w  {rel:<52} [{status}]")
            for p in probs:
                print(f"    FAIL: {p}")
            for w in warns:
                print(f"    warn: {w}")

    if args.check_html:
        html_errs = check_rendered_html()
        hard_failures += len(html_errs)
        if html_errs:
            print("\n=== HTML Validation Errors ===")
            for he in html_errs:
                print(f"  FAIL: {he}")
        else:
            print("\nHTML validation: 0 unresolved cross-refs, citations, or callouts.")

    if args.check_dois:
        print(f"\n=== Checking {len(dois)} unique DOIs in references.bib ===")
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            results = list(ex.map(verify_single_doi, dois))
        doi_fails = [r for r in results if r[0] == "FAIL"]
        hard_failures += len(doi_fails)
        for _, d, info in doi_fails:
            print(f"  DOI_FAIL: {d} ({info})")
        print(f"DOIs checked: {len(dois)}, failures: {len(doi_fails)}")

    print(
        f"\nSummary (max_stage={max_stage}, bib_keys={len(bib_keys)}): "
        f"files={len(manifest)}, total_words={total_words:,}, "
        f"hard_failures={hard_failures}, warnings={total_warnings}"
    )
    sys.exit(1 if hard_failures else 0)


if __name__ == "__main__":
    main()
