"""Comprehensive structural, anchor, image-asset, and content QA audit across all 14 HTML files."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BUILD_DIR))
import algo_verifier as av

EXPECTED_HTMLS = [
    "index.html",
    "Lec01_Introduction.html",
    "Lec02_Regular_Expression.html",
    "Lec03_Finite_Automata.html",
    "Lec04_Context_Free_Grammar.html",
    "Lec05_Top_Down_Parsing.html",
    "Lec06_Nonrecursive_Predictive_Parser.html",
    "Lec07_Bottom_Up_Parsing.html",
    "Lec08_SLR_Parser_Construction.html",
    "Lec09_Other_Bottom_Up_Parsing.html",
    "Lec10_Syntax_Directed_Translation.html",
    "Lec11_Type_System_Part1.html",
    "Lec12_Type_System_Part2.html",
    "Lec13_Intermediate_Code_Generation.html",
]

FORBIDDEN_SUBSTRINGS = [
    "[[M:",
    "[[D:",
    "{tex_inline",
    "{tex_display",
    "{answer_details",
    "{alert_box",
    "{svg_",
    "{ppt_btn",
    "{code_block",
    "{trace_",
]


def main() -> int:
    errors: list[str] = []
    texts: dict[str, str] = {}
    ids_by_file: dict[str, set[str]] = {}

    # 1. File existence, UTF-8 readability, forbidden markers, and id extraction
    for fn in EXPECTED_HTMLS:
        p = ROOT / fn
        if not p.exists():
            errors.append(f"MISSING FILE: {p}")
            continue
        txt = p.read_text(encoding="utf-8")
        if len(txt) < 15000:
            errors.append(f"TOO SMALL ({len(txt)} bytes): {fn}")
        texts[fn] = txt
        ids_by_file[fn] = set(re.findall(r'\bid="([^"]+)"', txt))
        for tok in FORBIDDEN_SUBSTRINGS:
            if tok in txt:
                errors.append(f"FORBIDDEN LEFTOVER '{tok}' in {fn}")
        # Check for TODO / TBD outside words
        for m in re.finditer(r'\b(TODO|TBD)\b', txt):
            errors.append(f"PLACEHOLDER '{m.group(1)}' in {fn}")

    # 2. Link & anchor integrity across all 14 HTMLs
    for fn, txt in texts.items():
        body_no_script = re.sub(r"<script\b.*?</script>", "", txt, flags=re.DOTALL)
        for href in re.findall(r'<a[^>]+href="([^"]+)"', body_no_script):
            if href.startswith(("http://", "https://", "mailto:", "javascript:")):
                continue
            if href.startswith("#"):
                anc = href[1:]
                if anc not in ids_by_file[fn]:
                    errors.append(f"BROKEN IN-PAGE ANCHOR #{anc} in {fn}")
            else:
                if "#" in href:
                    tgt_file, anc = href.split("#", 1)
                else:
                    tgt_file, anc = href, ""
                if tgt_file not in texts:
                    errors.append(f"BROKEN PAGE LINK '{href}' in {fn}")
                elif anc and anc not in ids_by_file[tgt_file]:
                    errors.append(f"BROKEN CROSS-PAGE ANCHOR '{href}' in {fn}")

    # 3. PPT_DECKS verification + exact count of slide assets (435 slides)
    seen_slides: set[str] = set()
    for fn, txt in texts.items():
        m = re.search(r"const\s+PPT_DECKS\s*=\s*(\{.*?\});", txt, re.DOTALL)
        if not m:
            errors.append(f"MISSING PPT_DECKS JS in {fn}")
            continue
        decks = json.loads(m.group(1))
        if fn != "index.html" and not decks:
            errors.append(f"EMPTY PPT_DECKS in lecture file {fn}")
        for tag, info in decks.items():
            for rel_img in info.get("slides", []):
                img_path = ROOT / rel_img
                if not img_path.exists() or img_path.stat().st_size == 0:
                    errors.append(f"MISSING/EMPTY SLIDE IMAGE {rel_img} referenced by {fn}")
                else:
                    seen_slides.add(rel_img)

        # Verify every openPptAt('tag', slideNum) call is within valid range
        for d_tag, s_num_s in re.findall(r"openPptAt\('([^']+)',\s*(\d+)\)", txt):
            s_num = int(s_num_s)
            if d_tag not in decks:
                errors.append(f"openPptAt('{d_tag}', {s_num}) references unmounted deck in {fn}")
            elif not (1 <= s_num <= len(decks[d_tag]["slides"])):
                errors.append(f"openPptAt('{d_tag}', {s_num}) out of bounds in {fn}")

    # 4. 8-Module structure, SVGs, answer boxes on all 13 Lecture files
    for fn in EXPECTED_HTMLS[1:]:
        txt = texts[fn]
        for mod_idx in range(1, 9):
            if f"MODULE {mod_idx}" not in txt:
                errors.append(f"MISSING 'MODULE {mod_idx}' marker in {fn}")
        if '<details class="answer-box"' not in txt:
            errors.append(f"MISSING <details class=\"answer-box\"> in {fn}")
        if "<svg" not in txt:
            errors.append(f"MISSING inline <svg in {fn}")

    # 5. Re-run algo_verifier.py assertions
    av_results = av.run_all_checks()

    print(f"Audited {len(texts)} HTML files, {len(seen_slides)} distinct slide images verified.")
    print(f"algo_verifier checks: {len(av_results)}/8 PASS")
    for line in av_results:
        print(" ", line)
    if len(seen_slides) != 435:
        errors.append(f"Expected 435 distinct slide images mounted across 13 lectures, got {len(seen_slides)}")

    if errors:
        print(f"QA FAILED with {len(errors)} error(s):")
        for e in errors:
            print("  ERROR:", e)
        return 1
    print("ALL QA CHECKS PASSED (0 errors)!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
