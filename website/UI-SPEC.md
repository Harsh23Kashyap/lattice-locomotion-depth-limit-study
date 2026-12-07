# UI spec: depth-limited mobility test, cube locomotion

## Audience and job

Readers who know modular robots or planning (first of all Zachary Butler) and want three answers fast: what the 2007 paper set out to do, how close a fresh reimplementation came to its Table I, and what happened when the depth limit on the connecting-cycle test was removed. The page lets a visitor pick one seed pair, read both run records side by side, and export that pair as a file a bundled checker accepts.

## Direction

- Product: a study page for one question about a lattice robot, with one tool for inspecting the saved runs.
- Character: patient, exact, mechanical.
- World: a lattice robot of cube modules resting on flat ground, drawn the way a robotics lab sketches a run, in graphite on pale grey, with one module lit amber.
- Moment: the cube-stack chart. Each of the 13 paired differences in time steps is a stack of unit cubes standing on a ground line (control slower) or hanging below it (control faster).
- Signature: unit-cube stacks. One cube means one time step, everywhere it appears: the chart and the case comparison.

## Type pairing

Futura headings and labels (weight 500, sentence case, no tracking), Charter text, Menlo figures with tabular numbers. Futura's square geometry echoes the cube modules; Charter reads well at 200 and 250 percent; Menlo keeps run values aligned in columns. All three are system faces on macOS, with fallbacks (Avenir Next, Century Gothic; Georgia; ui-monospace), so the site downloads no fonts.

Scale (ratio 1.25, base 1.0625rem): 0.85, 1.0625, 1.33, 1.66, 2.07 rem; h1 uses clamp(1.66rem, 4vw, 2.6rem). Line height 1.55 for text, 1.2 for headings. Weights 400 and 500 only.

## Palette and contrast

One graphite ramp with a cool tint, three text roles, one amber accent. Values and every declared pair are in palette.json; `python3 -m prt contrast palette.json` checks them.

| Role | Light | Dark |
|---|---|---|
| Page | #f3f4f5 | #121416 |
| Raised surface | #ffffff | #1b1e21 |
| Text primary | #1a1d21 | #eceef0 |
| Text secondary | #454c55 | #b9bfc6 |
| Text muted | #59616b | #9aa2ab |
| Hairline | #c9ced4 | #3a4047 |
| Accent fill (amber module, primary button) | #f59f00 | #f59f00 |
| Accent ink (accent used as text or a line) | #8a5200 | #f7b544 |
| Neutral cube | #6b737c | #8c949d |

Text on the amber button is primary dark text (#1a1d21). Amber fill on white is only 2.13 to 1, so in the light theme every amber cube and marker carries a 1.5px outline in accent ink (6.39 to 1 on white); the dark theme needs none (7.85 to 1). The accent appears in three places only: the selected seed's cube stack, the primary button, and the selected row marker.

## Spacing

4px grid. Steps: 4, 8, 12, 16, 24, 32, 48, 64. Section gap 48 (64 on wide screens); inside a section 16; inside a card 12. Card padding 20, control radius 8, card radius 12.

## Layout archetype

Ground-line split. First screen: left column holds the question, the finding with its denominator, the control result, the saved example (seed 100) and one action; right column holds the cube-stack chart. Below: the paper, the reproduction of Table I, the extension at side 5 and side 7, the application, then disclosures for methods and limits, evidence, sources and licenses. At 40rem and under, and at enlarged text, everything stacks in reading order and the chart comes after the action.

## Signature visualisation

The cube-stack chart: x is the seed (100 to 112), y is the paired difference in time steps, control minus unbounded. Each step of difference is one square cube. A grey band marks the 95 percent interval, dashed lines mark the precision floor, and the selected seed's stack is amber. It is drawn in SVG from data.json, has a text summary and a data table, and plays seed by seed when the visitor presses Play.

## Control states

Buttons: default, hover (surface step), focus (3px ring in text color, 2px offset), pressed (translateY 1px), disabled (muted text, no fill). Case list: options with aria-pressed; the selected case carries an amber square marker and bold-free emphasis by surface step. Select (side switch): native select. Disclosures: native details and summary.

## Motion

Only the user-started playback: one seed every 700 ms, 13 steps, then it stops; Pause stops it, a hidden tab pauses it. Under reduced motion the Play button is hidden and every stack is drawn at once. Hover and press transitions on color and transform only, 120 ms ease-out. No entrance animation.

## Copy tone

Plain and specific, numbers with denominators, the paper's names for things (connecting cycle, SlidingCube, time step). Headings name their own setting (cube side, seed range). No exclamation marks, no trailing periods on labels, no hype.

## References used

1. Fitch and Butler 2007, Table I: the reproduction table keeps the paper's columns (total actuations, time steps, average parallel actuations) so the two rows can be read across.
2. Unslop signs (Damir Sokolovsky, CC BY 4.0): quiet chrome, one accent used in three places, sentence-case labels, one main chart with the accent only on the selected stack.
3. The /ui skill's type scale (1.25 ratio) and spacing scale: the sizes and the 4px steps above.
4. The site starter's base.css: pair lists and stack grids that collapse to one column at 200 and 250 percent text, which set the case comparison as a pair list rather than a wide table.
