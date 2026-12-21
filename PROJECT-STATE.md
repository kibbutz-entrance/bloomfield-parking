# Parking project — current state

- Canonical repository: kibbutz-entrance/bloomfield-parking, branch main, public.
- Public URL: https://kibbutz-entrance.github.io/bloomfield-parking/
- User explicitly approved public website and public code on 2026-11-02. The earlier approval block was resolved; no publication approval remains pending. GitHub sudo/email authentication was completed through secure browserAuth; do not record credentials or codes.
- Existing Claude design reused. כנראה is beside the status, and the thin באזור label is removed. Preserve this design.
- Previous implementation: six official feeds across sportpalace.co.il, football.org.il, maccabi-tlv.co.il and sportlv.co.il. Required feeds: stadium_sports, stadium_culture, maccabi, city. IFA works locally but returns 403 from GitHub runners; it remains supplementary with original cache age and errors exposed. Do not treat cached IFA records as freshly checked.
- Backend: GitHub Actions refreshes and deploys at minutes 13 and 43 of every hour, plus pushes and manual runs. Publication gate PAGES_ENABLED was removed after approval. GitHub Pages uses Actions and HTTPS.
- Reliability: no synthetic fallback fixtures or invented kickoff times. Date/time/venue/cancellation disagreement stays uncertain; missing home venue stays uncertain. This old green rule was replaced in the 2026-11-03 audit below. Parking is an estimate based on published events, not space occupancy or an official traffic closure.
- Validation: 17 Python tests and 17 Node tests passed locally and on GitHub. Production run 41530238351 completed build and deploy successfully. Fresh core data was pulled at 2026-11-02T21:38:59+00:00. Public HTML and games.json were checked. Nov 6 14:00 agrees among stadium, city and Maccabi.
- No paid subscriptions, API keys or account upgrades were introduced. No outstanding blockers. Future work should inspect the current source and current Actions run rather than reconstruct from old snapshots.

## Scope confirmed and event-source research — 2026-11-02

- User confirmed parking target: Kibbutz Galuyot 21, Tel Aviv. Parking pressure may extend from Bloomfield and nearby large events.
- Default language changed to Hebrew for new visitors regardless of browser locale; an explicitly saved English preference is preserved. Commit 53f0da488d4c0d9a28f01918ebdd7b80648a586b.
- New candidate sources researched but NOT integrated: Gagarin, Kibbutz Galuyot 13 (https://gagarin.co.il/events/; Nov 7 Anime & K-POP festival 18:00); Haoman 17, Abarbanel 88 (https://www.haoman17.com/events; Nov 6, 13, 20); Duplex, HaShah 10 (https://duplexclub.co.il/; Nov 5 at 23:00 and Nov 6 at 23:59).
- Candidate priority is based on proximity and published event activity, not measured attendance or observed parking impact. Add per-venue congestion estimates rather than reusing football windows. Deduplicate simultaneous multi-room parties at the same venue.
- Current automatic coverage still filters Bloomfield. Do not claim comprehensive coverage of all nearby events or that parking predictions are verified facts. Accurate claim: published events from official sources, cross-checked where multiple sources exist, with estimated parking impact and explicit freshness/uncertainty.

## Current architecture — 2026-11-03 audit

- User explicitly requested implementation and publication of a useful probability-based decision engine, plus a senior-level backend audit. No further approval required.
- Seven feeds / five independent publishers, including Haoman 17. Gagarin and Duplex are still NOT integrated (HTTP 403 in the audit environment).
- Empty days can be probable-green for up to one year when >=2 independent stadium schedule publishers are fresh (2 hours), including stadium operator or city. Missing supplemental feeds lower certainty without blanket gray. Dates >14 days carry a provisional warning.
- Current observations supersede failed-source caches within a three-day rescheduling cluster. Current disagreements stay tentative; unique old events remain warnings. Each event exposes evidence, independent publisher count and verification category in games.json.
- Haoman structured blog feed: explicit full body date only, optional published Doors time, per-venue estimated window -60/+360 minutes. Undated posts are excluded and source marked partial; partial feeds can confirm parsed events but cannot prove absence. All pagination is followed and validated with a hard limit; publication order is never assumed to be event order.
- Confirmed congestion remains red if another event is tentative, with warning; gray is reserved for actual planned/contradictory/stale events or inadequate independent fresh coverage.
- No measured parking occupancy or calibrated probability. Preserve original UI design, Hebrew default, inline כנראה and subtle calendar pulse.
- Local validation: 31 Python + 24 Node tests passed; a live pull returned 21 upcoming records including 3 Haoman dates. Production run 41617096002 succeeded (build, tests, pull, commit, Pages deploy). Live JSON at 2026-11-03T10:11:04Z: 4 full feeds, Haoman partial (73 undated historical posts excluded), 2 IFA feeds error403 with original 2026-11-02 success times. Nov6 match corroborated by stadium, city and Maccabi (3 publishers). Browser verified green Feb1 with provisional note, and Nov6 red with separate11:00–16:30 and22:55–24:00 windows; screenshot saved. Follow-up UI labels cached events stale in upcoming rows too.

## User scope correction — Haoman removed

User explicitly requested removing all Haoman 17 parties (star symbols in titles), because their parking impact is unproven. Source, records and cache removed; frontend filters retired events out of old offline snapshots. Current scope: six feeds / four publishers focused on Bloomfield. Do not reintroduce Haoman in future research or automated updates without a new user request. Earlier Haoman notes above are historical.

## WhatsApp sharing

Added a blue P parking icon (parking-logo.png), favicon/Apple touch icon and static Hebrew Open Graph metadata for WhatsApp previews. Workflow must copy the PNG to dist. WhatsApp may cache previously shared previews; metadata is served in the initial HTML without JavaScript.



## Deployment recovery — 2026-11-04

- Run 41740864877 passed 24 Python/24 Node tests and collected 18 events (four healthy core feeds), then GitHub rejected the data push with Internal Server Error. Publication was skipped because saving the backup was on the critical path. Run 41765912771 subsequently recovered.
- Publication now builds and validates the actual dist package before deploying. A source snapshot artifact is retained for seven days. Repository persistence is a separate job AFTER successful deployment; its failures remain visible without undoing deployment.
- Persistence uses bounded retries, checks the remote after ambiguous pushes, and skips safely if main has advanced. No force-push/rebase of stale generated data. The deploy job fetches main with bounded retries and skips superseded revisions before starting Pages deployment. Workflow runs remain serialized.
- Least privilege: read-only build, Pages permissions only in deploy, contents write only in persistence. Freshness remains two hours; source outages still publish honest health and original evidence ages.
- Local validation: 31 Python + 31 Node tests, including seven local-bare-repository persistence failure/race tests and seven generated-package checks. Production verification is recorded in the delivery conversation.
- The cron remains minutes 13 and 43. GitHub scheduling is best effort; this change does not guarantee a 30-minute execution interval or cure upstream IFA HTTP 403. No external scheduler or paid service added.

- Independent post-deploy verification fetches public games.json and compares it with the exact run snapshot, then checks both HTML pages and sharing/icon assets, with bounded CDN propagation retries.

## Scheduler-gap repair — 2026-11-07

- Observed successful scheduled runs at 02:21, 09:14 and 15:54 UTC, despite the requested half-hour cron. The latest snapshot was healthy but over two hours old at the user report, making every date unknown/tentative. No parser or deployment failure was found in those runs.
- Keep two-hour freshness indicators, but permit successful schedule evidence up to 24 hours old for qualified estimates, with an explicit Hebrew/English delayed-update warning. Original source timestamps remain unchanged. Failed sources, conflicts, missing times, independent-publisher quorum and maximum coverage limits remain enforced; older-than-24h evidence is not usable. Calendar exports still require two-hour freshness.
- UI re-renders when the delay flag changes, and versions the data script to avoid old browser caches. Both index and share pages are generated from the same source.
- Regression checks cover observed 3/7/12/23-hour scheduling gaps, exact 24-hour expiry, known matches, conflicts and actual source failures. GitHub cron remains best effort; this patch does not guarantee its execution frequency.

## User-directed simplification — 2026-11-07 (supersedes age-expiry rules above)

- User explicitly wants a simple probable estimate from known schedules, not blanket uncertainty due to a timer. No external scheduler or service added.
- Source success timestamps no longer expire usable published evidence. Known timed fixtures remain probable congestion; empty dates retain an estimate with two independent complete calendars within coverage. Freshness is disclosed separately with a short delay note. Contradictions and missing event details remain tentative; never-fetched sources and partial parses cannot prove absence.
- Backend persists last_success_status through repeated fetch errors so cached complete calendars remain usable without upgrading partial ones. Calendar export and upcoming rows use schedule evidence rather than a two-hour expiry. Source timestamps remain honest.
- Node regressions cover delayed schedules, cached full versus partial coverage, conflicts and missing evidence; Python regressions cover repeated failures preserving completeness and first-fetch failure.

## Weekly source review — 2026-11-08

- Inspected current main, latest successful workflow 42439591898 and runtime rules. Preserve the Nov7 user-directed no-age-expiry policy; no parking thresholds were changed.
- Added a durable reviewed-input file data/nearby-advisories.json with13 dated notices:8 venue programs (5 Duplex dates,3 protected Gagarin calendar spans) and5 explicit overnight Pinhas Lavon roadwork windows. Every item carries primary URLs, original reviewed timestamp, location and unmeasured parking impact. Loader does not refresh review timestamps; expired items drop out on normal builds.
- Notices remain separate from games/source health: no extra independence votes, red/gray days or calendar export based on speculative nearby impact. A collapsed note on relevant days and separate collapsed list reuse existing UI styles. Multi-room party duplicates are collapsed by selecting one venue program per date.
- Duplex Nov12 lists23:55 and23:59 in the same official page, so no exact time was selected. Nov20 homepage points to an event detail datedJan22; excluded pending clarification. Gagarin protected details were not accessed; only publicly listed dates/titles are retained. Haoman remains excluded.
- Municipal source: https://www.tel-aviv.gov.il/Residents/Transportation/Pages/ClosedRoads.aspx and https://www.tel-aviv.gov.il/Transparency/Pages/Share.aspx (publishedNov5). Works19:00–05:00 onNov8–12 onPinhasLavon fromZviFreigerzon toKibbutzGaluyot. No confirmed parking closure at target.
- Local regression validation:40 Python and45 Node checks pass, including retention across upstream outages, exact overnight spans, unknown/conflicting times, official-host validation and no change to parking verdicts. Local headless Chromium was blocked by the socket sandbox; live Cloud Chrome verification succeeded after publication: Nov13 remains probable-green with expandable Gagarin/Duplex/early-morning works notes; Nov28 remains probable-busy16:00–21:30; Nov8 shows19:00–24:00 access work with explicit unmeasured-impact text. Run42454533382 completed successfully, including independent public CDN verification. Regression fixtures are frozen separately from the evolving reviewed input, so future weekly research updates do not require rewriting tests.

## User-directed simplification — 2026-11-29 (supersedes nearby notices, calendar export and tentative state above)

- User wants only a simple "probably parking or not" answer, with nothing that might or might not matter.
- Removed: nearby venue/roadworks notices (data file, loader, UI, tests), every add-to-calendar control (day button, row icons, ICS export), the per-source panel (now one "updated" line), and the small-print reasons (cross-checked, partial, provisional, delayed).
- Three states only: clear (green), busy (red), unknown (gray). Any listed event is busy, including conflicting sources (backend already widens the window across published times) and untimed fixtures ("time not final"). Unknown remains for insufficient coverage or beyond the horizon.
- Desktop date pill now calls input.showPicker() on click.

## Data safeguards review — 2026-12-21

- Audit: GitHub runs the :13/:43 cron only 2–5 times a day in practice; IFA still 403 since Nov 7, with no alert; a required feed that suddenly listed zero events would have counted as a complete empty calendar (possible false green).
- Empty-feed guard: a feed that previously listed at least 3 upcoming Bloomfield events and now lists none is treated as a failed fetch (last good copy kept, source reported). Counting only upcoming events lets the guard release once old events pass.
- Alerts (user asked 2026-12-21 for an email about anything not working): the last job, `alert`, runs always on main and keeps one issue, "Parking app: something is not working", open while any source is not ok, any job failed or was cancelled, or the previous refresh was more than 24h earlier. It @-mentions kibbutz-entrance so GitHub emails him, comments when the problem list changes, and closes itself after a clean run. It never blocks deployment.
- Hapoel source (user chose it 2026-12-21): the IFA pages also return 403 outside GitHub, so both IFA feeds were removed from SOURCES (parser and publisher ids kept for old caches/tests). New optional source `hapoel` reads the fixture cards on https://www.htafc.co.il/ (classes `matches-list__match-item*`): only unplayed cards (no score), day.month mapped to the next occurrence, 00:00 means time not set, dropped if more than 180 days ahead. It counts as an independent team publisher like `maccabi`. On Dec 21 it listed the same Jan 16 – Mar 6 home dates as the old IFA cache, and put the cup derby on Dec 27, which agrees with Maccabi (the stadium calendar says Dec 26).
