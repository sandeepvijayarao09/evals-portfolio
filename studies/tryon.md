---
title: Tryon-AiStudio size and measurement accuracy
repo: https://github.com/sandeepvijayarao09/Tryon-AiStudio
area: Apps
status: planned
question: How close are the photo-derived chest, waist and hip measurements to a tape measure, and does the recommended size agree with a real fitted size more often than a chart lookup from self-reported measurements?
headline: No measured evaluation yet; plan below.
---

# Tryon-AiStudio size and measurement accuracy

**What it is.** Tryon estimates body measurements from front, back and optional side photos plus height (Gemini landmarks, Ramanujan ellipse girths), then recommends a garment size against a brand size chart. It also has a 360° turntable, shop-by-link and outfit pairing. It was built at the CV × Google DeepMind hackathon.

## Measured so far

- The README states 37 unit tests (fit math, 3D body builder, recommender, shop matcher, and others), run with `bun run test`. See the [README](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/README.md).
- The test files by area (names read from the repo, no tests were run for this study):
  - [fitMath.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/fitMath.test.ts): ellipse girth, scaling from height, front/back width mismatch flag, arms in silhouette, side-photo depth, typed overrides, ease classification, fit analysis.
  - [photoTo3DBuilder.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/photoTo3DBuilder.test.ts): body cross-sections, turntable frame mapping, backdrop removal, camera lock.
  - [recommendationEngine.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/recommendationEngine.test.ts), [wardrobeStyler.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/wardrobeStyler.test.ts), [shoppingMatcher.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/shoppingMatcher.test.ts), [productLinkFetcher.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/productLinkFetcher.test.ts), [bodyProfileStore.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/bodyProfileStore.test.ts), [closetHumanKinematics.test.ts](https://github.com/sandeepvijayarao09/Tryon-AiStudio/blob/main/src/utils/closetHumanKinematics.test.ts).
- These tests check that the code does what it was written to do. They do not compare any output with a real body or a real garment fit.
- No measurement-error, size-agreement, latency, cost or robustness result appears in any markdown, JSON, CSV or text file in the repo.

## Eval plan

This section is a plan. Nothing here has been run, and no result is claimed.

**1. Measurement error (primary).**
- Recruit n people (target set before data collection, with the sample size justified by the width of the confidence interval wanted). Include a spread of heights, body shapes and sexes.
- Ground truth: chest, waist and hip girths taken with a tape measure by two trained raters, using a written protocol. Report inter-rater difference, since it sets a floor for what the model can be judged against.
- For each person, take front, back and side photos with the app's pose guide, then record the estimate for each girth.
- Report per measurement: mean error (bias) and mean absolute error in cm, with 95% CIs (bootstrap over people).
- Bland-Altman plot and 95% limits of agreement for each girth: estimate minus tape against the mean of the two.
- Compare three input modes: with side photo, without side photo (depth priors), and with typed overrides.

**2. Size recommendation agreement.**
- Reference: the size the person actually fits in a physical try-on of the same garment, or the brand's own fit advice if a try-on is not possible. State which one was used.
- Baseline: brand size-chart lookup from the person's self-reported measurements and the same chart.
- Also report a second baseline: chart lookup from tape-measured values, which shows how much of any error comes from the chart rather than the photos.
- Metrics: exact-size agreement, agreement within one size, and the direction of misses (too small or too large), each with 95% CIs. Use a paired test (McNemar) for the difference between Tryon and the baseline.
- Cover more than one cut (slim, regular, relaxed) and at least one stretch and one woven fabric.

**3. Robustness.**
- Vary one factor at a time on a subset: loose clothing against fitted clothing, arms away from the body against arms touching the torso, camera distance and angle, lighting, background clutter, and photos taken by someone else against a self-timer.
- Report the change in mean absolute error per factor, and how often the app's own warnings (for example the front/back mismatch flag) fire on bad photos.

**4. Latency and cost.**
- Time from photo upload to measurements returned, over repeated runs (median and 95th percentile).
- Gemini cost per measurement from the API usage data, and the number of vision calls per person. Confirm the claim that fitting further garments from the saved profile needs no further vision calls.

**5. Privacy of photos.**
- Trace where body photos go: browser, server, Gemini API, and any logs or storage. Record retention and whether the API key stays server-side, as the README says.
- Write down the consent wording and a deletion path before collecting any participant photos.

**6. Reproducibility.**
- Run the same photos several times to measure run-to-run variation in Gemini landmarks, with the model name and version recorded.
- Publish the protocol, the anonymised measurement table (no photos) and the analysis script. Pin the commit of the repo that was evaluated.

## Limits of what's measured

- Only unit tests exist. They show the arithmetic and parsing behave as coded, not that the estimates match real bodies.
- There is no ground truth data (tape measures or fitted garments) in the repo, so accuracy in cm and size-recommendation agreement are unknown.
- No baseline comparison, confidence intervals, latency, cost or privacy review is reported.
- The 37-test count comes from the README. This study did not run the tests.

[Source repo](https://github.com/sandeepvijayarao09/Tryon-AiStudio)
