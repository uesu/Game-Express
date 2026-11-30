# NTE and Endfield schedule research (draft, not activated)

This is guarded development work, not a production rollout. Both games remain disabled and
`codes_only`; their code readiness gate is also closed. The Feature 1/4 paths below have offline
coverage but are **not complete or release-ready**.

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

The opt-in development paths reuse the validated candidate readers and turn their `article_blocks`
into separate schedule items. Each complete listing is walked twice; the adapter reads at most
24 relevant details with concurrency 3 and returns unavailable rather than a partial result. NTE's
listing day is a year-inference hint and coarse provenance ordering key, not a publication or
milestone instant. Conflicting NTE timing notices from the same listing day are held rather than
ordered, including conflicts with retained same-day timing provenance; the last retained timing may
still be used, so conflicting notices require operator review before activation. A day-only NTE
completion notice without an explicit dated completion clock cannot establish a reopening time;
a properly timestamped official X/Reddit post or explicit dated clock is needed. Real-world runtime cost and completeness under
pagination drift or article-title changes have not been established.

Endfield named program and update notices can share the publisher's exact patch name. An unnamed
program instead has a stable air-time identity and is displayed as “Upcoming”; it is **not**
joined to a later named patch merely because their dates are close. Consequently its schedule card
may remain unfilled until a matching named announcement is found. Conflicting names or program
times require review. Regional maintenance windows must agree in UTC before a global window is used.
When a named notice says pre-download is already available but gives no clock, Feature 4 uses the
first observation, labels it observed, and persists it; it does not claim this was the opening time.

Banner extraction currently covers NTE explicitly labelled first-update S/A-class board lines with
matching A-class lists, and Endfield explicitly named first-update Chartered Headhunting rate-up
operators. It does not cover all phase-two boards, rerun families, multi-banner schedules, or
five-star rates, and intentionally leaves unproven fields TBA. Media is limited to the matching
announcement's available art and the existing verification/fallback rules. The code still requires
an end-to-end runner probe, realistic relay/fallback tests across these features, broader official
samples, and review before either game can be activated.

Devvit relay and legacy Reddit are already exercised for these games elsewhere in this branch;
that does not establish full schedule/maintenance coverage. The live fallback depends on official
account verification and availability. Current evidence does not justify predicting pre-loads,
claiming exact preload opening from an “already available” article, or inferring servers live
from the scheduled end. Completion continues to require the established confirmed live signal.
No state reset, production workflow, Discord send, or activation was performed for this research.
