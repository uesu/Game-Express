# NTE and Endfield schedule research (draft, not activated)

These findings support parser work, not a production rollout. Both games remain disabled and
`codes_only`; their code readiness gate is also closed. Feature 1/4 collection, version association,
banner support, end-to-end routing, and release readiness are **not complete**.

## Official examples

- [NTE 1.5 announcement](https://x.com/NTE_GL/status/2113193643674681498) says the Preview
  Special Program **airs October 28, 2026, at 19:30 (UTC+8)** and explicitly calls it 1.5.
  [Steam](https://store.steampowered.com/news/app/4508340/view/677387230220653924) repeats it.
- [NTE 1.5 patch notes](https://nte.perfectworld.com/en/article/news/gamenews/20261109/264948.html)
  specify maintenance November 11, 06:00–11:00 UTC+8, and Annulith ×300 maintenance compensation.
  The 05:30 Pink Paws interruption is not the game maintenance start. The same notes name Elyms
  and Shinku boards and Mint, Edgar and Adler, but do not state a pre-download for this update.
- [Endfield 1.7 update notice](https://endfield.gryphline.com/en-us/news/3835) says pre-download
  is already available without giving its start time. Asia maintenance is November 25,
  06:00–12:00 UTC+8; Americas/Europe is November 24, 17:00–23:00 UTC−5 (the same interval).
  The 05:30 mobile pre-download time is an end, not a start. The notice names the patch but does
  **not** identify a numeric version.
- [Endfield program announcement](https://x.com/AKEndfield/status/2122162758519025850) describes a
  “New Version & 2.0 Reveal Special Program”. The number 2.0 is a future reveal, not proof that
  the upcoming unnamed update is 2.0. [An earlier example](https://x.com/AKEndfield/status/2106685764671275410)
  uses a bracketed patch name and no numeric version. Do not infer either number from a guess.

## Remaining integration work and limits

Existing official-news candidate readers return article text in `article_blocks`, not `Item.text`;
NTE listings provide a day but not a trusted publication timestamp. They are not yet wired into
Feature 1/4. A future integration must preserve source validation, use a bounded collection window,
and not treat an article day as a precise publication time. Endfield needs a defensible version
identity/association strategy for named updates and multi-version programs. Banners need dedicated,
source-verified S/A-class and operator parsing; the generic 5★/4★ parser is not sufficient.

Devvit relay and legacy Reddit are already exercised for these games elsewhere in this branch;
that does not establish full schedule/maintenance coverage. The live fallback depends on official
account verification and availability. Current evidence does not justify predicting pre-loads,
claiming exact preload opening from an “already available” article, or inferring servers live
from the scheduled end. Completion continues to require the established confirmed live signal.
No state reset, production workflow, Discord send, or activation was performed for this research.
