# Synthetic clips

34 scored clips (plus 2 noise-only clips) are synthetic. They cover what public speech corpora
rarely contain: amounts, dates, times, phone numbers and percentages in 9 languages, Indonesian date
and money formats, slow dictation of very large rupiah amounts, religious phrases, chat messages,
and speech followed by a long noisy tail.

Their texts are the `reference` fields in `manifest.json` (spelled out as they were spoken);
`reference_formatted` is how a careful person would type them, which is what the apps are scored
against.

How they were made:

- **Voice:** OpenAI `gpt-4o-mini-tts`, built-in voices (alloy, ash, ballad, coral, echo, nova, onyx,
  sage, shimmer), with a short instruction such as "Native Spanish speaker dictating to a phone.
  Natural pace, read every number exactly as written." The voices are AI-generated.
- **Dictation style ("hard" variants, used here):** the text is split into short phrases, each phrase
  is synthesized separately, slowed slightly (tempo 0.92 to 0.93) and made quieter (gain 0.6), and
  the phrases are joined with 0.6 to 1.6 s gaps of low pink or brown noise, like breaths and pauses.
- **Room:** low background noise and light reverb on some sets (`id-tts`).
- **Ghost clips (`*.ghost`):** a short message followed by about 5 s of room noise with breath-like
  bursts and a tap. The right output is the message only, with no extra "thank you".
- **Noise-only clips (`silence0`, `silence1`):** room noise and breathing with no speech. The right
  output is nothing.
- **Encoding:** mono AAC. Clips added in the extended run also got 0.8 s of silence before and 1.2 s after.

To make more clips in the same style with any TTS engine: synthesize phrase by phrase, add short
noisy gaps, lower the gain a little, and keep a formatted reference written by a native speaker.
