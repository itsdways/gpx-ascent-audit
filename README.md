# GPX Ascent Audit

**See which stretches of a GPX recording create different ascent totals when small elevation changes are counted or ignored.** Read-only, offline, small Python CLI; does not print coordinates, timestamps, or track names.

```sh
python3 ascent_audit.py example.gpx --block-size 3
python3 ascent_audit.py my-recording.gpx --threshold 1 --threshold 3 --threshold 5
python3 -m unittest -v
```

Requires Python 3.10+. No dependencies. The report lists raw and filtered ascent in metres, elevation coverage, and ranked ordinal blocks where totals diverge or edges cannot be calculated. Segment and point indices are one-based. Each block owns distinct neighboring edges; adjacent blocks share one boundary point. Input is never modified.

**Method:** raw ascent sums every positive adjacent difference. A filter instead counts only positive differences at least as large as the chosen threshold. Neither method adds ascent across a GPX segment break or missing elevation. An incomplete file is not repaired or extrapolated. With no valid elevation edges, total ascent is unknown rather than zero. Edge thresholds can discard real gradual climbs, while raw sums can count noise. This is an explanation aid, not a recommended total, a reconstruction of another app, a safety tool, or a route planner. It tests one track export at a time.

## Why this narrower tool?

A [Manaslu/Annapurna hiker](https://www.reddit.com/r/Thruhiking/comments/1ow2zx9) and a [multi-app GPX user](https://www.reddit.com/r/hiking/comments/1sftae1) reported conflicting ascent figures. [Organic Maps issue #13233](https://github.com/organicmaps/organicmaps/issues/13233) records a similar live-vs-saved discrepancy. For more comprehensive GPX adjustment, see [GPXConv](https://github.com/DDvO/GPXConv) and [GPX Utility Analyzer](https://jchable.github.io/gpx-utility-analyzer/docs/cli/recipes); they already analyze and compare elevation methods. This small diagnostic focuses on locating sensitivity by ordinal block without giving away anyone’s route.

Contributions: supply synthetic GPX reproductions, not real trips with private coordinates. MIT.
