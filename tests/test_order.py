"""The order of work: SKILL.md, the part files and the two ledgers agree.

python -m unittest tests.test_order
"""

import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "complete-paper"
sys.path.insert(0, str(SKILL / "scripts"))
import ref_check  # noqa: E402
import supp_check  # noqa: E402

TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")
PARTS = {p.stem: p.read_text(encoding="utf-8") for p in (SKILL / "parts").glob("*.md")}
# (step, part, what of the file, produces), in the order of the table
STEPS = [(tuple(map(int, m[1].split("."))), m[3], m[4], m[5]) for m in re.finditer(
    r"(?m)^\| (\d\.\d) \| ([^|]+) \| `parts/(\w+)\.md`([^|]*) \| (.*) \|$", TEXT)]
STATE = set(re.findall(r"(?m)^\| `(\w+\.md)` \|", TEXT[TEXT.index("## State files"):]))


def header(part):
    return PARTS[part].split("\n")[2]


class Order(unittest.TestCase):
    def test_every_part_has_a_step(self):
        self.assertEqual({s[1] for s in STEPS}, set(PARTS))
        self.assertEqual(len(PARTS), 20)
        self.assertEqual([s[0] for s in STEPS], sorted(s[0] for s in STEPS))

    def test_header_lines_match_the_table(self):
        for part in PARTS:
            named = re.match(r"Stages? [\d and]+· Steps? (.*?) · Reads:", header(part))
            self.assertIsNotNone(named, part)
            steps = [tuple(map(int, s.split("."))) for s in re.findall(r"\d\.\d", named[1])]
            self.assertEqual(steps, [s[0] for s in STEPS if s[1] == part], part)
            stages = {int(n) for n in re.findall(r"\d", header(part).split("·")[0])}
            self.assertEqual(stages, {s[0] for s in steps}, part)

    def test_steps_named_in_the_table_exist(self):
        for step, part, what, _ in STEPS:
            for first, last in re.findall(r"Steps? (\d+)(?: (?:to|and) (\d+))?", what):
                for n in {int(first), int(last or first)}:
                    self.assertRegex(PARTS[part], rf"(?m)^### Step {n}\.", f"{step} {part}")
            for heading in re.findall(r'"([^"]+)"', what):
                self.assertIn(f"## {heading}", PARTS[part], f"{step} {part}")

    def test_no_step_reads_what_a_later_step_writes(self):
        written = {}
        for step, _, _, produces in STEPS:
            for name in re.findall(r"`(\w+\.md)`", produces):
                written.setdefault(name, step)
        self.assertEqual(STATE - set(written), {"intake.md", "progress.md"})
        for part in PARTS:
            reads = header(part).split("Reads:")[1].split("Writes:")[0]
            reads = re.sub(r"\([^()]*if it exists[^()]*\)", "", reads)
            goes = [s[0] for s in STEPS if s[1] == part]
            # a part done in two goes names after the semicolon what only the second needs
            first = reads.split(";")[0] if len(goes) == 2 else reads
            for text, step in ((first, goes[0]), (reads, goes[-1])):
                for name in re.findall(r"`(\w+\.md)`", text):
                    if name in written:
                        self.assertLessEqual(written[name], step, f"{part} at {step} reads {name}")

    def test_rules_and_files(self):
        rules = TEXT[TEXT.index("## Ground rules"):TEXT.index("## Stages, steps and gates")]
        full = {int(n) for n in re.findall(r"(?m)^- \*\*(\d+)\. ", rules)}
        short = {int(n) for n in re.findall(r"(?m)^\| (\d+) \| ", rules)}
        moved = (SKILL / "references" / "writing-rules.md").read_text(encoding="utf-8")
        self.assertEqual(short, {int(n) for n in re.findall(r"(?m)^## Rule (\d+)\.", moved)})
        self.assertFalse(full & short)
        self.assertEqual(full | short, set(range(1, 18)))
        everything = TEXT + "".join(PARTS.values())
        for name in re.findall(r"`((?:parts|references|scripts|assets)/[\w./-]+\.\w+)`", everything):
            self.assertTrue((SKILL / name).exists(), name)
        for path in (SKILL / "references").glob("*.md"):
            self.assertIn(f"references/{path.name}", everything, path.name)


class Ledgers(unittest.TestCase):
    """What an earlier step wrote by hand stays above the tables of the script."""

    def check(self, head, write):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "ledger.md"
            self.assertFalse(head(path)[1])
            path.write_text("# Map\n\n## By hand\n| a | b |\n", encoding="utf-8")
            self.assertEqual(head(path), ("# Map\n\n## By hand\n| a | b |", False))
            for _ in range(2):  # the second time the tables are written anew, not added again
                write(path)
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith("# Map\n\n## By hand\n| a | b |\n\nWritten by"), text[:80])
                self.assertEqual(text.count("Written by"), 1)
                self.assertTrue(head(path)[1])

    def test_ref_check(self):
        self.check(ref_check.ledger_head, lambda p: ref_check.write_ledger(p, [], [], [], {}, False, []))

    def test_supp_check(self):
        class Doc:
            def files(self):
                return ["main.tex"]
        result = {"size": {"main": {}}, "counted": 0, "main_words": 0, "density": 0.0, "worst": 0,
                  "items": {}, "callouts": [], "findings": []}
        self.check(supp_check.ledger_head, lambda p: supp_check.ledger(result, Doc(), None, p))


if __name__ == "__main__":
    unittest.main()
