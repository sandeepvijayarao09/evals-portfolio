---
title: AutoFill Pro field-matching evaluation
repo: https://github.com/sandeepvijayarao09/autofill-pro
area: Apps
status: partial
question: How accurately does AutoFill Pro fill the right value into each field of real job-application forms, compared with Chrome's built-in autofill?
headline: The test suite has 1300 field-matching cases, with patterns tested against field labels from 46 job sites and applicant-tracking systems; no baseline or fill-accuracy rate is measured yet.
---

# AutoFill Pro field-matching evaluation

**What it is.** A Chrome extension that fills job applications and other web forms in one click from a profile you enter once. It recognizes 44 common fields using label-matching patterns, with optional AI matching for fields the patterns miss.

## Measured so far

All numbers below are quoted from the repo's [README](https://github.com/sandeepvijayarao09/autofill-pro/blob/main/README.md). The test code is in [test.js](https://github.com/sandeepvijayarao09/autofill-pro/blob/main/test.js) and the field rules are in [patterns.js](https://github.com/sandeepvijayarao09/autofill-pro/blob/main/patterns.js).

| What | Measured value | Source |
|---|---|---|
| Fields recognized | 44 common fields | README, "In 30 seconds" |
| Sites covered by pattern tests | field labels from 46 job sites and applicant-tracking systems (Greenhouse, Lever, Workday, iCIMS, Taleo, Ashby and more) | README |
| Test suite size | 1300 field-matching cases, plus PDF import, redaction and resume-import tests | README, `npm test` section |
| Stress-test page | 565 form controls: label variations for every field, platform-style layouts, frameworks and false-positive traps | README, `test_form.html` |
| Demo form | 14-field application form filled in one click, from a fictional profile | README screenshot caption |

Other test files exist: [pdf.test.mjs](https://github.com/sandeepvijayarao09/autofill-pro/blob/main/test/pdf.test.mjs), [redact.test.js](https://github.com/sandeepvijayarao09/autofill-pro/blob/main/test/redact.test.js) and [resume-import.test.js](https://github.com/sandeepvijayarao09/autofill-pro/blob/main/test/resume-import.test.js). A CI workflow is at [ci.yml](https://github.com/sandeepvijayarao09/autofill-pro/blob/main/.github/workflows/ci.yml).

No results file, benchmark or findings document was found in the repo.

## Eval plan

This section is a plan. Nothing here has been run.

**Questions.**
1. Per-field fill accuracy: of the fields a human would fill on a form, how many does the tool fill with the correct value?
2. Wrong-fill rate: of the fields the tool filled, how many hold a wrong value? This is reported separately from missed fields (left empty).
3. Time saved per application compared with manual entry and with the baseline.

**Baseline.** Chrome's built-in autofill, using the same fictional profile saved as an address and contact entry. A second baseline is manual entry, used only for the timing question.

**Test set.**
- Fix a list of at least 60 real application forms, spread across the ATS vendors named in the README plus company-hosted forms. Record the URL, date and form version for each.
- Save each form as an offline snapshot (HTML) so reruns are possible. Keep the list in the repo and freeze it before tuning any pattern.
- Hold out a share of forms (for example one third) that are not used to write or adjust patterns. Report results on the held-out set separately from the development set. The existing 46-site pattern tests are development data, since patterns were written against them.
- Use one fictional profile with all 44 fields filled. Label each form field by hand with the expected value or "should stay empty" (for example, fields the profile has no data for).

**Outcome per field.** Each field gets one label: correct fill, wrong fill (filled, wrong value or wrong field), missed (should have been filled, left empty), or correct skip. Two people label a subset to check agreement.

**Metrics.**
- Fill accuracy = correct fills / fields that should be filled.
- Miss rate = missed / fields that should be filled.
- Wrong-fill rate = wrong fills / fields the tool filled.
- Report all three for the tool and for the baseline, overall and by field type (name, contact, work history, education, free-text questions, legal and demographic).
- Time per application, in seconds, from page load to a form ready to submit, for tool, baseline and manual entry.

**Uncertainty.** Fields within one form are not independent, so resample forms, not fields, when computing intervals.
- 95% confidence intervals from a form-level bootstrap (10,000 resamples) for each rate.
- Paired comparison with the baseline on the same forms: report the difference in accuracy with its 95% interval.
- Time saved: at least 20 timed applications per condition, reported as median and 95% interval, with the number of applications shown.
- Report n (forms and fields) next to every number.

**AI matching.** Run the pattern-only mode and the AI-matching mode as separate rows, so the gain from the optional AI step is visible. Record the model name and date.

**Reproducibility.**
- Run offline against the saved form snapshots with a script, with the extension version (commit hash) and Chrome version recorded.
- Commit the form list, labels, raw per-field outcomes (CSV) and the analysis script.
- Rerun on every pattern change and keep the history of results.
- Live-site checks are repeated on a schedule, since forms change; report the date of each run.

**Done when.** A results file in the repo gives accuracy, miss rate and wrong-fill rate with intervals on a held-out set, next to the Chrome autofill baseline, and the timing study has been run. That would move the status to `full`.

## Limits of what's measured

- The 1300 cases check that a field label maps to the expected field type. They do not measure whether the page ended up with the correct value after a real fill.
- The repo reports no fill-accuracy rate, no miss rate, no wrong-fill rate and no comparison with Chrome's built-in autofill.
- The patterns were written and fixed against the same site labels used in the tests, so those results are not held-out.
- No timing or time-saved data is reported.
- The README gives "46 job sites" while a comment at the top of test.js refers to "25 sites"; the test file was not run here, so the two numbers are not reconciled.
- Nothing was run for this study; every figure above comes from the README text.

[Source repo](https://github.com/sandeepvijayarao09/autofill-pro)
