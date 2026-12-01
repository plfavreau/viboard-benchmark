# Tiny example

Score one dictation by hand:

```bash
python3 scoring/score.py "Can you call me at 2:30 PM? I owe you \$99.95." "can you call me at 2:30 pm i owe you 99 dollars and 95 cents"
```

```
WER  36.4%  (4 errors / 11 words)
fWER 75.0%  (9 errors / 12 tokens)
```

Score your own run of a whole app: copy `my-app.json`, fill in one `text` per clip id from
`data/manifest.json`, then:

```bash
python3 scoring/rescore.py --add scoring/example/my-app.json
```
