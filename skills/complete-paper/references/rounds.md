# Reading in rounds

How a complete draft is checked and corrected: one question at a time, the whole text for each question. It carries steps 5.1 to 5.3 and the improvement of a draft that exists. The parts hold more than two hundred checks. A reading that has them all in mind applies the first few with care and passes over the rest, so each reading here gets one question and a piece of text that suits it.

Three choices shape the order.

- **From large to small.** Claims, numbers and citations first, then the order of paragraphs, then sentences, then words. A polished sentence is wasted when its paragraph is cut later.
- **The unit follows the question.** Whether two places agree is seen only in the whole paper. Whether a paragraph has its evidence, or a sentence its link, is seen only close up, section by section.
- **Finding and correcting are separate.** A reader who may also correct stops reading at the first fault. The finder changes nothing, and the corrections wait until every reading of the round is in.

## The rounds

| Round | Group | Question | Unit of one reading | What to read for it |
|---|---|---|---|---|
| 1 | content | Do all parts state the same claim? | the whole paper | `parts/audit.md` pass A |
| 2 | content | Does every paragraph have its claim, its evidence and its meaning? | a section | pass B, rules 6 and 17 |
| 3 | content | Does every number match its source? | the whole paper | pass C, rule 16 |
| 4 | content | Does each figure and table support the statement it is cited for? | a figure or a table | pass D |
| 5 | content | Does each symbol, term and abbreviation have one meaning? | the whole paper | pass E, rule 5 |
| 6 | content | Does each citation support its sentence? | ten references | pass F |
| 7 | content | Do the main text and the supplement agree, and does the main text stand alone? | the whole paper | pass G |
| 8 | content | Does each limitation stand once, and are the gap and earlier work written by the rules? | the whole paper | rule 10 |
| 9 | flow | Do the paragraphs follow the argument? | the whole paper | rules 12, 13 and 15 |
| 10 | flow | Does each sentence follow from the one before? | a section | rule 15, `parts/prose.md` Step 2 |
| 11 | wording | Is each sentence easy to read, with its actor, its verb and plain punctuation? | a section | `parts/prose.md` Steps 3 and 6, rules 7, 11 and 14 |
| 12 | wording | Are the words plain and usual, without machine tone? | a section | `parts/prose.md` Steps 4 and 5, `references/vocabulary.md` |
| 12b | wording | Do the changed sentences still agree on claim, numbers and terms? | the changed sentences | passes A, C and E |
| 13 | finish | Are the names, the statements and the form what the venue asks for? | the whole paper | passes H and I |
| 14 | finish | Can a reader who is new to the paper follow it in one reading? | the whole paper | pass J and the independent reading of `parts/audit.md`, Step 3 |

Rounds 1 to 8 are the content audit (step 5.1), rounds 9 to 12 the prose pass (step 5.2), rounds 12b to 14 the form audit (step 5.3). The house rules of pass K are divided among rounds 8, 9 and 11. Passes and steps are in the part files, and the rules in `references/writing-rules.md` (rule 16 in `SKILL.md`).

`scripts/rounds.py` keeps the place. It chooses the round, cuts the text into its units, writes the findings file, and refuses to close a round that is not finished. Its table `paper-state/rounds.md` survives a break, so a later session goes on where the last one stopped.

## Before the first round

1. **Gates 1 and 2 have passed.** The rounds cannot settle a claim or an order of statements that the authors have not agreed on. For a draft without state files, make the minimal brief and confirm RESULT and NOT SHOWN with the author.
2. **Agree on the limit.** Ask the author once how much of the text may change. The default is 30 percent new words. A revision under review usually needs a lower limit, because the referees compare it with the version they know.
3. **Plan the rounds.**

   ```
   python scripts/rounds.py start main.tex --supp supplement.tex --limit 30
   ```

   It keeps a copy of every source file in `paper-state/rounds/start-files/`. For a Word manuscript, give it the reading copy of `docx_to_tex.py`, correct the Word file, and make the copy again before `check` and `done`.

## One round

1. **Open it.** `python scripts/rounds.py next` prints the question, the rules, the scripts to run first and the readings, and writes `paper-state/rounds/NN.md` with a table for each reading.
2. **Read.** Give each reading to a fresh agent that has not seen this conversation, at most four at the same time, with the request below. Where no agents can be started, open the rules and the unit from their files again before each reading, and finish one reading before the next. Enter the findings in the table of that reading and replace "not read yet" by "read", also when nothing was found.
3. **Correct**, in the main session, one finding after the other.
   - Blocking and should-fix findings are corrected. Judgment findings are recorded and left.
   - The smallest correction that answers the finding: a word inside the sentence before a new sentence, a sentence before a new paragraph. Nothing else is improved on the way.
   - A sentence that an earlier round changed is settled. Only a blocking finding opens it again.
   - A correction that changes a claim, drops a statement, or moves something to the supplement waits for the author. Its status is `author`, and the round goes on without it.
   - A number that disagrees with its source is corrected in the text, never in the data. A missing one gets a TODO marker.
   - Text that is missing altogether goes back to the part that owns it.
4. **Check.** `python scripts/rounds.py check` lists every sentence that changed, every number, citation and formula that differs, and the share of new words. Restore what should not have changed.
5. **Read the changed sentences once more**, by a fresh agent, with the same question, and with the sentences before and after each. Enter the result under "Second reading". What it finds is corrected once. What is still open after that goes to the author, and there is no third reading.
6. **Close it.** `python scripts/rounds.py done` records the counts. Then the next round.

Status of a finding: `open`, `fixed`, `author`, or `kept` with the reason. A blocking finding cannot be kept.

### The request to a finder

```
You read one piece of a manuscript with one question. You change nothing.
Question: <the question of the round>
Rules: <the files and sections that rounds.py named, with their full paths>
Text: <the file and lines of this reading>
Facts: <paper-state/brief.md, and the state file the round names>
Report one row per finding: | Level | Where | Problem | Smallest fix | open |
Level is blocking (wrong, contradicts another place, or claims more than the evidence), should fix
(a referee or reader would stumble), or judgment (a preference). Quote the words the problem lies in.
Read every sentence of the piece. Leave faults that belong to another question alone, except a
statement that is false. "Nothing found" is a valid answer: do not look for something to report.
```

For round 14, give the PDF alone and the four requests of `parts/audit.md`, Step 3, instead of the rules.

## When to stop and ask

- **At the end of each group** (content, flow, wording, finish). `done` lists what waits for the author. Show what changed, ask these questions together, enter the answers, and go on.
- **At the limit.** `done` refuses a round that takes the share of new words over it. Restore sentences, or ask the author and change the limit in `paper-state/rounds.md`.
- **When the claim itself is in doubt.** A finding in round 1 or 2 that touches RESULT goes to the author at once, because every later round rests on it.

The loop ends after round 14. It is not run again to see whether more can be found: a model asked to find faults finds some in any text, and each lap moves the paper further from its authors. Run single rounds again only for text that was added or rewritten since.

## Running it as a loop

One iteration is one round. In Claude Code, this request goes on by itself and pauses at the end of a group:

```
/loop Continue the reading rounds of complete-paper: run rounds.py next, finish that one round as references/rounds.md says, and stop at the end of a group to ask me.
```

In other agents, ask "do the next round" each time. In Audit mode nothing is corrected: give each finding the status `author` and close the round.

For a first trial, run rounds 1 to 3 and look at the findings before going on.

## What this costs, and what is not known

A paper with seven sections, four figures and 60 references takes about 50 readings, several times the work of one audit. Short papers take fewer, because the units follow the text. The number of rounds, the limit of 30 percent, the 1200 words of a reading and the single second reading are own rules of this skill. They follow from use: findings collected item by item were sound, but correcting them all at once replaced most of a text. Whether rounds find more than one careful audit has not been measured.
