# Changelog

Dates are when the change was published here. Result sets are tagged, so a number you quoted can be found again.

## 2026-12-23

No new measurement. The headline numbers are the ones of 2026-12-03.

- Added two passes of Viboard 2.5.3 from 2026-12-02 that had not been published: WER 5.1 and 5.7, formatted
  WER 11.0 and 11.6, 63 and 64 numbers of 70. The app version is the one of the 2026-12-03 pass, but the
  server side changed in between, mostly for numbers. The headline table does not change; the note on formatted
  WER against Wispr Flow does.
- Test conditions are now stated for each app: Viboard ran as a development build with Pro, Typeless on its automatic
  Pro trial, the others on free plans. This was not said before. The result files carry the same fields.
- Corrected the version of the streaming runs of 2026-12-01 from 2.5.2 to 2.5.1. The phone reported 2.5.1: it was a
  development build that already had the streaming released in 2.5.2. The files are renamed
  (`viboard-2.5.2*` to `viboard-2.5.1-dev*`), the numbers are the same.
- README: measured version and current store version are now listed separately, with the Viboard changes
  since 2.5.3 that could affect results.
- Added `scoring/tables.py` and `results/TABLES.md`: the article's tables by subset, language, clip set,
  numbers and first 39 clips, the app-log latency and the clock-free latency check can now be rebuilt
  from the raw outputs. Before, `rescore.py` only covered the overall table, the paired
  comparisons and the video latency.
- Added `scoring/validate.py`, which checks result files, the manifest and the audio files.
- Added `results/README.md`: which file is which version and pass. `viboard-run1` and `viboard-run2` are 2.5.0.
- Corrected `DATA_LICENSES.md`: the 5 English Common Voice clips join sentences from three speakers, not one.
  The manifest already said so.
- Corrected the label of `viboard-2.5.3.json`, which called itself the "current version".
- PROCEDURE: added what went wrong in my own runs (multilingual keyboards, a hint text read as
  output, another app coming to the front) and the setup fields to record.
- Added automatic checks on every push and pull request, a contributing guide, issue forms and a roadmap.

## Unreleased

- Added `data/style/`: 191 synthetic dictations with written style instructions and automatic checks, and
  `scoring/style_check.py` to run them. No results: this is a test set only.

## 2026-12-03 ([results-2026-12-03](https://github.com/plfavreau/viboard-benchmark/releases/tag/results-2026-12-03))

- Added one full pass of Viboard 2.5.3: WER 4.9, formatted WER 10.1, 65 of 70 numbers. It replaces 2.5.0
  (5.3, 11.3, 67 of 70) in the headline table and is the new baseline of the paired comparisons.
- Wispr Flow: still a tie on WER. On formatted WER the difference went from a tie (+2.4 [-0.5, +5.3]) to more
  errors than Viboard (+3.6 [+0.9, +6.3]), on a single Viboard pass.
- The other apps were not run again.

## 2026-12-01 ([results-2026-12-01](https://github.com/plfavreau/viboard-benchmark/releases/tag/results-2026-12-01))

- First publication: 111 clips, raw outputs of nine apps, scoring, procedure, and the same-session latency
  comparison of Viboard and Wispr Flow 2.8.8. The Viboard build was labelled 2.5.2 there; it was a 2.5.1 development build.
