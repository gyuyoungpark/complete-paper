"""The reading rounds: rounds.py keeps the place, measures the edits and refuses an unfinished round.

python -m unittest tests.test_rounds
"""

import contextlib
import io
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "complete-paper"
sys.path.insert(0, str(SKILL / "scripts"))
import rounds  # noqa: E402

BODY = " ".join("The tilt angle of sample %s was set before the pulse arrived at the film." % c for c in "abcdefghij")
MAIN = r"""\documentclass{article}
\begin{document}
\title{Field-free switching of a tilted film}
\author{A. Author}
\begin{abstract}
We simulate the reversal of a tilted film. The threshold decreases by 40\% at a tilt of $45^\circ$ \cite{a}.
\end{abstract}
\section{Introduction}
Dense memory calls for switching without a bias field \cite{a,b}. We show that a tilt replaces the field.

%s
\section{Results}\label{sec:results}
\subsection{Threshold}
To find the threshold, we apply pulses of 0.3 ns. The threshold $j_c$ decreases by 40\% because the tilt adds a torque.
\begin{figure}\includegraphics{a}\caption{Threshold against tilt.}\label{fig:a}\end{figure}

Figure~\ref{fig:a} shows the trend.
\input{more}
\section*{Acknowledgments}
We thank the operators of the computing centre for their help.
\begin{thebibliography}{9}\bibitem{a} A. \bibitem{b} B.\end{thebibliography}
\end{document}
""".replace("%s", BODY)
MORE = "\nDamping delays the reversal by 0.05 ns. It has no effect on the final state \\cite{c}.\n"


class Rounds(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)
        self.write("main.tex", MAIN)
        self.write("more.tex", MORE)

    def write(self, name, text):
        Path(name).write_text(text, encoding="utf-8")

    def edit(self, name, old, new):
        text = Path(name).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.write(name, text.replace(old, new))

    def run_rounds(self, *args):
        out, argv, code = io.StringIO(), sys.argv, 0
        sys.argv = ["rounds.py", *args]
        try:
            with contextlib.redirect_stdout(out):
                rounds.main()
        except SystemExit as stop:
            code = stop.code
        finally:
            sys.argv = argv
        return code, out.getvalue() + (code if isinstance(code, str) else "")

    def read_all(self, rid, *rows):
        """Mark every reading of the round as read, and enter the rows in the first table."""
        path = rounds.State("paper-state/rounds.md").findings_path(rid)
        text = Path(path).read_text(encoding="utf-8").replace("not read yet", "read")
        self.write(path, text.replace(rounds.TABLE, rounds.TABLE + "".join(r + "\n" for r in rows), 1))

    def go_to(self, rid):
        """Close the rounds before rid without findings, and open rid."""
        while True:
            code, out = self.run_rounds("next")
            self.assertEqual(code, 0, out)
            now = re.search(r"^ROUND (\w+) ", out, re.M)[1]
            if now == rid:
                return out
            self.read_all(now)
            code, out = self.run_rounds("done")
            self.assertEqual(code, 0, out)

    def test_units_follow_the_text(self):
        t = rounds.Text("main.tex")
        self.assertEqual([u[0] for u in t.units()], ["Abstract", "Introduction", "Results"])
        self.assertIn("to more.tex, line 2", t.units()[-1][1])
        self.assertEqual([d[0] for d in t.displays()], ["fig:a"])
        self.assertEqual(t.citations(), ["a", "b", "c"])
        self.assertFalse(any("computing centre" in s for s in t.sentences))
        self.write("long.tex", MAIN.replace("We show that", ("\n\n" + BODY) * 12 + "\n\nWe show that"))
        sizes = [u[0] for u in rounds.Text("long.tex").units() if u[0].startswith("Introduction")]
        self.assertEqual(sizes, ["Introduction, part 1 of 2", "Introduction, part 2 of 2"])

    def test_plain_text_headings(self):
        self.write("paper.md", "# Title\n\n## Results\n\nWe find a lower threshold. It decreases with tilt.\n\n### Damping\n\nDamping delays it a little.\n")
        self.assertEqual([u[0] for u in rounds.Text("paper.md").units()], ["Results"])

    def test_a_round_is_closed_only_when_finished(self):
        self.assertIn("begin with `start", self.run_rounds("next")[1])
        self.assertEqual(self.run_rounds("start", "main.tex")[0], 0)
        self.assertIn("exists", self.run_rounds("start", "main.tex")[1])
        self.assertTrue(Path("paper-state/rounds/start-files/more.tex").is_file())
        out = self.run_rounds("next")[1]
        self.assertIn("ROUND 1 (content)", out)
        self.assertIn("1 not read yet", out)
        code, out = self.run_rounds("done")
        self.assertEqual(code, 1)
        self.assertIn("not read yet: 1.1 the whole paper", out)
        self.assertNotIn("Second reading", out)              # nothing was changed
        row = "| %s | Abstract | \"decreases by 40%%\" \\| one tilt | name the tilt | %s |"
        for level, state, message in (("should fix", "open", "still open"), ("blocking", "kept: taste", "cannot be kept"),
                                      ("severe", "fixed", "cannot be read"), ("should fix", "", "cannot be read")):
            path = rounds.State("paper-state/rounds.md").findings_path("1")
            before = Path(path).read_text(encoding="utf-8")
            self.read_all("1", row % (level, state))
            code, out = self.run_rounds("done")
            self.assertEqual(code, 1, level)
            self.assertIn(message, out)
            self.write(path, before)
        self.read_all("1", row % ("blocking", "author: which tilt"), row % ("should fix", "fixed"), row % ("judgment", "open"))
        code, out = self.run_rounds("done")
        self.assertEqual(code, 0, out)
        self.assertIn("1 blocking, 1 should fix, 1 judgment", out)
        self.assertIn("for the author, round 1", self.run_rounds("status")[1])
        self.assertIn("ROUND 2", self.run_rounds("next")[1])

    def test_rounds_without_material_are_skipped(self):
        self.run_rounds("start", "main.tex")
        out = self.go_to("8")
        self.assertIn("round 7 skipped: no supplement", out)
        out = self.go_to("13")
        self.assertIn("round 12b skipped: no sentence changed", out)

    def test_every_round_to_the_end(self):
        self.write("supp.tex", "\\section{Derivation}\nWe derive the torque from the energy of the film.\n")
        self.run_rounds("start", "main.tex", "--supp", "supp.tex")
        self.assertIn("supp.tex", self.go_to("2"))
        self.assertIn("supp_check.py main.tex --supp supp.tex", self.go_to("7"))
        self.go_to("14")
        self.read_all("14")
        out = self.run_rounds("done")[1]
        self.assertIn('END OF THE GROUP "finish"', out)
        self.assertIn("every round is done", out)
        self.assertIn("every round is done or skipped", self.run_rounds("next")[1])

    def test_changes_are_measured(self):
        self.run_rounds("start", "main.tex")
        self.run_rounds("next")
        self.edit("more.tex", "Damping delays the reversal by 0.05 ns.", "Damping delays the whole reversal by 0.05 ns.")
        code, out = self.run_rounds("check")
        self.assertEqual(code, 0, out)
        self.assertIn("round 1: 1 sentences changed", out)
        self.assertNotIn("CHANGED AGAIN", out)
        self.read_all("1")
        path = rounds.State("paper-state/rounds.md").findings_path("1")
        text = Path(path).read_text(encoding="utf-8")
        self.write(path, text.replace(rounds.SECOND + "\n\nread", rounds.SECOND + "\n\nnot read yet"))
        self.assertIn("not read yet: " + rounds.SECOND, self.run_rounds("done")[1])
        self.write(path, text)
        self.assertEqual(self.run_rounds("done")[0], 0)
        self.run_rounds("next")
        self.edit("more.tex", "the whole reversal", "the complete reversal")
        self.assertIn("CHANGED AGAIN (1)", self.run_rounds("check")[1])
        self.read_all("2")
        self.run_rounds("done")
        out = self.go_to("12b")
        self.assertIn("12b.1 claim", out)
        changed = Path("paper-state/rounds/changed.md").read_text(encoding="utf-8")
        self.assertIn("1. Damping delays the complete reversal by 0.05 ns.", changed)
        self.assertNotIn("2. ", changed)

    def test_a_changed_symbol_is_a_changed_sentence(self):
        old = rounds.Text("main.tex")
        self.edit("main.tex", "$j_c$", "$j_0$")
        new = rounds.Text("main.tex")
        pairs = rounds.pairs_of(old, new)
        self.assertEqual(len(pairs), 1)
        self.assertIn("$j_0$", new.readable(pairs[0][1]))

    def test_moved_text_is_not_new(self):
        old = rounds.Text("main.tex")
        text = Path("main.tex").read_text(encoding="utf-8").replace("\n" + BODY + "\n", "\n", 1)
        self.write("main.tex", text.replace("shows the trend.", "shows the trend.\n\n" + BODY))
        new = rounds.Text("main.tex")
        self.assertEqual(rounds.pairs_of(old, new), [])

    def test_wording_rounds_keep_numbers_and_the_limit_holds(self):
        self.run_rounds("start", "main.tex", "--limit", "12")
        self.go_to("11")
        self.edit("more.tex", "0.05 ns", "0.06 ns")
        code, out = self.run_rounds("check")
        self.assertEqual(code, 1)
        self.assertIn("DIFFERENT numbers", out)
        self.read_all("11")
        code, out = self.run_rounds("done")
        self.assertEqual(code, 1)
        self.assertIn("numbers differ", out)
        code, out = self.run_rounds("done", "--confirmed", "typing error | found by the author")
        self.assertEqual(code, 0, out)
        self.assertIn("confirmed: typing error / found by the author", Path("paper-state/rounds.md").read_text(encoding="utf-8"))
        self.run_rounds("next")
        self.edit("main.tex", "was set before the pulse arrived at the film", "had been chosen by us long before any pulse reached it")
        self.assertIn("OVER THE LIMIT", self.run_rounds("check")[1])
        self.read_all("12")
        code, out = self.run_rounds("done")
        self.assertEqual(code, 1)
        self.assertIn("over the limit of 12", out)
        self.edit("paper-state/rounds.md", "Limit: 12 percent", "Limit: 90 percent")
        self.assertEqual(self.run_rounds("done")[0], 0)

    def test_begin_again_keeps_the_old_rounds(self):
        self.run_rounds("start", "main.tex")
        self.run_rounds("next")
        self.assertEqual(self.run_rounds("start", "main.tex", "--force")[0], 0)
        self.assertTrue(Path("paper-state/rounds-1/01.md").is_file())
        self.assertTrue(Path("paper-state/rounds-1.md").is_file())
        self.assertFalse(Path("paper-state/rounds/01.md").exists())


class Document(unittest.TestCase):
    def test_the_table_of_rounds_matches_the_script(self):
        text = (SKILL / "references" / "rounds.md").read_text(encoding="utf-8")
        table = re.findall(r"(?m)^\| (\d+b?) \| (\w+) \| ([^|]+) \| ", text)
        self.assertEqual(table, [r[:3] for r in rounds.ROUNDS])

    def test_what_a_round_names_exists(self):
        for rid, _, _, unit, rules, scripts in rounds.ROUNDS:
            for name in re.findall(r"(?:parts|references)/[\w-]+\.md", rules):
                self.assertTrue((SKILL / name).is_file(), name)
            for part, step in re.findall(r"(parts/\w+\.md) (?:pass \w and )?Steps? (\d)", rules):
                self.assertIn("### Step %s." % step, (SKILL / part).read_text(encoding="utf-8"), rid)
            for letter in re.findall(r"pass(?:es)? ([A-K])\b", rules):
                self.assertIn("| %s. " % letter, (SKILL / "parts" / "audit.md").read_text(encoding="utf-8"), rid)
            for s in scripts:
                self.assertTrue((SKILL / "scripts" / s.split()[0]).is_file(), s)
                source = (SKILL / "scripts" / s.split()[0]).read_text(encoding="utf-8")
                for check in re.findall(r"--checks ([\w,]+)", s):
                    for c in check.split(","):
                        self.assertIn('"%s"' % c, source, s)
                for c in re.findall(r"--only ([\w -]+)", s):
                    for name in c.split():
                        self.assertIn('"%s":' % name, source, s)


if __name__ == "__main__":
    unittest.main()
