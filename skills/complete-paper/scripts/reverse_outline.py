#!/usr/bin/env python3
"""reverse_outline.py: the first sentence of every paragraph, section by section.

Read the list in order. It should tell the paper's argument, and each first
sentence should follow from the one before. This is how ground rule 15 of the
complete-paper skill is evaluated: a paragraph whose first sentence serves no
statement of the outline, or does not follow from its neighbour, is cut, moved
or given a bridging sentence.

With --links, every sentence is listed and "??" marks one that shows no link to
the sentence before it. Name the relation of each pair (cause, consequence,
contrast, detail, next step), whether it is marked or not. Where none can be
named, join, reorder or cut.

Marked for review (heuristics, not verdicts):
  ONE SENTENCE   a paragraph of one sentence, often dropped in without context
  POINTS BACK    a section opens with "This", "These", "It", "Such" ...: there
                 is nothing before it in the section to point to
  ADDITIVE       opens with "Furthermore", "Moreover", "Additionally", "In
                 addition": the link to the previous paragraph is not said

Standard library only. LaTeX sources; \\input and \\include are followed.
Floats, displayed equations and the bibliography are skipped, and so is the
abstract unless --links is given.

Usage:
  python reverse_outline.py main.tex
  python reverse_outline.py main.tex --width 140
  python reverse_outline.py main.tex --links
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit_tex import (Doc, Regions, SENT_END_RE, blank_spans, command_arg_spans,  # noqa: E402
                       env_spans, math_spans, prose, prose_with_stops, sections, sentence_pairs, subtract)

HEADINGS = ["part", "chapter", "section", "subsection", "subsubsection", "paragraph"]
POINTS_BACK = re.compile(r"^(?:This|These|That|Those|It|They|Such|Their|Its|Here,? this)\b")
ADDITIVE = re.compile(r"^(?:Furthermore|Moreover|Additionally|In addition|Also)\b")


def readable(s):
    """A sentence of LaTeX source made readable: citations dropped, references and math shortened."""
    s = re.sub(r"~?\\[a-zA-Z]*cite[a-zA-Z]*\*?\s*(?:\[[^\]]*\]\s*){0,2}\{[^}]*\}", "", s)
    s = re.sub(r"\\(?:eq)?ref\*?\s*\{[^}]*\}|\\(?:autoref|cref|Cref)\s*\{[^}]*\}", "#", s)
    s = re.sub(r"\$([^$]*)\$", lambda m: re.sub(r"\\([A-Za-z]+)", r"\1", m.group(1)).replace("{", "").replace("}", ""), s)
    s = re.sub(r"\\[A-Za-z@]+\*?", "", s).replace("{", "").replace("}", "").replace("~", " ")
    return " ".join(s.split())


def paragraphs(doc):
    text = doc.text
    R = Regions(text)
    keep = subtract(R.body(), R.floats + env_spans(text, ["thebibliography", "abstract"]))
    display, _ = math_spans(text)
    p = prose(text)
    chars = list(p)
    for a, b in display:                                 # a displayed equation stays inside its paragraph
        for i in range(a, b):
            if chars[i] != "\n":
                chars[i] = "M"
    p = "".join(chars)
    p = blank_spans(p, command_arg_spans(text, HEADINGS, inner=False))
    p = blank_spans(p, subtract([(0, len(p))], keep))
    out = []
    for m in re.finditer(r"\S(?:.*?)(?=\n[ \t]*\n|\Z)", p, re.S):
        if len(re.findall(r"[A-Za-z]{2,}", m.group())) < 3:
            continue                                     # leftovers of commands, not a paragraph
        a, b = m.start(), m.end()
        ends = [e for e in SENT_END_RE.finditer(p, a, b)]
        first_end = ends[0].end() if ends else b
        n = max(1, len(ends) + (1 if not ends or p[ends[-1].end():b].strip() else 0))
        out.append((a, b, readable(text[a:first_end]), n))
    return out


def main():
    try:  # print non-ASCII text when output is piped on Windows
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("main", help="main .tex file")
    ap.add_argument("--width", type=int, default=160, help="cut each sentence to this many characters")
    ap.add_argument("--links", action="store_true", help="list every sentence and mark those that show no link to the one before")
    args = ap.parse_args()
    if not os.path.isfile(args.main):
        sys.exit("file not found: %s" % args.main)

    doc = Doc(args.main)
    secs = sections(doc.text)
    current, k, marked, total = None, 0, 0, 0
    stops = prose_with_stops(doc.text)
    pairs = loose = 0
    cut = lambda s: s if len(s) <= args.width else s[:args.width - 3] + "..."

    def sentence_list(a, b):
        found = sentence_pairs(doc.text, stops, a, b)
        for _, s, e, linked in found:
            print("       %s %s" % ("  " if linked else "??", cut(readable(doc.text[s:e]))))
        return len(found), sum(not x[3] for x in found)

    if args.links:
        for a, b in Regions(doc.text).abstract:
            found = sentence_pairs(doc.text, stops, a, b)
            print("\n== (abstract) ==\n       " + "   " + cut(readable(doc.text[a:found[0][1] if found else b])))
            x, y = sentence_list(a, b)
            pairs, loose = pairs + x, loose + y
    for off, end, first, n in paragraphs(doc):
        heading = ([h for s, h in secs if s <= off] or ["(before the first section)"])[-1]
        opens_section = heading != current
        if opens_section:
            print("\n== %s ==" % heading)
            current = heading
        k += 1
        total += 1
        marks = []
        if n == 1:
            marks.append("ONE SENTENCE")
        if opens_section and POINTS_BACK.match(first):
            marks.append("POINTS BACK")
        if ADDITIVE.match(first):
            marks.append("ADDITIVE")
        marked += bool(marks)
        print("%3d. (%d) %s%s" % (k, n, cut(first), "   <- " + ", ".join(marks) if marks else ""))
        if args.links:
            x, y = sentence_list(off, end)
            pairs, loose = pairs + x, loose + y
    print("\nparagraphs: %d   marked for review: %d   (n) = sentences in the paragraph" % (total, marked))
    if args.links:
        print("neighbouring sentences: %d pairs   ?? without a visible link: %d" % (pairs, loose))


if __name__ == "__main__":
    main()
