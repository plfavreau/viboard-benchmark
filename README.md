# Android dictation benchmark 🎙️📱

**Do dictation apps write what you said, the way you would type it?**
Same audio, played next to the same phone, into five Android dictation apps. Then we score the text.

<p align="center"><img src="figures/setup.svg" width="520" alt="Setup: a speaker plays the clip, the app on the phone dictates into a text field, the text is read back and scored"></p>

Full write-up, method and discussion: **[pilou.org/viboard/benchmark](https://pilou.org/viboard/benchmark)**

> Made by the developer of Viboard, one of the apps tested. Everything needed to check or redo the
> numbers is in this repository, including the raw text every app produced.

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
  WER, Viboard 2.5.3 made fewer errors in its single pass (+3.6 points, 95% CI +0.9 to +6.3).
- Typeless, Spokenly and Gboard made more errors on this corpus (intervals exclude 0).
- Latency, same session, 35 clips: Viboard 2.5.2 median **0.26 s**, Wispr Flow **1.36 s**. Viboard 2.5.3 on
  all 107 clips (app log, stop tap to inserted text): median 0.19 s, p90 1.48 s, 79% under 1 s.

<p align="center"><img src="figures/latency.svg" width="520" alt="Stop-to-text latency per clip, Viboard 2.5.2 and Wispr Flow"></p>

## Reproduce in 4 steps

1. **Get the clips.** They are in [`data/audio/`](data/audio) with references in
   [`data/manifest.json`](data/manifest.json).
2. **Set up.** An Android phone next to a speaker, the apps installed from the store, one empty text field.
3. **Run.** For each app and clip: start dictation, play the clip, tap stop, copy the text out.
   Step-by-step rules (for people and AI agents) are in [PROCEDURE.md](PROCEDURE.md).
4. **Score.** Put your outputs in the format of [`results/accuracy/`](results/accuracy) and run

```bash
python3 scoring/rescore.py --add my-app.json        # tables with 95% bootstrap intervals
python3 -m unittest discover -s scoring/tests       # checks that the published numbers come out
```

Python 3.8+, no dependencies. Re-scoring the published runs needs nothing else.

## What is in here

```
data/manifest.json     111 clips: id, language, source, license, reference, formatted reference, number values
data/audio/            the 111 clips as played (m4a)
data/SYNTHETIC.md      how the 34 synthetic clips were made
results/accuracy/      raw text from every app for every clip (extended run)
results/first-39-clips/  four more apps on the first 39 clips
results/latency/       per-clip stop-to-text times from the screen recordings
scoring/               normalization, WER / fWER / numbers, bootstrap, tests, a tiny example
figures/               the charts above
```

## License

Code: [MIT](LICENSE). Data: each clip keeps its source license (CC0, CC BY 4.0, CC BY-SA 4.0); see
[DATA_LICENSES.md](DATA_LICENSES.md). App names are trademarks of their owners.

Found a mistake, or a better setting for one of the apps? Open an issue or write to
pierrelouis.favreau@gmail.com. Corrections are dated on the article page.
