# Changelog

## [Unreleased]

## [0.4.0] - 2027-01-02

### Changed
- **The order of work.** The 20 parts are applied in five stages (claim, structure, evidence, meaning, wording) instead of in table order from A to D. In the old order the parts depended on each other in a circle, so that later parts kept sending the text back. Equations, figures, bibliography, supplement and audit are now done in two goes. The decision comes early (the search for the closest earlier work, the derivation chain, the place of each item, the draft figures, the audit of the content), and the text, the polish or the check later.
- **Gates.** Each stage ends at a gate with conditions, the scripts that test them and one question to the user. `progress.md` records them. A table says what to change first, and what to follow up, when something already settled changes. An existing draft is taken in at the first gate that it does not pass.
- The brief is closed only when every row of its evidence map is ready or the authors have accepted the hole by name. The outline fixes the gap sentence, which the discussion, the conclusion, the introduction and the abstract then share.
- The abstract follows the check of the citations, and abstract and title are one sitting. The content audit comes before the prose pass and the form audit after it.
- `SKILL.md` is shorter. Ground rules 1 to 4, 8, 9 and 16 stand there in full. The ten rules about sentences and paragraphs have a short form for drafting, and their full text moved to `references/writing-rules.md`. The numbers of the rules are unchanged.
- `ref_check.py --ledger` and `supp_check.py --ledger` add their tables below what an earlier step wrote into the file, and `--force` renews only those tables.

### Added
- **Reading in rounds.** `references/rounds.md`: a complete draft is read and corrected one question at a time, in 14 rounds and a recheck, from the claim down to the words. Whole-paper questions are read over the whole paper, close questions section by section, figure by figure or ten references at a time. Fresh readers find, the main session corrects with the smallest change, and the changed sentences are read once more. Questions for the author are asked once at the end of each group. Steps 5.1 to 5.3 and the improvement of an existing draft run this way, by themselves with `/loop` in Claude Code.
- `rounds.py` keeps the place (`paper-state/rounds.md`). It gives the next question with its rules, scripts and units, lists what the corrections of a round changed, marks sentences changed for a second time, and measures the share of new words since the start. It refuses to close a round with an unread unit, an open finding, more new words than the limit, or, in the rounds about wording, a changed number, citation or formula.
- `tests/test_rounds.py`.
- `tests/test_order.py` checks that the table of steps, the header lines of the parts, the files they name and the rule numbers they cite agree, and that no step reads a state file that only a later step writes.

## [0.3.3] - 2026-12-30

### Added
- `references/vocabulary.md` has a section on wording that reviewers question, in eight groups with the usual replacement: claims stronger than the evidence, promotion, vague amounts, spoken language, opinion, addressing the reader, padding, and phrases carried over from another language. The words are not forbidden, and the prose part points to the list.

## [0.3.2] - 2026-12-30

### Fixed
- `prose_lint.py` credited a citation placed after the full stop, as superscript styles do (`.\cite{...}`), to the next sentence. "Several studies have measured this.\cite{a}" was reported as uncited, and an uncited "Recent works ..." after it was not reported. The checks on how a sentence begins missed the sentences after such a citation, and a paragraph that ended in one counted one sentence too many. The citation now belongs to the sentence before it, so a manuscript gives the same findings with its citations before or after the full stop. A sentence that opens with a citation (`\citet{a} showed`) keeps it.

## [0.3.1] - 2026-12-29

### Fixed
- `prose_lint.py` reported line numbers that were too small, by up to two lines for every figure and also after labels, spacing commands and citations over two lines. The text lost the line break that followed such a command. A sentence after a superscript citation (`.\cite{...}`) was placed on the line before. A blank line after such a command now ends the paragraph. The words the script finds are the same, and the other scripts were not affected.

## [0.3.0] - 2026-12-28

### Added
- First principle 1 is now "Human readability, in the usual form of a paper". Sections, headings and words follow recent articles of the venue and the field, and where a rule of this skill would make a paper look unusual there, the convention wins.
- `references/vocabulary.md`: the verbs with which papers report, by function, and the words they seldom use, each with the usual word. The shares were counted in 3747 abstracts and 93 full texts from arXiv, 2014 to 2021.
- `prose_lint.py` has two more categories. `uncommon` lists rare, figurative and spoken words ("must", "price", "knob", "falls" for a trend) with the usual wording, and `verbs` an abstract without any of the usual reporting verbs or a long text with very few of them. The profile counts the reporting verbs.
- Ground rule 15 now also holds between sentences: name how each sentence follows from the one before (cause, consequence, contrast, detail, condition, next step) and make it visible, and rewrite the neighbours of a sentence inserted later. The prose part has a worked example, and the results, introduction, abstract and conclusion parts say what the rule means there.
- `audit_tex.py --checks links` lists paragraphs, the abstract included, in which neighbouring sentences show no link. `audit.py` runs it with the house rules, which never block. `reverse_outline.py --links` prints every sentence and marks the loose ones.

### Changed
- Headings inside the Results are short noun phrases by default. The skill asked for headings that state findings, but none of 308 subsection headings in the 93 articles was a sentence. Findings as headings remain for venues whose articles have them.
- The model sentences and the example paper use the usual words ("decreases", "requires twice the current") in place of "falls", "cost" and "price".
- Ground rule 14 asks to join two clauses with the word that states their relation before splitting them. Splitting at every colon, semicolon and dash left facts side by side.
- The example paper `examples/supplement/` opens its results paragraphs with their purpose, says what each result means and joins its sentences.

### Fixed
Contradictions between the documents, found by reading every part, evidence file, script and example against the ground rules.
- **Openings.** The results, prose and outline parts now say the same as ground rule 13: the purpose first, the finding by the second sentence. The outline no longer plans a Discussion that opens with a summary, or a letter whose first paragraph tells the whole story.
- **Verbs.** Ground rule 17 offered "demonstrate" for calculated results, and four parts forbade it. An experiment now includes a computational one: a simulation or numerical calculation may demonstrate, observe and measure, and the text names it as a simulation or calculation where the result is first stated. The abstract, introduction, discussion, brief and title parts say the same.
- **Limitations.** When a rival explanation is not excluded, the Results say so once and the Discussion names what would decide between the two.
- **Supplement.** A result outside the claim chain is cut or stays in the data package, as `parts/supplement.md` says. The results and outline parts used to send it to the supplement.
- **AI disclosure.** The brief records this skill among the AI tools. It used to copy the intake, which lists only the other tools, so a paper drafted with this skill could have declared none.
- **Submission.** The agent never submits. `parts/submit.md` allowed it on request, against `SKILL.md`.
- **Citations.** The introduction part asks to read a work before writing a sentence about it, also when it is in the user's bibliography.
- **State files.** Commands in four parts named `brief.md`, `figstyle.md`, `suppmap.md` and `refcheck.md` without `paper-state/`, so they failed or wrote to the wrong folder.
- **Minimal brief.** The five claim fields, the author claims and the evidence table, the same in `SKILL.md`, `parts/brief.md` and `brief_check.py --minimal`.
- **Counts and limits.** The conclusion has four moves and two to five sentences, with word guides that fit them; the abstract has up to three Result sentences, which gives its five to seven; an abbreviation needs three uses in the text, also in `audit_tex.py`.
- **Scripts.** `audit.py` treats a number of the abstract that the body lacks as an error, as the audit part says. The advice of `prose_lint.py`, `cite_order.py`, `table_check.py` and `audit_tex.py` follows the ground rules on meaning, purpose, blanks and uncited equations.
- **Example.** The main text and the supplement of the example paper gave the reference current with different factors (2 and 4); both now have the 4 that the derivation gives.
- Smaller ones: tense of our own actions, colons in model captions and callouts, symbols that occur only in equations, references to equations further down, the starting pattern for benchmark papers, the intake fields that the saved defaults need, wrong pointers and counts in the evidence files and the READMEs.

## [0.2.0] - 2026-12-28

### Added
- Ground rule 17, "Say what each result means": the authors decide three to five claims before drafting, each results paragraph goes from the result to its cause or meaning and to our judgement, the verb fits the evidence (show, attribute, imply or indicate, suggest), and no later edit deletes or weakens a claim.
- `brief.md` has a table "Author claims" (claim, the result that carries it, strength), asked for in the intake form and checked by `brief_check.py`. A claim the agent proposes is marked `[proposed]` until the authors confirm it.
- `audit_tex.py --checks claims` lists results paragraphs that report a figure, a table or a number and hold no word that says what it means, a Discussion or Conclusion in which no sentence is worded as our claim, and empty statements of importance ("has important implications"). `audit.py` runs it with the house rules, which never block.
- `prose_lint.py --compare` lists the sentences whose claim an edit lost.
- The results part divides its verbs for inference by evidence, the discussion part has a fourth grade ("suggested"), and pass B of the audit part reads each results paragraph for its result, claim and evidence.
- `scripts/docx_to_tex.py` makes a LaTeX reading copy of a Word manuscript, so that the other scripts can check it. Superscript citation numbers become `\cite` (ranges expanded, exponents such as 10^5 kept), the numbered reference list becomes `thebibliography`, Heading styles and short bold lines become sections, numbered equation tables become labeled equations, "Fig. N |" legends become figure floats, and Extended Data legends are kept apart from the main figures. It prints what it read and what it could not, and will not overwrite a `.tex` file it did not write. Standard library only; the tests build an invented `.docx` with `zipfile` (`tests/fixtures/word/make_docx.py`).
- The route for a Word manuscript in `parts/audit.md` ("A Word manuscript") and in "How to start" of `SKILL.md`: convert, run the scripts on the copy, check each finding against the Word text.

### Fixed
These came up when the skill audited a real Word manuscript on 2026-11-24.
- `audit.py` flags a statement left ending in an ellipsis ("publicly available via …") and figure or table numbers left as "Fig. X", "Supplementary Fig. X" or "Table X". "Table X" is not flagged where ten or more tables make it the tenth table in Roman numbering.
- `audit_tex.py --checks xrefs` reported every figure as never cited when the text types "Fig. 1" without `\ref`, as text from Word does. Typed figure and table numbers now count as citations, with lists and ranges ("Figs. 2 and 3", "Figs. 5–6"); "Extended Data Fig. 4" and "Supplementary Fig. 4" do not count as main figures, and a panel range ("Fig. 1a–c") is not a figure range. In a supplement, typed numbers are not read, since they usually point to the main text.
- `cite_order.py` read only the first number of a typed list, so "Figs. 2 and 3" left Fig. 3 uncited. It now reads every number of a list or range ("Figs. 2 and 3", "Figs. 6–8", "Tables I and II"), with the panels of each ("Fig. 4a,b and 5(c)"); "Extended Data Figs. 9 and 10" still counts for no main figure. A typed number at the end of a sentence before a word starting with T or K ("Fig. 1. The ...") was taken for a quantity in tesla or kelvin and not counted; a unit must now be a whole word.
- `prose_lint.py` said an abbreviation is "defined 2 times" when it is defined once in the abstract and once in the main text, as ground rule 5 requires. The abstract and the text are now counted apart.

## [0.1.0] - 2026-11-24

### Added
- Entry skill `skills/complete-paper/SKILL.md` with the 20-part table, writing order, modes and state files.
- First principles: (1) a paper written for people, with machine tone kept to a minimum; (2) data are final and blanks are never filled in, with every number traced to its source (ground rule 16); (3) no invented terms, and a new name only with the user's agreement. Ground rule 15: every sentence and paragraph in context, evaluated with a reverse outline, and no roadmap at the end of the introduction. Ground rule 10: earlier work is described by how this work differs from it, never as a fault.
- Ground rule 10: write for the paper, leading every part with its selling point, and state each limitation once, in the Results; scope words stay inside the claim.
- Ground rule 11: what this study did is written with "we" and an active verb ("we implement", "we show"), not in the passive or with activity verbs.
- Ground rules 12 to 14: figures, tables and equations numbered in the order of the argument; each paragraph opens with its purpose ("To validate ..."); no colons, semicolons or clause dashes in running text. Ground rule 10 now frames the Discussion as forward-looking and the gap as a need.
- Saved defaults: repeated facts (author block, funding, declarations wording) saved once in `~/.complete-paper/defaults.md`, with the form `assets/defaults.md`.
- Templates for the 20 parts under `skills/complete-paper/parts/`.
- Author intake form `skills/complete-paper/assets/intake.md` for facts only the authors can supply.
- Abstract part (five-move structure, sentence and number rules, fourteen checks) with `references/abstract-evidence.md` and `scripts/abstract_stats.py`.
- Title part (the claim sheet of `brief.md`, search queries, candidate drafting, seven checks) with `references/title-evidence.md`.
- Outline part (central claim, claim chain with display-item roles, venue budget, display-item specifications, section plan, twelve checks) with `references/outline-evidence.md`.
- Figures part (paper style table, message to plot, final size, lettering, legends, axes, layout, schematics, main or supplement by panel, lint then look, export, seventeen checks) with `references/figures-evidence.md`, `scripts/fig_style.py`, `scripts/schematic3d.py`, `scripts/fig_lint.py` and rendered examples under `examples/figures/`.
- Bibliography part (four checks per reference: exists, matches its record, supports its sentence, formatted; coverage audit; `refcheck.md` ledger; fourteen checks) with `references/references-evidence.md` and `scripts/ref_check.py`.
- Figure examples `examples/figures/before.py`, `after.py`, `schematics.py`, `figstyle.md` and their output, and the planted-fault cases `evals/figures/lint_cases.py`.
- Tables part (table, figure or sentence; a layout for the comparison; rules and alignment; title and notes; lean tables in SI units with a shared unit or narrow-column symbols defined in the caption; values copied unchanged and blanks never filled; fourteen checks) with `references/tables-evidence.md` and `scripts/table_check.py`.
- Brief part (five claim fields, the result placed against earlier work, key numbers with their sources, the evidence map, a Record section copied from the intake form, ten checks) with `scripts/brief_check.py` and `examples/brief/brief.md`.
- Methods part (place by venue, a checklist by kind of work, `repro.md` filled against the manuscript, twelve checks) with `references/body-evidence.md`, `scripts/methods_check.py` and `examples/methods/repro.md`.
- Results part (the claim chain in order, five moves from purpose to meaning, numbers with uncertainty and a reference, observation kept apart from inference, each limitation stated once here, twelve checks) with `scripts/cite_order.py`.
- Discussion part (answer, interpretation against the leading alternative, comparison by how earlier work differs, an outlook instead of a list of limitations, graded interpretation, twelve checks).
- Prose part (profile first, paragraphs, sentences, words, machine tone repaired at its cause, plain punctuation, protected content, thirteen checks) with `references/prose-evidence.md` and `scripts/prose_lint.py`.
- Audit part (every part's script in one run, eleven reading passes including the house rules, an independent reading, blocking levels, eight checks) with `references/audit-submit-evidence.md` and `scripts/audit.py`, which also runs `audit_tex.py`.
- Submit part (limits re-verified, a frozen version, review copy, clean sources, required statements and the AI-use statement, form entries, cover letter, preprint, `submission.md`, thirteen checks) with `scripts/submit_check.py`.
- Planted-fault cases `evals/text/cases.py` (41) and `evals/finish/cases.py` (25), run by the tests on a copy of the skill.
- README in English and Korean.
- Supplement part (four places for every item, a 1-to-1 ceiling, callout budget, sections that open with their answer, one style with the main text, the data package, fifteen checks) with `references/supplement-evidence.md`, `scripts/supp_check.py`, the example under `examples/supplement/` and the cases `evals/supplement/supp_cases.py`. `scripts/eq_refs.py` resolves references between a main text and a supplement linked with xr.
- Captions part (inventory, caption order, what stays out, form and length, hand-off to the text, twelve checks) with `references/captions-evidence.md` and `scripts/caption_check.py`.
- Conclusion part (form by venue, four moves with the scope inside the claim, no duplication with abstract and introduction, twelve checks) with `references/conclusion-evidence.md` and `scripts/overlap_check.py`.
- Introduction part (reader and gap, five-move funnel, citation rules with a literature check for the gap, twelve checks) with `references/intro-evidence.md`.
- Notation part (symbol choice, typeface, hats, first-use definitions, units, eight checks) and a new equations part (derivation chain, layout, numbering and citation, nine checks), with `references/notation-standards.md` and `scripts/eq_refs.py`.
- `scripts/audit_tex.py` (counts `[CITE: ...]` placeholders as open markers; the `limits` check flags limitation sentences outside the Results; the `voice` check flags passive voice and activity verbs for our own work; the `punct` and `gap` checks flag colons, semicolons and dashes and gaps written as absences; equations out of order are critical, with references through xr prefixes resolved and a section's opening pointer to its own result allowed; numbers in the conclusion found nowhere else are flagged; the `tone` and `prior` checks flag machine tone, a roadmap in the introduction and earlier work described as a fault), `scripts/reverse_outline.py` and `scripts/verify_refs.py`.
- Tests and fixtures under `tests/`.
- Claude Code plugin and marketplace manifests.
- Agent-level eval cases for `claude plugin eval` under `evals/` (five cases: invented numbers, audit without rewriting, limitations once, invented citations, title within the claim). First results, 2026-11-24: with the plugin 0.8, without 0.6; the audit case passes in both arms only with `--judge-model sonnet` (`evals/README.md`).
- README in English, Chinese, Korean and Japanese, with an author section (Gyuyoung Park, homepage, GitHub, ResearchGate).
- `tools/build_skill.py` builds `dist/complete-paper.skill` for the Claude app; a GitHub Actions workflow runs the tests on Linux (Python 3.10 and 3.14) and Windows (Python 3.9 and 3.14) and builds the package.
- Tests for the faults found on the first real manuscript, in an invented fixture (`tests/fixtures/realrun/`).
- Release tooling: `tools/version.py` (`bump` sets the version in `plugin.json` and `SKILL.md` and dates the changelog section; `check` compares them with a tag; `notes` prints a version's changelog section), `.github/workflows/release.yml` (a pushed tag `v<version>` is checked, tested, packaged and published as a GitHub release with `complete-paper.skill`), and `RELEASING.md`. The tests workflow checks that the two version files agree. The READMEs say how users update.
- `.gitattributes`: text files are stored with LF line ends on every system, so word counts and the packaged skill do not depend on the platform.

### Removed
- The authors and declarations parts, moved to `archive/parts/` and no longer installed. Author and declaration facts are still collected in the intake form and can be kept in the saved defaults; ground rule 9 (AI-use statement) now points to the submit part. The author's filled versions of both parts and their evidence file are kept in `archive/` unchanged.

### Changed
- The list of scripts moved from `SKILL.md` to `scripts/README.md`, which cuts about 1,400 tokens from every call of the skill. `SKILL.md` now says where to run the scripts: from the project folder, by their path in the skill's directory.
- The figures part says to copy `fig_style.py` and `schematic3d.py` beside the plotting scripts.
- The marketplace manifest carries the skill's one-line description.
- Author and copyright holder: Gyuyoung Park (LICENSE, SKILL.md metadata, plugin and marketplace manifests).
- The example manuscript in `examples/supplement/` has no colons or semicolons left in running text or captions, except the label of its contents line, and states its gap as a need; the counts that the cases and `suppmap.md` quote follow (613 words, 43 sentences).
- The test fixture `tests/fixtures/flawed/main.tex` uses an invented affiliation.
- The four READMEs open with what the skill does (a figure before and after, a paragraph before and after, part of an audit report), then how to install it and a first request to try. The edit-guard example moved to the Scripts section. The Chinese README uses full-width punctuation in its prose.

### Fixed
- `fig_lint.py` reported a legend laid on the axis frame (`borderaxespad=0`) as crossing the frame with matplotlib 3.11, where rounding puts its edge a fraction of a point outside. An edge within 0.5 pt of the frame now counts as on it.
- `prose_lint.py` reported wrong line numbers after the abstract and after every heading, because the headings it marks added lines. The marks now keep the line count.
- `audit.py` counted all of a letter without section headings (as in PRL) as its abstract, so the abstract looked too long and the running text had no words. The text after the abstract is now running text.
- `submit_check.py` treats a rooted path such as `/home/user/a.pdf` as absolute on Windows too, and prints relative paths with forward slashes on every system.
- From the first run on a real manuscript (audit and revise, 2026-11-24):
  - `audit_tex.py --checks xrefs`: a displayed equation counts as met where it stands, so equations cited by number only after their display are no longer reported out of order.
  - `audit_tex.py --checks tone`: a roadmap written with references ("Sections II-IV give ..., and Sec. V states ...") is found.
  - `audit_tex.py --checks gap`: "do not evaluate", "until it is evaluated" and "of unknown size" count as a gap written as an absence.
  - `audit_tex.py --checks limits`: any section other than the introduction, discussion, conclusion and the method sections counts as Results, whatever its name; "also requires low ...", "applies only to" and "comparisons are between models" are limitation cues.
  - `audit.py`: a main text and a supplement with their own reference lists are checked apart, so shared keys are no longer duplicates; tool names (Claude, Codex, ChatGPT and others) count as an AI-use statement.
  - `table_check.py`: tables inside REVTeX's `ruledtabular` have their rules drawn by the class.
  - `brief_check.py`: the `[unconfirmed]` marker is not counted in the length of RESULT.
- `audit_tex.py --checks numbers` ends the conclusion where a statement begins (data availability, acknowledgments, funding and the like) and skips DOIs, arXiv numbers and URLs, so that a run count or a DOI in the data statement is no longer reported as a number of the conclusion.
