# Results

Raw text and timings, one file per app and pass. Nothing was edited: scoring does the normalization.
[TABLES.md](TABLES.md) has the detailed tables, rebuilt from these files by `scoring/tables.py`.

## accuracy/

| File | App and version | Dates | What it is |
|---|---|---|---|
| `viboard-2.5.3.json` | Viboard 2.5.3 | 2026-12-03 | One pass, used in the headline table. The 2 excluded English clips were not played |
| `viboard-2.5.3-dec2-run1.json`, `-run2.json` | Viboard 2.5.3 | 2026-12-02 | Two passes on the day before, same app version, earlier server version |
| `viboard-2.5.2-run1.json`, `-run2.json` | Viboard 2.5.2 | 2026-12-01 | Two passes after audio started being sent while you speak |
| `viboard-run1.json`, `viboard-run2.json` | Viboard 2.5.0 | 2026-11-28 | Two passes, used in the first published table |
| `wispr-flow.json` | Wispr Flow 2.8.8 | 2026-11-27 to 28 | First run (39 clips) plus the 72 clips added the next day |
| `typeless.json` | Typeless 2.14.0 | 2026-11-27 to 28 | Same |
| `spokenly.json` | Spokenly 1.0.8 | 2026-11-28 | 56 scored clips and 2 noise clips, then its free allowance ended |
| `gboard.json` | Gboard voice typing 18.6.3 | 2026-11-28 to 29 | One pass, keyboard language set for each clip |

## first-39-clips/

Sayloha, Voiskey, FUTO Voice Input and Whisper IME ran only on the first 39 clips (37 with speech), so
they are compared on those clips and not in the headline table.

## latency/

35 clips, Viboard 2.5.2 and Wispr Flow 2.8.8 back to back on 2026-12-01, timed from a screen recording.
The `-texts` files hold what each app wrote in that session.

## Fields

- `text`: exactly what the app left in the text field, `""` if nothing.
- `harness_latency_s`: coarse time read by the test script, about 1 s of resolution. A fast app reads as
  0, so do not rank apps with it.
- `app_log_latency_s`: stop tap to text inserted, from Viboard's own log (`viboard-2.5.3.json` only).
- `stop_to_text_s`, `react_to_text_s`: from the video, see the `note` in each file.

These files do not record the account tier, where the app was installed from, or the phone model, although
[PROCEDURE.md](../PROCEDURE.md) asks for them. New submissions must include them.
