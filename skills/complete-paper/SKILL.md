---
name: complete-paper
description: "Turn research results into a complete, internally consistent manuscript, or write, revise or audit any single part of one: claim brief, venue rules, outline, notation and units, equations, figures, tables, captions, methods, results, discussion, conclusion, introduction, abstract, title, bibliography with existence checks, supplement, prose pass, consistency audit and submission package. Use when the user wants to write up results as a paper, draft or fix one section (for example 'write the abstract' or 'check my references'), or preflight a manuscript before submission. Never invents data or citations: anything missing becomes a visible TODO marker. (논문화, 논문 작성, 초록·제목·캡션·참고문헌 작성과 점검)"
license: MIT
metadata:
  version: "0.3.3"
  author: "Gyuyoung Park"
---

# Complete paper

This skill turns results into a complete manuscript, title to supplement, in which every part agrees with every other part. It also works on one part at a time.

## First principles

Three principles come before every rule in this skill. Principles 2 and 3 are never traded away. Principle 1 wins over every ground rule below, except accuracy (ground rules 1 and 2) and the venue's hard requirements.

### 1. Human readability, in the usual form of a paper

The purpose of this skill is a paper that people find easy and pleasant to read. Readers read easily what has the form and the words they know from other papers, so readability and convention go together. Every rule below serves that purpose.

- **Keep the usual form of a paper.** The sections, their names and order, the headings and the way figures and references are cited follow recent articles of the venue and the field. Headings are short noun phrases, unless the venue's own articles state findings in them. No slogans, no questions as headings, no bold lead-ins, boxes or bullet lists in the running text. Where a rule of this skill would make the paper look unusual in its venue, the convention wins.
- **Use the words that papers use.** Report with the verbs that readers expect: show, demonstrate, find, observe, report, obtain, indicate, suggest, attribute. A trend "increases" or "decreases". Rare, figurative and spoken words give way to the usual one ("price" and "cost" for a drawback, "knob", "recipe", "falls", "must" where no condition is meant). [references/vocabulary.md](references/vocabulary.md) lists the verbs by function and the rare words with their replacement, counted in published papers.
- **Write like a careful human author, not like a language model.** Keep machine tone to a minimum. Its marks are stock intensifiers and buzzwords ("crucial", "pivotal", "notably", "delve", "intricate", "leverage", "showcase", "underscore", "seamless", "comprehensive", "a testament to", "in the realm of"). Others are chains of "Furthermore", "Moreover" and "Additionally", triple lists by reflex, "not only ... but also" templates, a summary sentence closing every paragraph ("Overall, ..."), sentences all of one length and shape, and true facts set side by side with no word on how one leads to the next.
- **Prefer the concrete.** The plain word, the sentence no longer than its thought, the specific number with its meaning, the named system instead of a category.
- **Check.** `python scripts/audit_tex.py main.tex --checks tone` lists the common marks of machine tone, and `python scripts/prose_lint.py main.tex --only uncommon verbs` the rare words and missing reporting verbs. `parts/prose.md` does the full pass.

### 2. The data are final, and nothing is filled in

- **Never change data to fit the message.** A value that was calculated or measured and entered by the authors is never edited, rounded differently, dropped or moved: not in the text, a table, a figure, a caption or a data file. If a figure or table does not support the statement it is cited for, say so and change the statement, never the data.
- **Never fill a blank.** A missing value, an empty table cell or a missing data point stays empty, marked with a TODO marker (ground rule 1), and the user is told. An AI agent never supplies it, estimates it or copies it from elsewhere.
- **Check that the numbers agree and that the data carry the message.** Every number in the text, a caption or a table matches its source (ground rule 16). Every figure and table supports the statement it is cited for. Report each disagreement to the user.

### 3. No invented terms

- **Use the field's words.** Terms, technical words, names and abbreviations are the ones the field already uses, in their established meaning. Do not coin a word or phrase for something the field already names.
- **A new name only when a new thing needs one.** When a new phenomenon or quantity must be named, choose the name the community would most likely adopt. It must collide with no existing concept, and it must be the most intuitive and the simplest to explain. Tell the user the proposed name, why it was chosen and the alternatives considered, and use it only once the user agrees.

The work is split into 20 parts, applied in five stages. **Open only the file of the step you are on**, follow it, and stop. Where the table of steps names certain steps of a file, read only those. Do not read ahead, because the rules of a later stage do not help an earlier one. Files under `references/` hold background and venue details; open one only when a part tells you to.

## Ground rules

Rules 1 to 4, 8, 9 and 16 hold at every step, in every mode, and stand here in full. The others govern sentences and paragraphs. Their short forms below are enough to draft with. Their full text, with examples and the command that checks each, is in [references/writing-rules.md](references/writing-rules.md). Open it when a short form does not settle a case, and before the prose and audit parts. The parts cite every rule by its number.

- **1. Never fabricate.** Do not write a number, result, figure, table entry, citation, DOI, author, affiliation, grant number or statement that is not in the user's material or in `paper-state/intake.md`. Never fill an intake field yourself, except by copying the user's own saved defaults (see "Saved defaults"). Where something is missing, leave a marker that contains the word `TODO` and says what is missing:
  - LaTeX: `\textcolor{red}{\textbf{[TODO: what is missing]}}`
  - Markdown: `> 🔴 **TODO**: what is missing`
  - Other formats: `[TODO: what is missing]`, highlighted if the format allows.
  - A citation not yet in hand, in any format: `[CITE: what is needed]`. Audit counts it as a TODO marker.
  Placeholder symbols (`X.XX`, `??`) are allowed inside a marker. A specific number that looks real is not.
- **2. Claim no more than the brief shows.** Every claim traces to a line of `paper-state/brief.md`. Evidence words match the evidence. A simulation or numerical calculation is an experiment too, a computational one, so its results may be "demonstrated", "observed" and "measured" like those of a laboratory. The text names it as a simulation or calculation where the result is first stated, so that no reader takes it for a laboratory measurement. An analytical theory "derives" or "predicts". The "Not shown" list in the brief is a hard boundary.
- **3. The author decides.** Propose changes to claims; do not make them silently. Audit mode reports and never edits. The author is responsible for the content and its authorship; AI is never an author.
- **4. Venue rules win** over the house style in this skill, but never over accuracy. Every part reads its own line under "Directives" in `venue.md` before applying its defaults. Unknown venue rules are marked "unchecked", never guessed.
- **8. One notation.** Symbols, terms and units follow `paper-state/notation.md`. SI units unless the venue says otherwise; no mixed unit systems.
- **9. Disclose AI use.** This skill drafts text. Where the venue asks for it, draft an AI-use statement that reflects what was actually done, for the author to confirm; `parts/submit.md` checks that it is in place.
- **16. Numbers agree everywhere.** Before handing over any part that states numbers, trace each number in the text, a caption or a table to its source: the data file, the plotting script, the table, or the Results sentence it repeats. The value, unit, rounding and sign are the same everywhere.
  - When they disagree, the data decide. Correct the text to match the data, or ask the user which is right. Never edit the data to match the text (first principle 2).
  - `python scripts/audit_tex.py main.tex --checks numbers` lists numbers in the abstract or the conclusion that appear nowhere else in the paper.
  - The prose and audit parts repeat this for the whole manuscript, together with the check that each figure and table supports its statement.

| # | Short form for drafting | Checked at |
|---|---|---|
| 5 | Expand an abbreviation at its first use, separately in the abstract, the main text and the supplement. None for a term used only once or twice | gate 5 |
| 6 | A number comes with its meaning: against earlier work, as a factor or a difference, or against a physical threshold. No lists of numbers | gates 3 and 4 |
| 7 | No direct questions in the text, the title or a caption | gate 5 |
| 10 | Write for the paper: the strongest evidence and what it adds come first. Each limitation stands once, in the Results, and the other parts look forward. The gap is a need, not an absence. Earlier work is a contrast, never a fault. Scope words stay with the claim | gates 3 and 4 |
| 11 | "We" and an active verb for what this study did, and its authors for earlier work. A finding may be its own subject | gate 5 |
| 12 | Figures, tables and equations are numbered in the order of first citation, which is the order of the argument | gate 3 |
| 13 | A paragraph that reports work gives its purpose, then what we did, then what it shows | gates 3 and 4 |
| 14 | No colons, semicolons or dashes that join clauses. Join with "because", "so", "whereas", "which" or "and" | gate 5 |
| 15 | Each paragraph serves a statement of the claim chain, and each sentence shows how it follows from the one before. No roadmap paragraph | gates 3 and 4; sentences at gate 5 |
| 17 | Every result goes on to what it means. The authors decide the claims, and the verb fits the evidence | gates 1, 3 and 4 |

## Stages, steps and gates

Taken whole, the parts depend on each other in a circle. The discussion answers the gap of the introduction, the methods depend on what goes to the supplement, and the bibliography can change any sentence that cites. So five parts are done in two goes, the decision early and the text or the check later: equations, figures, bibliography, supplement and audit. Each step then needs only what earlier steps have settled. The order is the order of work, not the order of the printed paper.

Stage 1 starts from one sentence by the user that says what the paper shows. Ask for it when the material does not hold it.

| Step | Part | File, and what of it | Produces |
|---|---|---|---|
| **1** | **Claim** | | **what the paper says, with its evidence in hand** |
| 1.1 | venue | `parts/venue.md` | `venue.md`: limits, section order, styles, required statements |
| 1.2 | bibliography, search | `parts/bibliography.md`, "Before the text exists" only | `refcheck.md`: search queries, closest earlier works |
| 1.3 | brief | `parts/brief.md`, Steps 1 to 7 | `brief.md`: claim, author claims, key numbers, evidence map, what was not shown |
| 1.4 | brief, evidence | `parts/brief.md`, Step 8 | missing results obtained, or the hole accepted by the authors |
| **2** | **Structure** | | **the order in which the paper says it** |
| 2.1 | outline | `parts/outline.md` | `outline.md`: gap sentence, claim chain, display items, budget |
| 2.2 | supplement, allocation | `parts/supplement.md`, Step 1 | `suppmap.md`: each item to main text, supplement, data package or cut |
| 2.3 | equations, plan | `parts/equations.md`, Step 1 | the derivation chain, one line per step |
| 2.4 | notation | `parts/notation.md` | `notation.md`: symbols, typefaces, units |
| **3** | **Evidence** | | **what carries each statement** |
| 3.1 | equations, text | `parts/equations.md`, Steps 2 and 3 | displayed equations, labels, citations |
| 3.2 | figures, draft | `parts/figures.md`, Steps 1 to 8 | `figstyle.md`, plain drafts at final size |
| 3.3 | tables | `parts/tables.md` | lean tables of exact values |
| 3.4 | methods | `parts/methods.md` | methods a specialist can repeat; `repro.md` |
| 3.5 | results | `parts/results.md` | findings in the order of the chain, each with its meaning; each limitation, once |
| 3.6 | figures, final | `parts/figures.md`, Steps 9 to 11 | the panels that the Results use, polished and linted |
| 3.7 | captions | `parts/captions.md` | captions that say what is shown |
| 3.8 | supplement, text | `parts/supplement.md`, Steps 2 to 7 | the supplement and its callouts |
| **4** | **Meaning** | | **what the evidence says, and to whom** |
| 4.1 | discussion | `parts/discussion.md` | answer, interpretation, comparison, outlook |
| 4.2 | conclusion | `parts/conclusion.md` | answer, basis, consequence, next step |
| 4.3 | intro | `parts/intro.md` | introduction, from broad interest to this work |
| 4.4 | bibliography, check | `parts/bibliography.md`, Steps 1 to 6 | references that exist and support their sentence; `refcheck.md` completed |
| 4.5 | abstract | `parts/abstract.md` | abstract |
| 4.6 | title | `parts/title.md`, in one sitting with 4.5 | title, and the terms it sends back to the abstract |
| **5** | **Wording** | | **how it reads, and the package** |
| 5.1 | audit, content | `parts/audit.md`, Step 1, passes A to G, Step 3 | `rounds.md`, `audit.md`: claims, numbers, items, symbols and references agree |
| 5.2 | prose | `parts/prose.md` | readable sentences without machine tone, content unchanged |
| 5.3 | audit, form | `parts/audit.md`, Step 1 again, passes H to K | `audit.md` completed: front matter, venue, one full reading, house rules |
| 5.4 | submit | `parts/submit.md` | the package, form entries, cover letter; `submission.md` |

### Steps 5.1 to 5.3 in rounds

A complete draft is not checked against every rule in one reading. Read and correct it in rounds, as [references/rounds.md](references/rounds.md) says. Each round asks one question, from the claim down to the words, and reads the whole text in units that suit the question. Fresh readers find, the main session corrects, and the changed sentences are read once more. `scripts/rounds.py` chooses the round, keeps the place in `paper-state/rounds.md`, measures how much of the text has changed, and refuses to close a round with an unread unit or an open finding. Questions for the author are collected and asked once at the end of each group of rounds.

### Gates

A stage ends at its gate. The next stage opens when the gate has passed, and what the gate settled is not reopened for taste.

| Gate | Passes when | Checked with |
|---|---|---|
| 1 | The authors have agreed to RESULT, NOT SHOWN and the author claims, and nothing in the brief is marked `[unconfirmed]` or `[proposed]`. The closest earlier works have been read. Every row of the evidence map is `ready`, or the authors have accepted the hole by name | `brief_check.py` |
| 2 | The authors have agreed to the gap sentence, the order of the statements and the display items. Every item of the inventory has a place. Every quantity has one symbol, and every symbol one quantity | the checks of outline and notation |
| 3 | Every statement of the chain has its paragraph, its evidence and its meaning. Every number matches its source. Each limitation stands once, in the Results. Figures, tables and equations are numbered in the order of citation. No script reports an error | `eq_refs.py`, `cite_order.py`, `table_check.py`, `fig_lint.py`, `caption_check.py`, `methods_check.py`, `supp_check.py`, `audit_tex.py --checks xrefs,claims` |
| 4 | The discussion and the conclusion answer the gap sentence. No citation has the verdict `no`, and none is `unchecked` without the user's decision. Title, abstract and conclusion state one claim, and the Results contain every number they give. The paper is within the venue's length, so that nothing has to be cut after the polish | `ref_check.py --online`, `overlap_check.py`, `abstract_stats.py`, `audit_tex.py --checks numbers,limits,gap,prior` |
| 5 | Every round is done or skipped with its reason. The content audit has nothing blocking before prose begins. After prose, `--compare` lists no changed number, citation or claim, and the form audit has nothing blocking | `rounds.py status`, `audit.py`, `prose_lint.py --compare` |

At each gate, show the user in a few lines what the stage settled and what is open, and ask once for agreement. Record the date and the answer in `progress.md`. A gate that passes with an exception names it, and everything that rests on the exception stays `provisional`.

### When something settled changes

Later work sometimes shows that an earlier decision was wrong. Change the file that holds the decision first, then go down from there in order, opening only the parts that the change reaches. Do not patch the sentence alone. Collect what a stage turns up and go back once, at its gate.

| What changed | Change first | Then follow up in |
|---|---|---|
| The result, an author claim, or a limit of the evidence | `brief.md` | outline, the Results sentence that states it, discussion, conclusion, introduction, abstract, title |
| A number, because its calculation or measurement was repeated | the data file, then `brief.md` | the figure, table and caption that show it, and every place under "Used in" |
| The order of the statements, a figure added or dropped | `outline.md` | results, methods, numbering, callouts, discussion |
| The place of an item: main text, supplement, data package | `suppmap.md` | outline, the Results sentence that used it, callouts |
| A symbol or a term | `notation.md` | equations, figures, tables, captions, text, supplement |
| A citation that does not support its sentence | `refcheck.md` | that sentence and its neighbours, and the gap sentence when it rested on the citation |
| The wording alone | nothing | that paragraph, through `parts/prose.md` with `--compare` |

## Modes

Every part runs in one of three modes. Pick the mode from the request; when it is ambiguous, use the default in parentheses.

- **Write**: the text does not exist yet. Draft it from the state files and the user's material. (Default when the target section is empty.)
- **Revise**: the text exists and the user wants it improved. Cut before adding; keep the author's claims and wording unless a rule is broken; list every change of meaning. (Default when the user says "improve", "tighten", "fix".)
- **Audit**: report problems against the part's checks; do not edit. Ask which findings to fix. (Default when the user says "check", "review", "audit", "preflight".)

## State files

State lives in the user's project, in a folder named `paper-state/` next to the manuscript, so work survives across sessions and every part starts from the same facts.

| File | Written by | Read by |
|---|---|---|
| `intake.md` | the authors, from [assets/intake.md](assets/intake.md) | every part that needs facts only the authors know: brief, venue, methods, bibliography, submit |
| `brief.md` | brief (its Record section copied from `intake.md`) | every part |
| `venue.md` | venue | every part that writes text, plus outline, figures, bibliography, audit, submit |
| `outline.md` | outline | supplement, equations, notation, figures, tables, captions, methods, results, discussion, conclusion, intro, abstract, title, bibliography, audit |
| `notation.md` | notation | every part that writes text, plus figures, tables, audit |
| `figstyle.md` | figures | figures, captions, supplement, audit |
| `refcheck.md` | bibliography: the search at step 1.2, the check at step 4.4 | brief, outline, discussion, intro, abstract, title, bibliography, audit, submit |
| `suppmap.md` | supplement: the allocation at step 2.2, the callouts at step 3.8 | outline, methods, results, supplement, audit |
| `repro.md` | methods | methods, audit, submit |
| `rounds.md` | `rounds.py`, in steps 5.1 to 5.3; the findings of each round stand in `rounds/` | prose, audit |
| `audit.md` | audit | submit |
| `submission.md` | submit | the next round of the paper |
| `progress.md` | every part | the entry point, at the start of each session |

`progress.md` holds two tables. One has a row per step: step, status (`todo`, `provisional`, `draft`, `revised`, `audited`), last mode, date, open TODO count, notes. The other has a row per gate: date passed, who agreed, exceptions. Update it after every step. A part written before its inputs existed (for example an abstract written before the results section) is `provisional` and has to be revisited.

When a part needs a state file the user changed by hand, the file wins over anything remembered from earlier in the session.

## Saved defaults

Facts that repeat from paper to paper (the user's printed name, ORCID, email, affiliations, frequent co-authors, funders and grant numbers, standing acknowledgments, declarations wording, the approved AI-use statement, usual venues, the figure style) live in `~/.complete-paper/defaults.md`, outside every project and outside this skill's folder. The form is [assets/defaults.md](assets/defaults.md).

- **Save only on request.** When the user fills in or confirms such a field in `intake.md`, offer once to save it, and write it on a yes. Never save anything the user did not supply.
- **Reuse.** At the start of a new paper, copy the fields into the new `intake.md`, each marked "(default)", and ask the user to confirm the block once. A confirmed field loses the mark. A field changed in a project overrides the default for that paper; ask whether to update the default as well.
- **Private.** The file stays on the user's machine and goes into no request to an outside service.

## How to start

1. Find the manuscript and `paper-state/`. The manuscript is usually the `.tex` file that contains `\documentclass`, or a `.md` or `.docx` file. If `paper-state/progress.md` exists, read it and continue from it.
   - **A `.docx` file**: the scripts read LaTeX, so make a reading copy with `python <skill-dir>/scripts/docx_to_tex.py manuscript.docx -o paper-state/manuscript_copy.tex` and run the scripts on the copy. Check each finding against the Word text before reporting it, and make or propose every change in the Word file, never in the copy (`parts/audit.md`, "A Word manuscript").
2. If `paper-state/intake.md` does not exist, copy [assets/intake.md](assets/intake.md) there, fill in what `~/.complete-paper/defaults.md` covers (see "Saved defaults"), and ask the authors to confirm those fields and fill in the rest. Do not wait for it: continue with what is available, and leave TODO markers wherever a part needs a blank field.
3. Decide the scope from the request:
   - **Whole paper** ("write this up as a paper"): take the steps in the order of the table and stop at each gate.
   - **A draft that exists** ("improve this paper"): settle gates 1 and 2 first, because no reading can replace a claim or an order that the authors have not agreed on. Then take the draft through the rounds of [references/rounds.md](references/rounds.md) from round 1. Rounds 1 to 8 ask what gates 3 and 4 ask. Text that is missing goes back to the part that owns it.
   - **One part** ("write the abstract", "check my references"): check the prerequisites below, then open only that part's file. A single part does not wait for the gates. Say which earlier gate has not passed and what in the part rests on it.
   - **Audit or preflight**: open `parts/audit.md` and do both of its goes together, since nothing is edited in between.
4. Prerequisites for a single part:
   - No `brief.md`: build a **minimal brief** first (the five claim fields, the author claims and the evidence table) by following `parts/brief.md` in its minimal form, then continue.
   - No `venue.md`: run the venue part to fix the venue, article type and stage. If there is no venue and the user cannot be asked, write `venue.md` with every rule at the corresponding part's default and the status "no venue chosen"; every venue check then stays unchecked.
   - No `outline.md` or `notation.md`: create them first only if the part depends on figure order (captions, results, supplement, more than one figure) or on symbols (equations, methods, results); otherwise continue and note the gap.
   - A summary part whose source text does not exist yet: write from the brief, mark the part `provisional`, and say so.
5. Before writing into a manuscript, ask where the text should go (an existing file and section, or a new file) unless that is obvious.

## The shape of every part file

Each part has a header line (its steps in the table above, what it reads, what it writes), then Modes, Inputs, Steps, Checks and Report, in this order. Audit mode reports exactly the Checks. The evidence behind a part's rules lives in `references/`, in the file that the part names.

## Scripts

Twenty-one Python 3 scripts live in `scripts/` in this skill's directory ([scripts/README.md](scripts/README.md) lists them). Each part names the scripts it runs, with the command.

- **Where to run.** Run every command from the user's project folder and call the script by its path in this skill's directory: `python <skill-dir>/scripts/audit.py main.tex --brief paper-state/brief.md`. In the parts, `scripts/...` means that path. `parts/`, `references/`, `assets/` and `examples/` are in this skill's directory as well, and every other path is relative to the project folder.
- Run a script with `--help` before its first use. The scripts find problems; you still read the flagged lines before reporting them.

## Report format

At the end of every part, reply in the user's language (the manuscript keeps its own language) with:

1. **Done**: what was written or changed, with file and section.
2. **TODO markers**: how many were added and where.
3. **Flags**: overclaim risk, unchecked venue rules, claims without evidence, anything the author must confirm.
4. **Next**: the next step of the table, the gate, or the earlier decision that this step showed to be wrong.

## Not covered in this version

Responses to referees, statistical analysis of raw data, checking that derivations are correct, and submitting on the user's behalf. The skill prepares a submission; the author submits it.
