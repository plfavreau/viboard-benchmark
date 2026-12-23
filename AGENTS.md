# Instructions for AI agents

To reproduce or extend this benchmark, follow [PROCEDURE.md](PROCEDURE.md) step by step.

Short version:

1. Use `data/audio/*.m4a` unchanged and `data/manifest.json` for clip ids and references.
2. One phone, one speaker next to it, fixed volume, same position, one plain text field.
3. Apps from the store, latest version, default settings. Record versions, tier and dates.
4. Per clip: clear field, start dictation, play clip, stop, wait until the text settles, save it verbatim.
5. Latency from a screen recording with an on-screen seconds clock, two apps alternating on the same clips.
6. Check with `python3 scoring/validate.py --submission <your results>.json`, then score with
   `python3 scoring/rescore.py --add <your results>.json`; run the tests in `scoring/tests`.
7. Report ties as ties (95% interval of the paired difference includes 0).

To change this repository, read [CONTRIBUTING.md](CONTRIBUTING.md). `results/TABLES.md` is generated: use
`python3 scoring/tables.py --write`. Never relabel an old result with a newer app version.

Do not edit app outputs, do not work around captchas, sign-up checks or payment screens, and do not
publish personal data.
