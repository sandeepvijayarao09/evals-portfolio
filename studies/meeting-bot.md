---
title: Meeting Bot transcription speed and accuracy
repo: https://github.com/sandeepvijayarao09/meeting-bot
area: Apps
status: partial
question: How fast and how accurate is on-device Whisper transcription, with Me/Them speaker labels, on real meeting audio compared with a baseline?
headline: On a 13.7 s synthesized clip on an M-series Mac, large-v3-turbo ran 29x faster than real time (README); no word error rate, diarization or summary-quality result is published.
---

# Meeting Bot transcription speed and accuracy

**What it is.** A local-first meeting notetaker for macOS. It records system audio and the mic, transcribes on-device with mlx-whisper, labels speakers "Me" and "Them" (optional Speaker A/B/C diarization with pyannote), and summarizes the text through a hosted model.

## Measured so far

All numbers below are quoted from the repo's [README](https://github.com/sandeepvijayarao09/meeting-bot/blob/main/README.md).

- Speed benchmark (`make models`): "Measured on this M-series Mac (warm, 13.7 s clip): tiny 222×, base 152×, small 67×, medium 24×, large-v3-turbo 29× realtime."
- The README says all five Whisper variants had "identical accuracy on clean speech". This is the keyword check in that benchmark, not a word error rate, and no scores are shown.
- Software tests: 217 pytest tests (README "Development" table and "In 30 seconds"). These check behaviour, not model quality.

Measurement code that exists but has no published output:

- [scripts/accuracy_bench.py](https://github.com/sandeepvijayarao09/meeting-bot/blob/main/scripts/accuracy_bench.py) computes word error rate on 5 reference sentences spoken by macOS `say`. It prints a result but the repo does not record one.
- [scripts/perf_bench.py](https://github.com/sandeepvijayarao09/meeting-bot/blob/main/scripts/perf_bench.py) times warm transcription (real-time factor) and one summary call. No output is recorded.

Not found in the repo: any evaluation file, results JSON, diarization error rate, memory figure, named Mac model, or summary-quality comparison.

## Eval plan

This is a plan. Nothing in this section has been run.

1. **Word error rate (WER) on real meetings.**
   - Data: the AMI meeting corpus, headset-mix and far-field audio, using its official test split and none of its training or dev meetings for tuning. Add a small set of recorded calls with consent for the Mac system-audio path.
   - Systems: large-v3-turbo (default), small, and a cloud ASR baseline.
   - Normalize text the same way for every system (same number and filler rules) and publish the normalizer.
   - Report WER per meeting, then the mean with a 95% confidence interval from a bootstrap over meetings (at least 16 AMI meetings; resample meetings, not words).
   - Compare systems on the same meetings with a paired bootstrap on per-meeting WER differences, plus a Wilcoxon signed-rank test.
2. **Speaker attribution.**
   - Me/Them: use two-channel recordings where the ground-truth channel is known; report the share of words given the wrong label.
   - Diarization (Speaker A/B/C): diarization error rate on AMI with the standard 0.25 s collar, against pyannote run standalone as the baseline. Report per-meeting DER with a bootstrap 95% CI and a paired comparison.
3. **Real-time factor and memory on a named Mac.**
   - Record chip, RAM, macOS version and the model file used. Run 30 warm repeats on at least 3 clip lengths (1, 10, 60 min) using real speech, not synthesized speech.
   - Report median, p95 and 95% CI of the median; peak resident memory from `/usr/bin/time -l`; cold-start time separately.
   - Compare large-v3-turbo with small on the same clips (paired).
4. **Summary quality.**
   - Data: AMI meetings that have human abstractive summaries.
   - Systems: the default summary prompt and model versus a plain "summarize this transcript" baseline.
   - Metrics: a rubric (decisions, action items, owners; each scored 0 to 2) by two raters blind to system, with agreement reported (Cohen's kappa), plus ROUGE-L as a cheap reference.
   - Paired test: Wilcoxon signed-rank over meetings; report the effect size with a 95% bootstrap CI.
5. **Reproducibility.**
   - Pin the Whisper model revision, package versions (`uv.lock`) and prompt file hash. Fix random seeds for any sampling.
   - Publish a script that downloads AMI, runs all systems, and writes a results JSON (per-meeting scores, config, hardware) plus a plain-text table.
   - Keep raw hypotheses so scores can be recomputed.

## Limits of what's measured

- The only published numbers are speed, from one clip of 13.7 s of synthesized speech on an unnamed M-series Mac. There is no n beyond that, no confidence interval and no baseline.
- Synthesized clean speech says little about real meetings with crosstalk, accents and room noise.
- "Identical accuracy" refers to a keyword check on clean speech, not WER on meetings.
- The 217 tests show the code works as designed; they do not measure transcription, speaker-label or summary quality.
- Diarization, memory use and summary quality have no measurement in the repo.

[Source repo](https://github.com/sandeepvijayarao09/meeting-bot)
