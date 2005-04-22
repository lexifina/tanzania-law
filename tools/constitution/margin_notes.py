"""Writes constitution/notes.json: the amendment notes printed in the margin of the official Revised version in
English of the Constitution (Cap. 2, 2005 edition, up to the 14th Amendment), e.g. "Act No.15 of 1984 Art.6"
beside Article 1, each recorded against the article (or the Preamble/Chapter One heading) it stands beside.

    pdftotext -layout -enc UTF-8 <edition.pdf> cap2.txt
    python -X utf8 tools/constitution/margin_notes.py --text cap2.txt --repo DIR

The edition's PDF as published by the African Regional Intellectual Property Organization (copy of the Ministry
of Constitutional and Legal Affairs' Revised Edition): https://aripo.org/storage/resources-member-state-laws/1730131416_tz008en.pdf
In the layout text, a margin note is the text at the start of a line before a run of two or more spaces. A note
starts with "Act No" / "Acts No" / "G.N." and continues on the following margin lines that carry its year, article
or number; the article is the last one whose number ("N.-(1)" or "N.") opened a body line. Every note written is
checked to occur in the joined margin text ("N/N match"). Standard library only.
"""
import argparse
import json
import os
import re

SOURCE = "https://aripo.org/storage/resources-member-state-laws/1730131416_tz008en.pdf"
CONT = r"^(\d{4}\b|[Oo]f \d{4}|No\.?\s?\d|Art[si]?\.?\s?\d|\d+\s*(of|and)\b|and \d|s\.\s?\d|section)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--text", required=True)
    ap.add_argument("--repo", default=".")
    a = ap.parse_args()
    lines = open(a.text, encoding="utf-8").read().replace("\f", "\n").split("\n")
    start = next(i for i, l in enumerate(lines) if "PREAMBLE" in l and l.startswith("Act No"))
    cur, items, buf, at, margins = "Preamble; Chapter One (heading)", [], "", None, []
    for l in lines[start:]:
        m = re.match(r"^(\S(?:.*?\S)?)(?:\s{2,}(.*))?$", l)
        margin, body = (m.group(1), (m.group(2) or "").strip()) if m else ("", l.strip())
        art = re.match(r"^(\d+[A-Z]?)\.\s*[-–(]?", body)
        if art and not re.match(r"^\d+\.\d", body):
            cur = "Article " + art.group(1)
        if not margin:
            continue
        margins.append(margin)
        if re.match(r"^(Acts?\.? ?No|G\.\s?N)", margin):
            if buf:
                items.append((at, buf))
            buf, at = margin, cur
        elif buf and re.match(CONT, margin, re.I):
            buf += " " + margin
        elif buf:
            items.append((at, buf))
            buf = ""
    if buf:
        items.append((at, buf))
    joined = " ".join(margins)
    ok = sum(1 for _, n in items if n in joined)
    print("%d notes; %d/%d match" % (len(items), ok, len(items)))
    if ok != len(items):
        raise SystemExit("mismatch")
    data = {"status": [], "notes": [{"provision": p, "note": n, "kind": "margin note (amending Act)",
                                      "source": SOURCE} for p, n in items]}
    out = os.path.join(a.repo, "constitution", "notes.json")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
