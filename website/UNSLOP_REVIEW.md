# Unslop review

Method: unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens looked at as images: desktop-home.png (1440 wide, full page), then phone-text-250.png and tablet-text-200.png cropped into one view. 3 screenshots opened.

## Direction

- Product: an independent check of one GraphMend rewrite rule on 12 small generated programs.
- Character: exact, patient, a little dry.
- World: a compiler trace listing, a forward pass split into captured graphs at each break.
- Moment: the break rail on the first screen and in the bench.
- Signature: the break rail (moss segments for graphs, notched cuts for breaks), used only where break counts are shown.

## Audit, first QA pass (signs found)

- Copy: rail captions read "1 graphs, 1 breaks" (wrong plural). Fixed: singular and plural from the count, also in the rail aria-label.
- Components: the one chart was drawn at a fixed 330 px per column with a dashed "off" outline under every solid "on" bar, so most rows looked hatched and the chart was smaller than the bench, breaking the chart hierarchy. Fixed: the chart fills the section width (min 36rem, scrolls in a named region on narrow screens), the solid bar is breaks left with GraphMend on, a dashed outline after it shows only the breaks removed, a dot marks 0 left. Caption rewritten to say so.
- Layout: the compare picker and table pushed the page sideways on phone and at 200% and 250% text (QA overflow). Fixed: the select fills its column and the table sits in a focusable scroll region.
- Details: the hidden loading status still took a narrow box at enlarged text. Fixed: the status is hidden once data loads.
- Motion: layout shift when results appear (Lighthouse CLS 0.19 mobile, 0.14 desktop). Fixed: main holds the viewport height while loading.

## Signs checked and not present

- No gradients, glows, coloured shadows or blobs; one neutral ramp, three text roles, one accent (moss) on captured graphs, the selection and the primary action.
- No emoji, no icons; no uppercase tracked labels; weights 400 and 500; no italic.
- No exclamation marks, hype words or unverified claims; labels and buttons without trailing periods.
- One primary action on the first screen (Open the program bench).
- Hover is a colour step only, inside a hover media query; one finite, user-started step-through, hidden under reduced motion.
- Template check: the rail, the source listings and the condition names belong to this study only.

## Remaining

- The program list is 12 rows tall beside the bench on desktop; it could become a two-column grid. Left as is to keep one reading order.
- No spoken screen-reader session was run.

## QA record

First full QA: 34 passed, 7 failed (report in qa/history/). After fixes: 40 passed, 1 failed (comparison table squeezed at 250%), then 41 passed, 0 failed. After the unslop fixes the full QA was rerun once: 41 passed, 0 failed.
