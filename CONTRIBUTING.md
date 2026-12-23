# Contributing

I make one of the apps tested here (Viboard), so outside checks are the most useful thing you can bring.
Corrections that make Viboard look worse are as welcome as the others.

## Report a mistake

Open an issue with the clip id or the table. Reference texts in languages I do not speak are the most
likely place for errors, so native speakers can help a lot. If a correction changes a score, the change
is dated in [CHANGELOG.md](CHANGELOG.md).

## Add an app, or a newer version of one

1. Follow [PROCEDURE.md](PROCEDURE.md) with the clips as they are.
2. Copy [`scoring/example/my-app.json`](scoring/example/my-app.json) and fill in one `text` per clip id,
   unedited, plus the setup fields:

   | Field | Example |
   |---|---|
   | `app`, `version` | `"Some App"`, `"3.1.0"` |
   | `run`, `dates` | `"first pass"`, `"2026-12-01 to 2026-12-02"` |
   | `tier` | `"free"`, `"trial"`, `"paid"` |
   | `install_source` | `"Google Play"`, `"F-Droid"`, `"development build"` |
   | `phone`, `android_version` | the model name only (no serial number), `"15"` |
   | `settings` | `"default"`, or every change you made |
   | `audio_setup` | speaker, distance, volume, room |
   | `note` | retries, popups, limits, and whether you work on the app |

3. Check it and score it:

   ```bash
   python3 scoring/validate.py --submission my-app.json
   python3 scoring/rescore.py --add my-app.json
   ```

4. Open a pull request that adds the file under `results/community/<app>-<version>-<your name>.json`.

A different phone, speaker or room changes the numbers. Community results therefore stay separate from the
headline table and are not ranked against it, unless you also ran one of the apps already there on
the same setup. Two apps on your setup are worth much more than one.

## Change the scoring

Add a test that shows the problem. If a published number moves, say which one and by how much in the pull
request. `python3 scoring/tables.py --write` updates `results/TABLES.md`; CI fails if it is out of date.

## Please do not send

- Recordings or dictations of real people, unless they come from a public dataset whose license allows it.
- Account emails, device serial numbers, or screenshots with personal data.
- Edited outputs, or outputs from an app's private API instead of the app itself.

Code is accepted under the MIT license and result files under CC BY 4.0, like the rest of the repository.
