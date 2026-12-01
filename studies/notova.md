---
title: Notova on-device transcription and summaries
repo: https://github.com/sandeepvijayarao09/notova-ios
area: Apps
status: planned
question: How accurate, how good, and how fast and power-hungry are Notova's on-device transcripts and summaries compared with simple baselines?
headline: No measured evaluation yet; plan below.
---

# Notova on-device transcription and summaries

**What it is.** Notova records a meeting or voice memo and produces a transcript and summary on the phone, with no audio sent to an AI service. The iOS/Mac app uses Apple Speech plus Apple Foundation Models or an optional local Gemma model (MLX); the Android app uses Gemma 3n via LiteRT-LM, with Gemini Nano as a summary fallback.

## Measured so far
Nothing measured yet for the questions above. I read both READMEs, both CHANGELOGs and the shared ROADMAP, and found no word error rate, summary-quality score, latency, memory or battery number in either repo.

What the repos do report is test counts. These show the code runs; they say nothing about output quality.

| Item | Reported value | Source |
| --- | --- | --- |
| iOS/Mac XCTest cases run in CI | 298 (233 across packages, 60 in the iOS app target, 5 in the Mac app) | [notova-ios README](https://github.com/sandeepvijayarao09/notova-ios/blob/main/README.md) |
| Android JVM unit and Robolectric tests run in CI | 356 | [notova-android README](https://github.com/sandeepvijayarao09/notova-android/blob/main/README.md) |

- Behavior stated in the READMEs (not a measurement): with no speech engine or model, both apps keep the audio and say transcription is unavailable instead of producing a transcript.
- The iOS README says screenshots were captured on the iOS 26.5 Simulator, which has no on-device speech model. The Android README says its screenshots came from an Android 15 emulator with no model installed. Neither run produced a transcript.
- The [ROADMAP](https://github.com/sandeepvijayarao09/notova-android/blob/main/ROADMAP.md) lists Android transcription without a model and in-app model download as next steps, so neither is done.

## Eval plan
This is a plan. No part of it has been run.

1. **Transcription word error rate (WER).**
   - Data: LibriSpeech test-clean and test-other (public) for read speech, plus a meeting-style set such as AMI (public) because Notova targets meetings. Sample a fixed 200 utterances per set with a stated seed.
   - Baselines: Apple Speech on iOS against Gemma 3n audio on Android, and whisper.cpp base as an outside reference that could win. The ROADMAP already names whisper.cpp as an option.
   - Uncertainty: score per utterance, then bootstrap over utterances (10,000 resamples) for a 95% CI on corpus WER. Compare engines on the same utterances with a paired bootstrap on the WER difference.
   - Hardware: one named iPhone and one named Android phone, OS versions recorded, same audio fed as a file. Android needs 16 kHz mono PCM, as the app expects.

2. **Summary quality.**
   - Data: 60 public meeting transcripts (AMI or QMSum), fixed seed. Use reference transcripts as input so summary quality is separated from WER.
   - Systems: Apple Foundation Models, local Gemma, and Gemini Nano against the app's own basic extractive summarizer as the baseline that could win. Add a lead-sentences baseline.
   - Scoring: a written rubric (coverage of decisions and action items, factual errors, length), scored 1 to 5 by two raters blind to the system, with order shuffled. Report inter-rater agreement (Cohen's kappa). Also report ROUGE-L against reference summaries as a secondary, cheap number.
   - Uncertainty: paired Wilcoxon signed-rank test on per-transcript rubric scores, with bootstrap 95% CIs on the mean difference. Count action items found against a hand-labelled list for precision and recall.

3. **Latency and memory.**
   - Data: 30 recordings each at 1, 5 and 20 minutes, same files on every device.
   - Metrics: real-time factor (processing time divided by audio length) for transcription and time to first summary token; peak resident memory from Instruments (iOS) and Perfetto or `dumpsys meminfo` (Android).
   - Uncertainty: 5 cold-start and 5 warm runs per file, report median and 95% bootstrap CI over files. Compare engines with a paired test on per-file real-time factor.
   - Hardware: name each phone, OS build, thermal state at start and whether Low Power Mode or battery saver was on.

4. **Battery.**
   - Data: one 20-minute recording processed 10 times per engine, screen off, same charge range, same temperature room.
   - Metric: percent battery and energy (Instruments Energy Log, or Android battery stats) per processed audio minute.
   - Uncertainty: n=10 per engine, CI on the mean, paired by run order (alternate engines) to limit drift.
   - Baseline: the Android `SpeechRecognizer` engine once wired, or the whisper.cpp reference.

5. **Reproducibility.**
   - Commit the sample lists, seeds, rubric, rater scores and scripts in a new `evals/` folder in each repo. Pin app commit, model file name and checksum, OS versions and device models.
   - Publish raw per-utterance and per-file results, not only averages, so the intervals can be recomputed.

## Limits of what's measured
- No quality, speed or power result exists yet, so no claim about accuracy or battery impact is supported.
- Test counts show the code paths run, and the tests use fakes and stubs for engines (for example `FakeTranscriberEngine`), so they do not test real model output.
- The Android engine needs a user-imported Gemma 3n file; iOS speech needs a real device. A simulator or emulator run cannot produce the numbers above.
- Backend export is out of scope here; the backend repo is private.

[Source repo](https://github.com/sandeepvijayarao09/notova-ios)
