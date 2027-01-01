#!/usr/bin/env python3
"""rounds.py: keeps the place while a draft is read and corrected in rounds, one question at a time.

The procedure is in references/rounds.md. Each round asks one question, reads the
text in units that suit it (the whole paper, a section, a figure, ten references),
records the findings, corrects them and checks the correction. This script chooses
the round and its units, and it measures what the corrections changed. It reads the
manuscript and never edits it.

  start main.tex [--supp supplement.tex] [--limit 30]
            writes paper-state/rounds.md (one row per round) and keeps a copy of the
            files as they were
  next      opens the next round: its question, its rules, the scripts to run first,
            and its readings. Writes the findings file of the round with one table
            per reading. An open round is shown again, so work can be resumed.
  check     after the corrections: every sentence that changed in this round, numbers,
            citations and formulas that differ, sentences changed for a second time,
            and the share of the words that is new since the start
  done      closes the round and records it. Refused while a reading is "not read
            yet", while a blocking or should-fix finding is open, while the share of
            new words is over the limit, and, in rounds 10 to 12, while a number,
            citation or formula differs (--confirmed "why" when the author agreed)
  status    the table, and the findings that wait for the author

The levels of a finding are those of parts/audit.md: blocking, should fix, judgment.
Its status is open, fixed, author (waits for the author) or kept (with the reason).
Blocking findings end as fixed or author. Judgment findings are recorded only.

Standard library only. LaTeX sources (\\input is followed), plain text and Markdown.
For a Word manuscript, give the reading copy of docx_to_tex.py and write the copy
anew after each correction of the Word file.
"""

import argparse
import bisect
import datetime
import difflib
import os
import re
import shutil
import sys
import zlib
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prose_lint import SECTION_SKIP, SOFT, claims_lost, compare, detex, read_tex, sentences, words  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
UNIT_WORDS = 1200          # a section longer than this is read in parts
CITES_PER_READING = 10
NOT_READ = re.compile(r"declaration|^supplement(?:ary|al) (?:material|information)$", re.I)   # read in round 13

# id, group, question, unit, what to read for it, scripts to run first ({main} and {supp} are filled in)
ROUNDS = [
    ("1", "content", "Do all parts state the same claim?", "whole",
     "parts/audit.md pass A; paper-state/brief.md (RESULT, NOT SHOWN)", []),
    ("2", "content", "Does every paragraph have its claim, its evidence and its meaning?", "section",
     "parts/audit.md pass B; references/writing-rules.md rules 6 and 17; paper-state/outline.md",
     ["audit_tex.py {main} --checks claims"]),
    ("3", "content", "Does every number match its source?", "whole",
     "parts/audit.md pass C; ground rule 16 in SKILL.md; the data files", ["audit_tex.py {main} --checks numbers"]),
    ("4", "content", "Does each figure and table support the statement it is cited for?", "display",
     "parts/audit.md pass D; paper-state/figstyle.md; the figure itself",
     ["cite_order.py {main}", "caption_check.py {main}", "table_check.py {main}"]),
    ("5", "content", "Does each symbol, term and abbreviation have one meaning?", "whole",
     "parts/audit.md pass E; references/writing-rules.md rule 5; paper-state/notation.md",
     ["audit_tex.py {main} --checks abbrev"]),
    ("6", "content", "Does each citation support its sentence?", "citations",
     "parts/audit.md pass F; paper-state/refcheck.md; the cited works", ["ref_check.py {main} (with --bib and --online)"]),
    ("7", "content", "Do the main text and the supplement agree, and does the main text stand alone?", "supplement",
     "parts/audit.md pass G; paper-state/suppmap.md", ["supp_check.py {main} --supp {supp}"]),
    ("8", "content", "Does each limitation stand once, and are the gap and earlier work written by the rules?", "whole",
     "references/writing-rules.md rule 10", ["audit_tex.py {main} --checks limits,gap,prior"]),
    ("9", "flow", "Do the paragraphs follow the argument?", "whole",
     "references/writing-rules.md rules 12, 13 and 15; paper-state/outline.md",
     ["reverse_outline.py {main}", "audit_tex.py {main} --checks xrefs"]),
    ("10", "flow", "Does each sentence follow from the one before?", "section",
     "references/writing-rules.md rule 15; parts/prose.md Step 2", ["reverse_outline.py {main} --links"]),
    ("11", "wording", "Is each sentence easy to read, with its actor, its verb and plain punctuation?", "section",
     "parts/prose.md Steps 3 and 6; references/writing-rules.md rules 7, 11 and 14",
     ["audit_tex.py {main} --checks voice,punct,questions", "prose_lint.py {main} --only long stacked hidden-verb opener usage form"]),
    ("12", "wording", "Are the words plain and usual, without machine tone?", "section",
     "parts/prose.md Steps 4 and 5; references/vocabulary.md",
     ["audit_tex.py {main} --checks tone",
      "prose_lint.py {main} --only hype inflated filler intensifier tail signpost closer vague uncommon verbs"]),
    ("12b", "wording", "Do the changed sentences still agree on claim, numbers and terms?", "changed",
     "parts/audit.md passes A, C and E, for the changed sentences only",
     ["audit_tex.py {main} --checks numbers,abbrev"]),
    ("13", "finish", "Are the names, the statements and the form what the venue asks for?", "whole",
     "parts/audit.md passes H and I; paper-state/venue.md",
     ["audit.py {main} (with the options of parts/audit.md, Step 1)"]),
    ("14", "finish", "Can a reader who is new to the paper follow it in one reading?", "whole",
     "parts/audit.md pass J and Step 3; the PDF alone, without the state files", []),
]
ORDER = [r[0] for r in ROUNDS]
BY_ID = {r[0]: r for r in ROUNDS}
WORDING = ("10", "11", "12")          # rounds whose corrections change no number, citation or formula
COLUMNS = ["Round", "Group", "Question", "Status", "Readings", "Blocking", "Should fix", "Judgment", "Fixed",
           "Author", "Sentences changed", "New words", "Date", "Notes"]
TABLE = "| Level | Where | Problem | Smallest fix | Status |\n|---|---|---|---|---|\n"
LEVELS = {"blocking": "Blocking", "should fix": "Should fix", "should": "Should fix", "judgment": "Judgment", "judgement": "Judgment"}
STATUSES = ("open", "fixed", "author", "kept")
SECOND = "Second reading, of the changed sentences"


def read(path):
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


# ------------------------------------------------------------------ the text
class Text:
    """A manuscript with its \\input files, as paragraphs and sentences with their place in the source."""

    def __init__(self, path=None, merged=None, name="main.tex"):
        if path is not None:
            self.lines = read_tex(path)
            merged = "\n".join(t for _, _, t in self.lines)
            name = path
        else:
            self.lines = [(name, n, t) for n, t in enumerate(merged.split("\n"), 1)]
        self.raw, self.is_tex = merged, name.lower().endswith((".tex", ".ltx"))
        self.math = {}
        self.paragraphs = self._paragraphs()     # (section, subsection, first line, last line, [sentence])
        self.sentences = [s for p in self.paragraphs for s in p[4]]

    def _token(self, m):
        source = " ".join(m.group(0).split())
        token = "MATH%08x" % zlib.crc32(source.replace(" ", "").encode("utf-8"))
        self.math[token] = source
        return token + "\n" * m.group(0).count("\n")

    def _paragraphs(self):
        if self.is_tex:
            t = re.sub(r"(?<![\\$])\$(?!\$)[^$]+\$", self._token, self.raw)
            t = re.sub(r"\\((?:sub)*)(section|paragraph)(\*?\s*(?:\[[^\]]*\])?\s*\{)",
                       lambda m: "\\%s%s%s%d:" % (m[1], m[2], m[3], 1 if not m[1] and m[2] == "section" else 2), t)
            t = detex(t)
        else:
            t = re.sub(r"```.*?```", lambda m: "\n" * m.group(0).count("\n"), self.raw.replace(SOFT, " "), flags=re.S)
            top = min((len(h) for h in re.findall(r"^(#+)[ \t]", t, re.M)), default=1)
            t = re.sub(r"^(#+)[ \t]*(\S.*)$", lambda m: "@@HEAD %d:%s@@" % (1 if len(m[1]) <= top + 1 else 2, m[2]), t, flags=re.M)
        offsets, pos = [], 0
        for line in re.split("[\n%s]" % SOFT, t):
            offsets.append(pos)
            pos += len(line) + 1
        line_of = lambda p: min(max(bisect.bisect_right(offsets, p) - 1, 0), len(self.lines) - 1)
        out, section, sub = [], "(opening)", ""
        for m in re.finditer(r"@@HEAD (.*?)@@|(?:(?!@@HEAD )[^\n]|\n(?![ \t]*(?:\n|\Z)))+", t):
            if m[1] is not None:
                level, _, title = m[1].partition(":") if re.match(r"[12]:", m[1]) else ("1", "", m[1])
                title = self.readable(title).strip()
                section, sub = (title, "") if level == "1" else (section, title)
                continue
            chunk = m.group(0)
            if SECTION_SKIP.search(section) or len(re.findall(r"[A-Za-z]{2,}", chunk)) < 3:
                continue
            a, b = m.start() + len(chunk) - len(chunk.lstrip()), m.start() + len(chunk.rstrip()) - 1
            found = [" ".join(chunk[x:y].split()) for x, y in sentences(chunk)]
            out.append((section, sub, line_of(a), line_of(b), [s for s in found if len(words(s)) > 1]))
        return out

    def readable(self, s):
        return re.sub(r"MATH[0-9a-f]{8}", lambda m: self.math.get(m.group(0), "MATH"), s)

    def place(self, first, last):
        (f, a, _), (g, b, _) = self.lines[first], self.lines[last]
        return "%s, lines %d to %d" % (f, a, b) if f == g else "%s, line %d, to %s, line %d" % (f, a, g, b)

    def units(self):
        """(name, place) of each section, a long one cut between paragraphs into parts of about equal length."""
        out, groups = [], []
        titled = self.is_tex and any(p[0] == "Abstract" for p in self.paragraphs)
        for p in self.paragraphs:
            if (titled and p[0] == "(opening)") or NOT_READ.search(p[0]):
                continue                          # title and authors before the abstract; fixed statements
            if not groups or groups[-1][0][0] != p[0]:
                groups.append([])
            groups[-1].append(p)
        size = lambda ps: sum(len(words(s)) for p in ps for s in p[4])
        for group in groups:
            n = -(-size(group) // UNIT_WORDS) or 1
            target, parts = size(group) / n, [[]]
            for p in group:
                if parts[-1] and len(parts) < n and size(parts[-1]) + size([p]) / 2 > target:
                    parts.append([])
                parts[-1].append(p)
            for k, part in enumerate(parts, 1):
                name = group[0][0] + (", part %d of %d" % (k, len(parts)) if len(parts) > 1 else "")
                out.append((name, self.place(part[0][2], part[-1][3])))
        return out

    def displays(self):
        """(label, place) of each figure and table."""
        out = []
        for m in re.finditer(r"\\begin\{(figure|table|longtable|sidewaystable)(\*?)\}.*?\\end\{\1\2\}", self.raw, re.S):
            label = re.search(r"\\label\{([^}]*)\}", m.group(0))
            first, last = self.raw.count("\n", 0, m.start()), self.raw.count("\n", 0, m.end())
            out.append((label[1] if label else m[1] + " without a label", self.place(first, last)))
        return out

    def citations(self):
        keys = [k.strip() for m in re.finditer(r"\\[A-Za-z]*cite[a-zA-Z]*\*?\s*(?:\[[^\]]*\]\s*)*\{([^{}]*)\}", self.raw) for k in m[1].split(",")]
        return list(dict.fromkeys(k for k in keys if k))


def pairs_of(old, new):
    """Sentences that changed: (before, after), with None for one that was removed or added."""
    gone, came = Counter(old.sentences) - Counter(new.sentences), Counter(new.sentences) - Counter(old.sentences)

    def take(text, left):
        left, out = Counter(left), []
        for s in text.sentences:
            if left[s] > 0:
                left[s] -= 1
                out.append(s)
        return out

    before, after = take(old, gone), take(new, came)
    bags = [set(w.lower() for w in words(s)) for s in before]
    free, out = set(range(len(before))), []
    for s in after:
        bag = set(w.lower() for w in words(s))
        score = lambda i: len(bag & bags[i]) / max(1, min(len(bag), len(bags[i])))
        best = max(free, key=lambda i: (score(i), -i), default=None)
        if best is not None and score(best) >= 0.5:
            free.discard(best)
            out.append((before[best], s))
        else:
            out.append((None, s))
    return out + [(before[i], None) for i in sorted(free)]


def share(old, new, pairs):
    """Share of the words that is new or gone, whichever is larger, in percent."""
    came = gone = 0
    for a, b in pairs:
        x, y = (a or "").split(), (b or "").split()
        same = sum(m.size for m in difflib.SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks()) if a and b else 0
        came, gone = came + len(y) - same, gone + len(x) - same
    total = lambda t: max(1, sum(len(s.split()) for s in t.sentences))
    return 100 * max(came / total(new), gone / total(old))


# ------------------------------------------------------------------ the state
class State:
    def __init__(self, path):
        self.path, self.folder = path, os.path.splitext(path)[0]
        self.rows, self.files, self.limit, self.tail = [], [], 30.0, ""
        if os.path.isfile(path):
            text = read(path)
            field = lambda n: (re.search(r"(?m)^%s: *(.*)$" % n, text) or [None, ""])[1].strip()
            self.files = [f for f in (field("Manuscript"), field("Supplement")) if f and f != "none"]
            limit = re.search(r"\d+(?:\.\d+)?", field("Limit"))
            if not self.files or not limit:
                sys.exit("rounds: %s has no Manuscript or Limit line" % path)
            self.limit = float(limit[0])
            lines = text.split("\n")
            table = [i for i, line in enumerate(lines) if line.startswith("|")]
            for i in table[2:]:
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                self.rows.append(dict(zip(COLUMNS, cells + [""] * (len(COLUMNS) - len(cells)))))
            self.tail = "\n".join(lines[table[-1] + 1:]).strip() if table else ""
            if [r["Round"] for r in self.rows] != ORDER:
                sys.exit("rounds: the table in %s does not hold the rounds %s" % (path, ", ".join(ORDER)))

    def save(self):
        supp = self.files[1] if len(self.files) > 1 else "none"
        out = ["# Reading rounds", "", "Kept by rounds.py. The procedure is in references/rounds.md of the complete-paper skill.",
               "Change the limit only when the author agrees.", "",
               "Manuscript: %s" % self.files[0], "", "Supplement: %s" % supp, "",
               "Limit: %g percent of the words may be new since the start" % self.limit, "",
               "| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
        out += ["| " + " | ".join(str(r.get(c, "")) for c in COLUMNS) + " |" for r in self.rows]
        os.makedirs(os.path.dirname(os.path.abspath(self.path)), exist_ok=True)
        with open(self.path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out) + "\n" + ("\n" + self.tail + "\n" if self.tail else ""))

    def findings_path(self, rid):
        return os.path.join(self.folder, (rid if len(rid) > 1 and rid[1].isdigit() else "0" + rid) + ".md")

    def snapshot(self, kind):
        os.makedirs(self.folder, exist_ok=True)
        for n, f in enumerate(self.files):
            with open(self._snap(kind, n), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(Text(f).raw)

    def _snap(self, kind, n):
        return os.path.join(self.folder, "%s-%s%s" % (kind, ("main", "supplement")[n], os.path.splitext(self.files[n])[1]))

    def old(self, kind):
        return [Text(merged=read(self._snap(kind, n)), name=self._snap(kind, n)) for n in range(len(self.files))]

    def now(self):
        return [Text(f) for f in self.files]


def read_findings(path):
    """([(level, status, line)], readings not read yet, rows that cannot be read)."""
    rows, unread, bad, heading = [], [], [], ""
    for line in read(path).split("\n"):
        if line.startswith("## "):
            heading = line[3:].strip()
        elif line.strip().lower().startswith("not read yet"):
            unread.append(heading)
        elif line.startswith("|") and not re.match(r"\|\s*(?:Level\s*\||:?-)", line):
            cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            level = LEVELS.get(cells[0].strip("* ").lower())
            status = re.match(r"\W*(%s)\b" % "|".join(STATUSES), cells[-1].lower()) if len(cells) >= 5 else None
            if not level or not status:
                bad.append(line)
            else:
                rows.append((level, status[1], line))
    return rows, unread, bad


def sources(path, depth=0):
    """The file and every file it takes in with \\input or \\include."""
    out = [path]
    if path.lower().endswith((".tex", ".ltx")) and depth < 5:
        text = re.sub(r"(?<!\\)%.*", "", read(path))
        for m in re.finditer(r"\\(?:input|include|subfile)\s*\{([^}]+)\}", text):
            for name in (m[1].strip(), m[1].strip() + ".tex"):
                hit = os.path.join(os.path.dirname(path), name)
                if os.path.isfile(hit):
                    out += sources(hit, depth + 1)
                    break
    return out


# ------------------------------------------------------------------ the commands
def start(args):
    if os.path.isfile(args.state) and not args.force:
        sys.exit("rounds: %s exists. Go on with `next`, or begin again with --force (the old rounds are kept beside it)" % args.state)
    files = [args.main] + ([args.supp] if args.supp else [])
    for f in files:
        if not os.path.isfile(f):
            sys.exit("rounds: file not found: %s" % f)
    if os.path.isfile(args.state):
        k = 1
        while os.path.exists("%s-%d" % (os.path.splitext(args.state)[0], k)) or os.path.exists("%s-%d.md" % (os.path.splitext(args.state)[0], k)):
            k += 1
        os.replace(args.state, "%s-%d.md" % (os.path.splitext(args.state)[0], k))
        if os.path.isdir(os.path.splitext(args.state)[0]):
            os.replace(os.path.splitext(args.state)[0], "%s-%d" % (os.path.splitext(args.state)[0], k))
    state = State(args.state)
    state.files, state.limit = [f.replace("\\", "/") for f in files], args.limit
    state.rows = [dict(zip(COLUMNS, [r[0], r[1], r[2], "todo"])) for r in ROUNDS]
    state.snapshot("start")
    base = os.path.join(state.folder, "start-files")
    for n, f in enumerate(f for main in files for f in sources(main)):
        rel = os.path.relpath(f, os.path.dirname(os.path.abspath(files[0])))
        rel = rel if not rel.startswith("..") and not os.path.isabs(rel) else os.path.join("outside", "%d-%s" % (n, os.path.basename(f)))
        os.makedirs(os.path.dirname(os.path.join(base, rel)), exist_ok=True)
        shutil.copyfile(f, os.path.join(base, rel))
    state.save()
    texts = state.now()
    print("rounds: %d rounds planned for %s" % (len(ROUNDS), ", ".join(state.files)))
    print("%d sentences; limit: %g percent of the words may be new since the start" % (sum(len(t.sentences) for t in texts), state.limit))
    print("the files as they are now are kept in %s" % base.replace("\\", "/"))
    print("next: rounds.py next")


def readings_of(rid, state, texts):
    """[(name, place)] for the round, or the reason why it has nothing to read."""
    main, unit = texts[0], BY_ID[rid][3]
    span = lambda t, f: "%s, %d sentences" % (f, len(t.sentences))
    if unit == "section":
        return [u for t in texts for u in t.units()]
    if unit == "display":
        return [d for t in texts for d in t.displays()] or "no figure or table in the sources"
    if unit == "citations":
        keys = list(dict.fromkeys(k for t in texts for k in t.citations()))
        cut = [keys[i:i + CITES_PER_READING] for i in range(0, len(keys), CITES_PER_READING)]
        return [("references %d to %d by first citation" % (i * CITES_PER_READING + 1, i * CITES_PER_READING + len(c)), ", ".join(c))
                for i, c in enumerate(cut)] or "no citation in the sources"
    if unit == "supplement" and len(texts) < 2:
        return "no supplement"
    if unit == "changed":
        pairs = [(t, b) for t, s in zip(texts, state.old("start")) for a, b in pairs_of(s, t) if b]
        if not pairs:
            return "no sentence changed since the start"
        path = os.path.join(state.folder, "changed.md")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Sentences changed since the start\n\n" + "\n".join("%d. %s" % (n, t.readable(b)) for n, (t, b) in enumerate(pairs, 1)) + "\n")
        place = "%s, %d sentences" % (path.replace("\\", "/"), len(pairs))
        return [("claim", place), ("numbers", place), ("symbols, terms and abbreviations", place)]
    return [("the whole paper", "; ".join(span(t, f) for t, f in zip(texts, state.files)))]


def following(args):
    state = planned(args)
    for row in state.rows:
        rid = row["Round"]
        if row["Status"] in ("done", "skipped"):
            continue
        path = state.findings_path(rid)
        if row["Status"] == "todo":
            found = readings_of(rid, state, state.now())
            if isinstance(found, str):
                row.update({"Status": "skipped", "Notes": found, "Date": str(datetime.date.today())})
                state.save()
                print("round %s skipped: %s\n" % (rid, found))
                continue
            state.snapshot("before")
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("# Round %s. %s\n\n" % (rid, row["Question"]))
                for n, (name, place) in enumerate(found, 1):
                    fh.write("## %s.%d %s\n\nRead: %s\n\nnot read yet\n\n%s\n" % (rid, n, name, place, TABLE))
                fh.write("## %s\n\nnot read yet\n\n%s" % (SECOND, TABLE))
            row.update({"Status": "open", "Readings": len(found)})
            state.save()
        unread = [u for u in read_findings(path)[1] if u != SECOND]
        _, group, question, _, rules, scripts = BY_ID[rid]
        print("ROUND %s (%s): %s" % (rid, group, question))
        print("rules:    %s" % rules)
        for s in scripts:
            s = s.format(main=state.files[0], supp=state.files[1] if len(state.files) > 1 else "")
            print("first:    python %s/%s" % (HERE.replace("\\", "/"), s))
        print("findings: %s" % path.replace("\\", "/"))
        print("readings: %s, %d not read yet" % (row["Readings"], len(unread)))
        for line in read(path).split("\n"):
            if line.startswith("## ") and line[3:].strip() != SECOND:
                print("  %s%s" % (line[3:], "" if line[3:].strip() in unread else "   (read)"))
            elif line.startswith("Read: "):
                print("      " + line[6:])
        print("then:     correct the findings, rounds.py check, a second reading of what changed, rounds.py done")
        return
    print("every round is done or skipped")
    waiting(state)


def measure(state):
    now, before, begun = state.now(), state.old("before"), state.old("start")
    result = {"round": [], "again": [], "protected": [], "hedges": [0, 0], "lost": []}
    words_all = new_all = 0
    for t, b, s in zip(now, before, begun):
        pairs = pairs_of(b, t)
        result["round"] += [(b.readable(x) if x else None, t.readable(y) if y else None) for x, y in pairs]
        known = set(s.sentences)
        result["again"] += [b.readable(x) for x, _ in pairs if x and x not in known]
        changes, h_old, h_new = compare(b.raw, t.raw)
        result["protected"] += changes
        result["hedges"][0] += h_old
        result["hedges"][1] += h_new
        result["lost"] += claims_lost(b.raw, t.raw)[2]
        size = sum(len(x.split()) for x in t.sentences)
        words_all += size
        new_all += size * share(s, t, pairs_of(s, t)) / 100
    result["share"] = 100 * new_all / max(1, words_all)
    return result


def planned(args):
    state = State(args.state)
    if not state.rows:
        sys.exit("rounds: %s not found; begin with `start main.tex`" % args.state)
    return state


def opened(state):
    row = next((r for r in state.rows if r["Status"] == "open"), None)
    if row is None:
        sys.exit("rounds: no round is open; begin one with `next`")
    return row


def check(args):
    state = planned(args)
    row, m = opened(state), measure(state)
    cut = lambda s: "(none)" if s is None else s if len(s) <= args.width else s[:args.width - 3] + "..."
    print("round %s: %d sentences changed" % (row["Round"], len(m["round"])))
    for n, (a, b) in enumerate(m["round"], 1):
        print("\n%3d. before: %s\n     after:  %s" % (n, cut(a), cut(b)))
    for name, gone, came in m["protected"]:
        print("\nDIFFERENT %s" % name)
        if gone:
            print("  only before: " + ", ".join(gone[:20]) + (" ..." if len(gone) > 20 else ""))
        if came:
            print("  only after:  " + ", ".join(came[:20]) + (" ..." if len(came) > 20 else ""))
    print("\nhedges: %d before, %d after" % tuple(m["hedges"]))
    for s in m["lost"]:
        print("claim gone or weakened: " + cut(s))
    if m["again"]:
        print("\nCHANGED AGAIN (%d): an earlier round had already settled these sentences; only a blocking finding reopens one" % len(m["again"]))
        for s in m["again"]:
            print("  " + cut(s))
    print("\nnew words since the start: %.1f percent, limit %g" % (m["share"], state.limit))
    over = m["share"] > state.limit
    if over:
        print("OVER THE LIMIT: restore sentences, or ask the author and change the Limit line in %s" % state.path)
    sys.exit(1 if over or (m["protected"] and row["Round"] in WORDING) else 0)


def done(args):
    state = planned(args)
    row = opened(state)
    rid = row["Round"]
    rows, unread, bad = read_findings(state.findings_path(rid))
    m = measure(state)
    refuse = ["not read yet: " + u for u in unread if u != SECOND or m["round"]]
    refuse += ["a row that cannot be read (level, place, problem, fix, status): " + b for b in bad]
    refuse += ["still open: " + line for level, status, line in rows if status == "open" and level != "Judgment"]
    refuse += ["a blocking finding cannot be kept: " + line for level, status, line in rows if status == "kept" and level == "Blocking"]
    if m["share"] > state.limit:
        refuse.append("%.1f percent of the words are new, over the limit of %g: restore sentences, or ask the author" % (m["share"], state.limit))
    if m["protected"] and rid in WORDING and not args.confirmed:
        refuse.append("%s differ after a round about wording: restore them, or give --confirmed with the author's reason"
                      % ", ".join(name for name, _, _ in m["protected"]))
    if refuse:
        print("round %s is not done:" % rid)
        for r in refuse:
            print("  - " + r)
        sys.exit(1)
    count = lambda level: sum(1 for x in rows if x[0] == level)
    row.update({"Status": "done", "Blocking": count("Blocking"), "Should fix": count("Should fix"), "Judgment": count("Judgment"),
                "Fixed": sum(x[1] == "fixed" for x in rows), "Author": sum(x[1] == "author" for x in rows),
                "Sentences changed": len(m["round"]), "New words": "%.1f%%" % m["share"], "Date": str(datetime.date.today()),
                "Notes": "confirmed: " + args.confirmed.replace("|", "/") if args.confirmed else ""})
    state.save()
    print("round %s done: %d blocking, %d should fix, %d judgment; %d sentences changed; %.1f percent new words since the start"
          % (rid, row["Blocking"], row["Should fix"], row["Judgment"], len(m["round"]), m["share"]))
    left = [r for r in state.rows if r["Status"] not in ("done", "skipped")]
    if not left or left[0]["Group"] != row["Group"]:
        print("\nEND OF THE GROUP \"%s\": show the author what changed, and ask the questions below once." % row["Group"])
        waiting(state, row["Group"])
    if not left:
        print("every round is done")


def waiting(state, group=None):
    shown = 0
    for r in state.rows:
        path = state.findings_path(r["Round"])
        if (group and r["Group"] != group) or not os.path.isfile(path):
            continue
        for level, status, line in read_findings(path)[0]:
            if status == "author":
                print("  for the author, round %s: %s" % (r["Round"], line))
                shown += 1
    if not shown:
        print("  nothing waits for the author")


def status(args):
    state = planned(args)
    for r in state.rows:
        extra = "" if r["Status"] != "done" else "   blocking %s, should fix %s, changed %s, new words %s" % (
            r["Blocking"], r["Should fix"], r["Sentences changed"], r["New words"])
        print("%4s  %-8s %-8s %s%s" % (r["Round"], r["Group"], r["Status"], r["Question"], extra))
    print()
    waiting(state)


def main():
    try:  # print non-ASCII text when output is piped on Windows
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--state", default="paper-state/rounds.md", help="the table of rounds (default paper-state/rounds.md)")
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("start", help="plan the rounds and keep a copy of the files")
    p.add_argument("main", help="main source file")
    p.add_argument("--supp", help="source file of the supplement")
    p.add_argument("--limit", type=float, default=30, help="percent of the words that may be new since the start (default 30)")
    p.add_argument("--force", action="store_true", help="begin again; the earlier rounds are kept under another name")
    p.set_defaults(go=start)
    sub.add_parser("next", help="open or show the next round").set_defaults(go=following)
    p = sub.add_parser("check", help="what the corrections of the open round changed")
    p.add_argument("--width", type=int, default=400, help="cut each sentence to this many characters")
    p.set_defaults(go=check)
    p = sub.add_parser("done", help="close the open round")
    p.add_argument("--confirmed", metavar="WHY", help="the author agreed to a changed number, citation or formula")
    p.set_defaults(go=done)
    sub.add_parser("status", help="the table and what waits for the author").set_defaults(go=status)
    args = ap.parse_args()
    args.go(args)


if __name__ == "__main__":
    main()
