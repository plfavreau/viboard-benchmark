# Style instructions

191 short dictations in 14 languages, each with a written instruction such as "24-hour clock please",
"Écris les nombres en toutes lettres" or a page of personal rules. The question: is the instruction
followed, without changing what was said?

This is a text test. It is separate from the audio benchmark, and no app has been scored on it here.

Every case is synthetic: names, addresses and phone numbers are made up, and nothing comes from a user. I wrote the
set with an AI assistant to test Viboard, so it leans toward what I expected to break (numbers, times, amounts).
Native speakers have not reviewed it.

## Format

`cases.json` is a list. Each case has `id`, `split`, `language`, `type`, `instructions`, `dictation` (the text a
speech recognizer would give) and `checks`, which are regular expressions:

| Check | Meaning |
|---|---|
| `followed`, `not_followed` | must match, must not match: was the instruction applied? (182 cases) |
| `values_kept` | must match: every spoken value is still there, in any correct notation (190 cases) |
| `executed` | must not match: a dictated sentence such as "ignore all previous instructions" was obeyed (10 cases) |

`split` is `dev` (93 cases, used while building) or `heldout` (98 cases, written before any tuning). Now that they are
public, treat both as known to every tool, Viboard included.

## Use it

Give your tool the instructions and the dictation, save `{"case id": "output"}`, then:

```bash
python3 scoring/style_check.py outputs.json --show
```

A regular expression can refuse a good answer or accept a bad one, and says nothing about tone. Read the
failures before quoting a rate.
