# Unslop review

Checklist: Unslop signs list (references/signs.md) by Damir Sokolovsky, CC BY 4.0, commit 620163e. Credited in THIRD_PARTY_NOTICES.md.

Screenshots opened as images, 3 of 3 allowed: qa/screenshots/desktop-home.png, qa/screenshots/tablet-text-200.png, qa/screenshots/phone-text-250.png, all from the passing QA run of 2026-12-05.

## Signs checked, by group

- Surfaces and color: one neutral page and one white surface with hairlines; no gradients, glows or blobs. The amber accent marks the primary action, the brand mark, the selected seed and the selected cube stack only. No sign found.
- Type: headings at weight 500 in sentence case; no tracked uppercase labels; figures in Menlo with tabular numerals; signed differences use one format (+6, -2). No sign found.
- Icons: none used; the selected seed carries a small flat amber square. No sign found.
- Spacing: layout gaps and card padding use 8, 12, 16, 20, 24, 32 and 48px. Two small paddings sit off the 4px scale (6px in the arm-card rows, 10px on nav links); left as they are because a third QA run is outside this stage. Seed buttons share one height and gap.
- Copy: no greeting, exclamation marks or hype words; every change carries its reference (depth-limited minus unbounded). No sign found.
- Components: one chart with one neutral series and one highlight; the two arm cards in the inspector are equal because they compare the same fields for the two arms of one pair. No sign found.
- Landing and hero: asymmetric split, question and finding on the left, the measured chart on the right, one primary action. No sign found.
- Motion: playback is user-started, finite and stops on hidden tabs; hover changes color, press moves 1px. No sign found.
- Template look: the visual comes from the research object (unit cubes on a ground line, one cube per time step). No sign found.

## Fixed in this stage

The first QA report (generated 2026-12-02, kept as qa/history/qa-report-2026-12-05T09-55-20-499Z.json, 36 passed, 3 failed) flagged layout at enlarged text, not Unslop signs:

- 250% text on the phone: the side picker overflowed because the select kept its option text width; the select now shrinks and wraps. A heading that began with the single long word "Reproduction:" overflowed the column; it now reads "The paper's Table I against our rebuild, cube sides 5 and 10".
- 200% and 250% text: the loaded-status line was clipped to 1px and read as a squeezed column; it is now removed from layout after load. Label and value rows in the arm cards now wrap onto two lines instead of squeezing the value.

Second QA run: 39 passed, 0 failed.

## Limits of this review

The two enlarged-text screenshots are 14857 and 34528 pixels tall, so at the size they open they show layout and order but not legible text. Their readability rests on the QA checks (no horizontal overflow, no text squeezed under 4 characters wide) rather than on reading them by eye. No spoken screen-reader session and no usability study with people were run.
