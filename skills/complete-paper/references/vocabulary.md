# Vocabulary: the verbs that papers use, and the words they seldom use

Read this when you write or polish text and are looking for the usual word, or when you need to explain why a word was flagged. The rule is in first principle 1 of `SKILL.md` and in Step 4 of `parts/prose.md`.

## What was counted (2026-12-28)

- **Abstracts**: 3747 abstracts from arXiv (cond-mat.mes-hall, cond-mat.mtrl-sci, physics.app-ph), submitted 2014 to 2021, before chatbots came into use.
- **Full texts**: 93 articles drawn at random from the same set, 404,180 words of running text, without equations, captions, tables and references.

The first number after a word is the share of the 93 articles that use it in any verb form (-s, -ed, -ing), the second the share of the abstracts. The counts match strings, so they include other senses of a word. "Present" is counted only where it is a verb. They describe physics and materials science. For another field, look at recent articles of the venue.

## Verbs by function

Use these first. They are the ones a reader does not notice.

| What the sentence does | Verbs (% of articles / % of abstracts) |
|---|---|
| Says what the paper does | show (99/41), demonstrate (76/26), present (70/14), introduce (67/6), propose (55/15), report (54/15), develop (51/10) |
| Sets up a model | consider (88/9), define (82/4), assume (74/2), derive (55/6), denote (49/0), neglect (39/1) |
| Says how it was done | use (99/46), compare (86/11), calculate (77/8), apply (74/13), perform (63/8), measure (63/9), fit (52/2), solve (51/2), simulate (26/3) |
| Reports a finding | show (99/41), obtain (95/12), find (91/26), observe (85/17), determine (83/9), exhibit (60/12), reveal (44/11) |
| Reports a trend or a relation | correspond to (95/6), increase (87/13), depend on (75/7), decrease (71/5), reduce (70/7), remain (59/5), vary (54/5), reach (43/3), be proportional to (39/1) |
| Compares | agree with, be in agreement with (70/6), be consistent with (31/3), reproduce (29/2) |
| Gives a cause | due to (89/17), lead to (81/11), result in (66/7), originate from (42/2), result from (35/2), arise from (32/2), attribute to (26/3) |
| Says what it means | indicate (68/7), suggest (60/8), explain (49/4), confirm (44/5), imply (43/1) |
| Closes | provide (82/18), allow (71/12), conclude (38/2), enable (31/8), establish (28/5) |

- **95% of the abstracts have at least one of** show, demonstrate, find, observe, report, obtain, reveal, present, propose, introduce, develop, predict, derive, determine, identify, establish. An abstract without any of them does not say what the paper reports.
- After "we", the most frequent verbs in the articles are find, show, consider, use, obtain, assume, discuss, note, observe, present. In the abstracts they are show, demonstrate, find, report, present.
- **Investigate, study and examine** are common too (57, 58 and 24% of articles). Ground rule 11 keeps them out of the sentence that announces the result, because they withhold it. They are fine in a purpose: "To investigate the role of damping, we vary ...".
- The verb still has to fit the evidence (table in `parts/abstract.md`; Step 4 of `parts/results.md`). A frequent verb in a sentence that reports nothing is no gain.

## Words that papers seldom use

`python scripts/prose_lint.py main.tex --only uncommon` lists them. A hit is a word to look at. "Fingerprint" and "recipe" also have technical uses.

| Word | % of articles | Usual wording |
|---|---|---|
| must | 45, about one use per article (1% of abstracts) | Keep it for a condition that has to hold ("the wave function must vanish at the boundary"). Otherwise "requires", "is required", "needs to" |
| falls, for a trend | 1 | decreases |
| rises, climbs | 3 | increases |
| shrinks, plummets | 3 | decreases |
| price, costly, at the cost of | 10 | name the quantity: "requires a larger current", "increases the threshold". "Computational cost" is a usual term |
| trick, recipe, knob, lever, ingredient, fingerprint, hallmark, at the heart of | 37 together, each below 12 | method, procedure, parameter, condition, signature |
| big, huge, tiny, really, hardly, barely | 29 together | large, small, or the number |
| tells us, say that, ask whether | 9 | shows, states; a question becomes a statement |
| lives in, sits at | 2 | is, lies, is located |
| settles, decides | 8 | determines, is determined by |
| blurs, washes out, kills, hides | 3 | broadens, suppresses, masks |
| it turns out, boils down to | 12 | "we find that" |
| ought to, shall | 11 | should, will, or the present tense |

Published papers have 0.7 such words per 1000 words of text, and 6% of the abstracts have one. A single one is no fault. Many in one section give the text a voice that no paper has.

Common connectives, for comparison: however (91% of articles), while (90), since (82), thus (80), therefore (77), because (66), furthermore (58), hence (51), in addition (48), moreover (45), in contrast (42), whereas (31). One "furthermore" is ordinary. A paragraph that starts every sentence with such a word is not (`parts/prose.md`, Step 5).

## Sections and headings

- The section titles that recur in the 93 articles are Introduction, Methods, Model, Experimental details, Results, Results and Discussion, Discussion, Conclusion or Conclusions, Summary, Acknowledgments and Appendix. The other sections are named after their subject.
- **None of the 308 subsection headings was a sentence**, and of the 461 section headings one was, a question. They are noun phrases such as "Effect of disorder on surface states" and "Relaxation mechanisms". Some journals, among them several in the life sciences, print findings as headings. Follow the venue.

## Limits

- 93 articles are a small sample. A share of a few percent rests on a handful of papers, and the shares in the second table are only good for telling rare from common.
- arXiv versions differ from the published ones, and three categories do not cover physics.
- That a word is common does not make it clear, and nothing here shows that common words make a paper easier to read. That familiar wording costs a reader less effort is this skill's premise.
