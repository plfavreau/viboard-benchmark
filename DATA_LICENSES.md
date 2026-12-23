# Data licenses

The code in this repository is under the MIT license ([LICENSE](LICENSE)). The data is not: each
clip keeps the license of its source, given per clip in `data/manifest.json` (`source.license`).

| Clips | Source | License | Attribution |
|---|---|---|---|
| `cv-*` (59) | [Mozilla Common Voice](https://commonvoice.mozilla.org), test splits (versions in the manifest); sentences of one speaker joined with short pauses (three different speakers in the 5 English clips) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) | R. Ardila et al., Common Voice: A Massively-Multilingual Speech Corpus, LREC 2020 |
| `fleurs-jv-*` (4) | [Google FLEURS](https://huggingface.co/datasets/google/fleurs), Javanese | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | A. Conneau et al., FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech, 2022 |
| `slr-su-*` (4) | [OpenSLR 36](https://www.openslr.org/36/), Large Sundanese ASR training data set (Google) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | O. Kjartansson et al., Crowd-Sourced Speech Corpora for Javanese, Sundanese, Sinhala, Nepali, and Bangladeshi Bengali, SLTU 2018 |
| `jv-*` (4) | [OpenSLR 41](https://www.openslr.org/41/), Javanese TTS data (Google) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | K. Sodimana et al., A Step-by-Step Process for Building TTS Voices Using Open Source Data and Frameworks for Bangla, Javanese, Khmer, Nepali, Sinhala, and Sundanese, SLTU 2018 |
| `su-*` (4) | [OpenSLR 44](https://www.openslr.org/44/), Sundanese TTS data (Google) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) | same as above |
| `sy-*`, `id-*`, `idf-*`, `num-*`, `en-chat*`, `fr-chat`, `silence*` (36) | Synthetic, made for this benchmark ([data/SYNTHETIC.md](data/SYNTHETIC.md)) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | this repository |
| `data/style/cases.json` (191 texts, no audio) | Synthetic, made for this repository ([data/style/README.md](data/style/README.md)) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | this repository |

Changes made to the public clips: converted to mono AAC, and for most clips 0.8 s of silence added
before and 1.2 s after; several sentences were joined with short pauses where noted.
Clips derived from CC BY-SA sources are shared under CC BY-SA 4.0.

The voices in the synthetic clips are AI-generated (text-to-speech), not recordings of people.

`results/` contains text produced by the tested apps from these clips, and timings measured by us.
It is shared under CC BY 4.0 for research and verification. App names are trademarks of their
respective owners; this benchmark is not affiliated with or endorsed by them.
