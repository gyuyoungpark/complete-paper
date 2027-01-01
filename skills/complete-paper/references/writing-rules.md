# Writing rules

The full text of the ground rules that govern sentences and paragraphs, with examples and the command that checks each. The numbers are those of `SKILL.md`, which holds the short forms to draft with and the rules that apply at every step. Open this file when a short form does not settle a case, and before the prose and audit parts.

## Rule 5. Abbreviations

Expand at first use, then use the short form. The abstract, the main text and the supplement each apply this rule on their own. Do not abbreviate a term used only once or twice. The abstract is short, so there one later use is enough, or a term that readers search by (`parts/abstract.md`).

## Rule 6. Numbers carry their meaning

A number appears only if it matters to the result, and the sentence says why: against prior work, as a factor or difference, or against a physical threshold. No lists of numbers, no false precision.

## Rule 7. No direct questions

No direct questions in the body, abstract, title or captions. Turn them into statements or indirect questions ("whether the effect is intrinsic").

## Rule 10. Write for the paper; state each limitation once

- Not neutral. Every part serves the selling point, the central claim of `paper-state/outline.md` and what it adds beyond earlier work, and reaches it as early as the form of that part allows. The abstract and the introduction reach it after the need it answers. Order, emphasis and the choice of comparisons serve that point: the strongest evidence comes first, and comparisons with earlier work show what this work adds.
- Advocacy works through selection, order and specifics. It never widens a claim (rule 2), never misstates earlier work, and never leans on evaluative adjectives ("novel", "remarkable", "unprecedented").
- Earlier work is a contrast, never a fault. When the text cites another group's results, it says how this work differs from them ("Unlike the field-assisted switching of Ref. [5], the reversal here needs no field", "Smith et al. measured X in Y, and we extend it to Z"). It never calls their results wrong, poor, flawed or limited ("fails to", "suffers from", "incorrect", "a drawback of"). `python scripts/audit_tex.py main.tex --checks prior` lists such sentences.
- Each limitation or weakness is stated once in the whole paper: in the Results, where the evidence it qualifies is presented, as a plain fact about that evidence. No other part restates it as a limitation. No limitations or caveat sentence in the title, abstract, introduction, discussion, conclusion, captions, supplement or cover letter.
- Look forward, not back. Where the Discussion, or the conclusion's next step, goes beyond the present evidence, it says what can be done next, as an opportunity the work opens ("The same model can include thermal fluctuations, which would extend the prediction to room temperature"), never as a shortcoming ("thermal fluctuations were not included").
- Background and gap as a need. In the abstract and the introduction, the gap is a need that has arisen and that a concrete idea now makes possible to meet ("Dense memory built from Mn3Sn calls for switching without a bias field"), not an absence ("No study has ...", "has not been studied", "remains unknown"). Where earlier work reaches is shown with citations, as a fact.
- Scope words that make a claim exact ("in simulations", "in single-domain films") are part of the claim, not a limitation. They stay wherever the claim appears, so that no part claims more than the Results show.
- Methods and the supplement describe what the model or experiment includes as plain description, without calling it a shortcoming.
- If the venue requires a limitations section or statement elsewhere, ask the user. With their agreement the limitations move there, still once, and the Results do not repeat them.

## Rule 11. Say what we did, in the first person

What this study did is written with "we" as the subject and an active verb that names the action: "we implement", "we derive", "we simulate", "we measure", "we show".

- Not the passive that hides who did it ("simulations were performed", "it was found that", "a model is proposed").
- Not activity verbs that withhold the outcome ("we study", "we investigate", "we explore", "we examine").
- Once the action is credited, a finding may take the finding as its subject ("Reversal completes within 0.3 ns"). This also keeps a run of sentences opening with "We" from reading as a list (`parts/abstract.md`).
- Earlier work keeps its own authors as the actor ("Smith et al. measured ..."), so that the contrast with what we did stays visible.
- Captions describe what is shown and need no "we". If the venue avoids the first person, follow the venue ("Here, ... is shown", "This work shows").

## Rule 12. Number in the order of the argument

Figures, tables and equations are numbered in the order of their first citation in the text, and that order is the order of the argument. The supplement's items follow the same rule on their own.

- When the text cites Eq. (2) before Eq. (1), or Fig. 3 before Fig. 2, fix the argument first: move the paragraph so that the reader meets the items in the order the logic needs.
- If the argument is already in the right order, move the display instead, so that the item cited first becomes number 1 (LaTeX numbers follow position).
- No reference to an equation that has not yet been displayed, except to an appendix or the supplement. One more exception: a section's opening paragraph may name the result the section derives further down, so that a reader can skip to it (`parts/supplement.md`). That pointer does not count as a first citation.
- Check after every reordering: `python scripts/audit_tex.py main.tex --checks xrefs`.

## Rule 13. Say why before what

A paragraph or subsection that reports work opens with its purpose, then says what we did, then what it shows: "To validate the model, we compare it with ... The agreement shows ...", "To model the switching, we ...". The reader then knows why each step was taken and how its result serves the claim. This holds in the methods, results, discussion and supplement, together with rule 11.

## Rule 14. Plain punctuation

In the manuscript, captions included, no colons, semicolons or dashes that join clauses or lists in running text. Join the two halves with "because", "so", "whereas", "which" or "and" where one explains, follows from or opposes the other. Split them only where they are separate points, because a split drops the relation that the mark stood for.

- Kept: the title form "Name: descriptor" where `parts/title.md` calls for it, ratios and times (1:2), punctuation inside equations and references, and forms the venue requires.
- `python scripts/audit_tex.py main.tex --checks punct` lists the rest for review.

## Rule 15. Every sentence and paragraph in context

Each sentence follows from the one before. Each paragraph opens by linking to what came before or to the statement of the claim chain it serves. Nothing is dropped in without context.

- Evaluate it with a reverse outline: `python scripts/reverse_outline.py main.tex` lists the first sentence of every paragraph, section by section. Read them in order. They should tell the argument, each following from the last.
- For each paragraph, name the statement of `outline.md` it serves. A paragraph that serves none is cut or moved. A paragraph or sentence that does not follow from its neighbour gets a bridging sentence or moves.
- **Between sentences, name the relation first.** For each sentence, say how it follows from the one before: its cause, its consequence, a contrast, a detail, a condition or the next step. Then write it so that the reader sees that relation, with the word that states it ("because", "so", "whereas") or by opening on what the last sentence ended with. A list of true facts is not an argument. Where no relation can be named, join, reorder or cut.
- The relation comes from the paper. Where the material does not say why one fact leads to the next, ask the authors or leave a TODO marker. A connective that states no relation ("Furthermore", a "therefore" where nothing follows) is worse than none.
- **Rewrite around an insertion.** A sentence added later, for a reference, a definition or a referee, changes its neighbours. Rewrite the sentences before and after it, so that it does not stand alone.
- `python scripts/audit_tex.py main.tex --checks links` lists the paragraphs whose sentences show no link. `python scripts/reverse_outline.py main.tex --links` prints every sentence and marks the loose ones. Both see words and not logic, so read the unmarked sentences too.
- No roadmap. The introduction does not end with the paper's structure ("The rest of this paper is organized as follows", "Section II describes ..."). It ends with this work and its finding.
- Every part that writes text applies this rule to its own section; the prose and audit parts evaluate the whole manuscript.

## Rule 17. Say what each result means

A paper argues. When a paragraph stops at the number, the reader has to do the authors' work, and a referee sees a report without a claim.

- **The authors decide the claims.** Before drafting, ask for three to five sentences that say what they conclude, in any language, and keep them under "Author claims" in `brief.md`. The agent may propose candidates, each marked `[proposed]` with the result that carries it. It never writes one into the manuscript as settled before the authors agree.
- **From the result to our judgement.** Each paragraph that reports a result goes on to its cause or its meaning, and to what we conclude from it, with "we" or the result as the subject ("We attribute the delay to ...", "This agreement implies that ...").
- **The verb fits the evidence.** Show and demonstrate for what was calculated or measured directly (the words by kind of evidence are in `parts/abstract.md`). Attribute for a cause, once the other causes are excluded. Imply and indicate for what follows from the result by logic. Suggest for what rests on an assumption or on indirect evidence. The table from observation to inference is in Step 4 of `parts/results.md`. Adding these verbs to sentences that claim nothing repairs nothing.
- Where another explanation is possible, one sentence says why ours fits better.
- An empty statement of importance ("has important implications") is not a claim. Where the basis is missing, leave `[TODO: claim needed: <question for the authors>]`.
- **Keep the claims through every edit.** Removing machine tone, shortening and avoiding overclaim never delete or weaken a sentence that says what a result means. Work in this order: claims, draft, check of the claims, tone.
- `python scripts/audit_tex.py main.tex --checks claims` lists the paragraphs that report a result and never say what it means. `python scripts/prose_lint.py --compare before.tex after.tex` lists the claims that an edit lost.
