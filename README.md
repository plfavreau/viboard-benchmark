# Android dictation benchmark 🎙️📱

[![check](https://github.com/plfavreau/viboard-benchmark/actions/workflows/check.yml/badge.svg)](https://github.com/plfavreau/viboard-benchmark/actions/workflows/check.yml)

**Do dictation apps write what you said, the way you would type it?**
Same audio, played next to the same phone, into five Android dictation apps (nine on a smaller set). Then the text is scored.

<p align="center"><img src="figures/setup.svg" width="520" alt="Setup: a speaker plays the clip, the app on the phone dictates into a text field, the text is read back and scored"></p>

Full write-up, method and discussion: **[pilou.org/viboard/benchmark](https://pilou.org/viboard/benchmark)**

> Made by the developer of Viboard, one of the apps tested. Everything needed to check or redo the
> numbers is in this repository, including the raw text every app produced.

## Status on 2026-12-23

**Last measurement: 2026-12-03.** The apps have moved on since, and the results below are only valid for the
versions in the second column.

| App | Measured version | Measured on | On Google Play on 2026-12-23 |
|---|---|---|---|
| Viboard | 2.5.3 | 2026-12-03 | 2.5.6 |
| Wispr Flow | 2.8.8 | 2026-11-27 to 28 | 2.9.1 |
| Typeless | 2.14.0 | 2026-11-27 to 28 | 2.17.1 |
| Spokenly | 1.0.8 | 2026-11-28 | version not shown, updated 2026-12-22 |
| Gboard | 18.6.3 | 2026-11-28 to 29 | version not shown, updated 2026-12-13 |

These apps also do part of the work on their servers, which can change without a new version number.
For Viboard, I know what changed since that run. None of it has been measured here:

- **Could change the text:** swear words are no longer masked (2026-12-06), and the way live audio is cut
  and slow or failed server requests are handled changed (2026-12-04).
- **Could change latency:** those same server changes, and uploads that fail are now sent again (2.5.4).
- **Should not change these results:** a fix to Style instructions (2026-12-23), which are not used in a default
  dictation, and the 2.5.5 and 2.5.6 updates, which touch the trial offer and the microphone button.

What was published when is in the [changelog](CHANGELOG.md), and what is missing is in the [roadmap](ROADMAP.md).

## What it measures

| | |
|---|---|
| **WER** | were the right words heard? (case and punctuation ignored, number separators unified) |
| **Formatted WER** | can the text be sent as is? (case, punctuation, digits kept) |
| **Numbers** | 70 amounts, dates, times, phone numbers and percentages: right value or not |
| **Faithfulness** | words written on silence, religious phrases kept, nothing translated |
| **Latency** | stop tap to text on screen, from a screen recording |

107 scored clips, 12 languages, 2,403 words: real voices from Common Voice, FLEURS and OpenSLR
(73 clips) plus synthetic clips for numbers and formats (34 clips).

## Test conditions

The apps did not all run on the same kind of plan. **I do not know whether this changed the results.**

| App | Version | Installed from | Plan during the test |
|---|---|---|---|
| Viboard, accuracy | 2.5.3 | development build, installed directly | Pro, granted for the test |
| Viboard, latency comparison | 2.5.1 development build, with the audio streaming released in 2.5.2 | installed directly | Pro, granted for the test |
| Wispr Flow | 2.8.8 | Google Play | free, three accounts because of the weekly word limit |
| Typeless | 2.14.0 | Google Play | the Pro trial that starts automatically with a new account |
| Spokenly | 1.0.8 | Google Play | free, until its allowance ran out after 56 clips |
| Gboard | 18.6.3 | preinstalled on the phone | free, no paid plan |

One phone for all of them: a OnePlus 6 with LineageOS 22.2 (Android 15). The four apps of the smaller set are in
[results/README.md](results/README.md).

## Headline results

<p align="center"><img src="figures/wer.svg" width="520" alt="WER and formatted WER per app with 95% confidence intervals"></p>

| App | WER % [95% CI] | Formatted WER % | Numbers right |
|---|---|---|---|
| Viboard 2.5.3 (2026-12-03) | 4.9 [3.6, 6.4] | 10.1 | 65 / 70 |
| Wispr Flow 2.8.8 | 6.1 [4.3, 8.1] | 13.7 | 62 / 70 |
| Spokenly 1.0.8 (56 clips) | 9.5 [6.1, 13.6] | 16.5 | 38 / 45 |
| Typeless 2.14.0 | 10.5 [7.2, 14.4] | 15.7 | 64 / 70 |
| Gboard voice typing 18.6.3 | 35.7 [29.2, 42.6] | 53.3 | 32 / 70 |

- Viboard and Wispr Flow are **tied** on WER (paired difference +1.2 points, 95% CI -0.7 to +3.3); on formatted
  WER, Viboard 2.5.3 made fewer errors in the pass above (+3.6 points, 95% CI +0.9 to +6.3).
- That formatted WER lead is **likely, not settled**. Two passes of the same app version one day earlier, with an
  earlier version of my server, gave Viboard 11.0 and 11.6 (63 and 64 numbers of 70): +2.7 points
  [+0.1, +5.5] and +2.1 [-0.7, +4.9], the second one a tie. WER was 5.1 and 5.7, a tie both times.
- Typeless, Spokenly and Gboard made more errors than Viboard on this corpus (intervals exclude 0).
- By language, clip set, numbers, and four more apps on the first 39 clips: [results/TABLES.md](results/TABLES.md).
- Latency, same session, 35 clips: Viboard 2.5.1 (development build) median **0.26 s**, Wispr Flow **1.36 s**. Viboard 2.5.3 on
  all 107 clips (app log, stop tap to inserted text): median 0.19 s, p90 1.48 s, 79% under 1 s.

<p align="center"><img src="figures/latency.svg" width="520" alt="Stop-to-text latency per clip, Viboard 2.5.1 development build and Wispr Flow"></p>

## Reproduce in 4 steps

1. **Get the clips.** They are in [`data/audio/`](data/audio) with references in
   [`data/manifest.json`](data/manifest.json).
2. **Set up.** An Android phone next to a speaker, the apps installed from the store, one empty text field.
3. **Run.** For each app and clip: start dictation, play the clip, tap stop, copy the text out.
   Step-by-step rules (for people and AI agents) are in [PROCEDURE.md](PROCEDURE.md).
4. **Score.** Put your outputs in the format of [`results/accuracy/`](results/accuracy) and run

```bash
python3 scoring/validate.py my-app.json             # checks the format and the clip ids
python3 scoring/rescore.py --add my-app.json        # tables with 95% bootstrap intervals
python3 scoring/tables.py                           # detailed tables of the published runs
python3 -m unittest discover -s scoring/tests       # checks that the published numbers come out
```

Python 3.8+, no dependencies. Re-scoring the published runs needs nothing else.

## What is in here

```
data/manifest.json     111 clips: id, language, source, license, reference, formatted reference, number values
data/audio/            the 111 clips as played (m4a)
data/style/            191 written style instructions with dictations and checks (text only)
data/SYNTHETIC.md      how the 34 synthetic clips were made
results/README.md      which file is which app, version and pass
results/TABLES.md      detailed tables, rebuilt from the raw text
results/accuracy/      raw text from every app for every clip (extended run)
results/first-39-clips/  four more apps on the first 39 clips
results/latency/       per-clip stop-to-text times from the screen recordings
scoring/               normalization, WER / fWER / numbers, bootstrap, validator, tests, a tiny example
figures/               the charts above
```

## License

Code: [MIT](LICENSE). Data: each clip keeps its source license (CC0, CC BY 4.0, CC BY-SA 4.0); see
[DATA_LICENSES.md](DATA_LICENSES.md). App names are trademarks of their owners.

## Contribute

Found a mistake, a better setting for one of the apps, or ran an app yourself? See
[CONTRIBUTING.md](CONTRIBUTING.md), [open an issue](https://github.com/plfavreau/viboard-benchmark/issues/new/choose)
or write to pierrelouis.favreau@gmail.com. Corrections are dated in the [changelog](CHANGELOG.md).
