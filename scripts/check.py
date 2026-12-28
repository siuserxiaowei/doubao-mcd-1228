#!/usr/bin/env python3
"""Pre-publish quality, privacy, link hygiene, and syntax gate."""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BANNED_PATTERNS = [
    r"wxid_[a-zA-Z0-9]+",
    r"TATALAB1995",
    r"cangheSB",
    r"shmusk",
    r"FH01xy",
    r"lizi0301",
    r"linq319",
    r"thegoldway",
    r"so_ling0410",
    r"Richy_Jo",
    r"kanehao",
    r"NILIEPC",
    r"ai-kangarooking",
    r"mindszhang",
    r"aibamboo2077",
    r"pppp_9946",
    r"gongkaichun",
    r"Runtosky",
    r"车马费",
    r"13723741730",
    r"浙富西溪堂",
]


def main():
    errors = []

    # 1. JSON validity & counts
    creators_data = json.loads((ROOT / "src/data/creators.json").read_text("utf-8"))
    creators = creators_data["creators"]
    if len(creators) != 33:
        errors.append(f"Expected 33 verified creators, got {len(creators)}")
    rt = [c for c in creators if c.get("is_roundtable")]
    if len(rt) != 5:
        errors.append(f"Expected 5 roundtable guests, got {len(rt)}")
    if len(creators_data["pending_onsite"]) != 11:
        errors.append(f"Expected 11 pending onsite slots, got {len(creators_data['pending_onsite'])}")
    if len(creators_data["organizers"]) != 6:
        errors.append(f"Expected 6 organizer/unconfirmed entries, got {len(creators_data['organizers'])}")

    # 2. Privacy scan across all built & source files
    scan_files = [
        ROOT / "index.html",
        ROOT / "styles.css",
        ROOT / "app.js",
        ROOT / "data.js",
        ROOT / "README.md",
    ] + list((ROOT / "src/data").glob("*.json"))

    for f in scan_files:
        if not f.exists():
            errors.append(f"Missing required file: {f.name}")
            continue
        txt = f.read_text("utf-8")
        for pat in BANNED_PATTERNS:
            if re.search(pat, txt):
                errors.append(f"Privacy violation '{pat}' found in {f.relative_to(ROOT)}")

    # 3. Template markers resolved & external links have rel="noopener noreferrer"
    html_text = (ROOT / "index.html").read_text("utf-8")
    if "<!--BUILD:" in html_text:
        errors.append("Unresolved <!--BUILD:...--> marker in index.html")
    for m in re.finditer(r'<a\s+[^>]*target="_blank"[^>]*>', html_text):
        tag = m.group(0)
        if 'rel="noopener noreferrer"' not in tag:
            errors.append(f"External link missing rel='noopener noreferrer': {tag[:100]}")

    # 4. Inline SVG count & local avatar asset integrity
    svg_count = len(re.findall(r"<svg\b", html_text))
    if svg_count < 2:
        errors.append(f"Expected >= 2 inline SVG charts, found {svg_count}")

    av_refs = sorted(set(re.findall(r'assets/avatars/[A-Za-z0-9_.-]+', html_text)))
    for ref in av_refs:
        fp = ROOT / ref
        if not fp.exists() or fp.stat().st_size < 500:
            errors.append(f"Missing or corrupt avatar asset: {ref}")
    photo_refs = sorted(set(re.findall(r'assets/photos/[A-Za-z0-9_.-]+', html_text)))
    for ref in photo_refs:
        fp = ROOT / ref
        min_bytes = 500 if fp.name.startswith("qr_") else 10000
        if not fp.exists() or fp.stat().st_size < min_bytes:
            errors.append(f"Missing or low-quality photo asset: {ref}")
    if "wx.qlogo.cn" in html_text or "mmhead" in html_text:
        errors.append("Hotlinked WeChat avatar URL found in index.html; must use local assets/avatars/")

    # 5. JS syntax check via node
    for js_file in [ROOT / "app.js", ROOT / "data.js"]:
        p = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True)
        if p.returncode != 0:
            errors.append(f"JS syntax error in {js_file.name}: {p.stderr.strip()}")

    if errors:
        print("CHECK FAILED:")
        for e in errors:
            print(" -", e)
        sys.exit(1)

    print(
        f"ALL CHECKS PASSED: {len(creators)} verified creators (5 roundtable), "
        f"{svg_count} inline SVGs, 0 privacy leaks, JS syntax valid."
    )


if __name__ == "__main__":
    main()
