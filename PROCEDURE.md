# Procedure

How to rerun the benchmark in conditions equivalent to the published one. Written as rules that a
person or an AI agent can follow step by step. Tools are examples, not requirements: anything that
plays audio, taps the screen and reads a text field will do.

## 0. What you need

- An Android phone (the study used Android 15) with a working microphone, charged, screen kept on.
- A computer with a speaker, placed next to the phone. The speaker plays the clips.
- A quiet room. Keep the phone and the speaker in the same position for the whole study.
- A way to drive the phone from the computer. Common options: `adb` (tap, type, screen recording),
  `scrcpy` (see and control the screen), and an accessibility-based UI automation library such as
  `uiautomator2` (read a text field's content). Doing it by hand also works.
- Python 3.8+ for scoring.

## 1. Prepare the clips

1. Use the files in `data/audio/` as they are. Do not resample, normalize loudness or trim them:
   every app must hear exactly the same sound.
2. Read the clip list from `data/manifest.json`. Clips with `"scored": false` are played but not
   counted (2 references that do not match their audio, and 2 noise-only clips that have their own
   check: the right answer is no text at all).
3. Pick one playback volume that sounds like a person speaking at arm's length and never change it.

## 2. Prepare each app

1. Install the latest version from the Play Store (or F-Droid if the app is only there). Write down the
   version number and where it came from.
2. Keep default settings. Create an account only if the app requires one. Note the tier (free, trial, paid).
3. Grant the microphone permission and whatever the app needs to type into other apps (keyboard or
   accessibility service), following the app's own onboarding.
4. If the app needs a language choice, set the language of each clip before playing it, and write
   down that you did. On Gboard, turn off multilingual typing: with several languages on, it can listen in
   the wrong one.
5. Open one plain text field (a notes app or a blank text box) that does not autocorrect. Use the same
   field for every app.

## 3. Accuracy run

For every app, for every clip in manifest order:

1. Clear the text field and focus it.
2. Start dictation the way a user would (the app's mic button or keyboard key).
3. Play the clip on the speaker. Wait for it to finish, including its trailing silence.
4. Tap stop (for apps that stop by themselves, do nothing).
5. Wait until the text stops changing (poll the field; give up after about 60 s).
6. Read the field and save the exact text under the clip id. Save `""` if nothing was inserted. Some fields
   return their grey hint text when they are empty: that is not output.
7. If the run itself failed (a popup covered the keyboard, the field lost focus, a usage limit was
   hit), fix the cause and retry the clip once. Record the reason. An app's own empty result is not
   retried twice: it is scored as empty.
8. Save results in the format of `results/accuracy/*.json`
   (`{"app", "version", "run", "dates", "note", "clips": {id: {"text": ...}}}`), and add the setup fields
   listed in [CONTRIBUTING.md](CONTRIBUTING.md): tier, install source, phone, Android version, settings, audio.
9. If you use a script, make it stop after two clips in a row with no text and look at the phone.
   In one of my runs another app came to the front and every clip after that was lost and had to be redone.

Rules:

- Do not edit, fix or re-punctuate any output. Scoring handles normalization.
- If an app's free allowance ends, stop and record how many clips it completed. Compare it only on
  those clips (the scoring does this automatically, paired on shared clips).
- Run a reference app twice on the full corpus, on different days if possible. The difference
  between its two runs is your noise floor.

## 4. Latency run

Measured separately from accuracy, because reading a text field through UI automation can take
about a second and hides sub-second differences.

1. Turn on the seconds display of the status-bar clock (or any on-screen clock with seconds).
2. Start a screen recording on the phone (for example `adb shell screenrecord`).
3. For each clip: dictate as above, and log the time of the stop tap.
4. From the video, take the first frame in which the text appears in the field. Latency is the time
   from the stop tap to that frame. Use the on-screen clock to align video time and tap time.
5. Cross-check without any clock: measure from the frame where the stop button visibly reacts to the
   frame where the text appears.
6. Compare two apps on the same clips, back to back, and alternate which app goes first.
7. Use the same network for both apps in one session, and write down what it was.
8. Save per-clip values in the format of `results/latency/*.json`.

## 5. Score

```bash
python3 scoring/validate.py --submission path/to/my-app.json
python3 scoring/rescore.py --add path/to/my-app.json
python3 -m unittest discover -s scoring/tests
```

- WER and formatted WER are pooled over clips (sum of errors divided by sum of reference words).
- Every comparison is paired on the clips both apps have, with a 95% clip bootstrap interval
  (4,000 resamples). If the interval includes 0, call it a tie.
- Report the app versions, the dates, the tier, and the clips each app completed.

## 6. Clean up

- Delete the accounts you created and uninstall the apps you do not use.
- Remove any automation tools or permissions you granted on the phone.
- Do not publish personal data: no account emails, device identifiers or recordings of real people
  other than the public clips.

## Notes for AI agents

- Treat each app as a black box. Interact through the screen like a user; do not call an app's
  private APIs or modify its files.
- Never change settings between clips of the same app, except the language rule in step 2.4.
- Log everything you did and any deviation (retries, popups, limits) next to the results.
- If something needs a person (sign-up with a phone number, a captcha, a payment screen), stop and
  hand over; do not work around it.
