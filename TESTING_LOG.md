# TechSpec – Testing Log

## 1. Project Information

- **Project:** TechSpec – Technical Specialization Expert System
- **Testing Component:** Path Testing Lab
- **Purpose:** Evaluate the scoring algorithm and specialization weights using synthetic student profiles.
- **Number of Specializations:** 8
- **Number of Test Scenarios:** 8
- **Testing Date:** November 24, 2026

### Tested Specializations

| Code | Specialization |
|---|---|
| AI | Artificial Intelligence |
| DS | Data Science |
| CY | Cybersecurity |
| SE | Software Engineering |
| WD | Web Development |
| MD | Mobile Development |
| NW | Computer Networks |
| CL | Cloud Computing |

---

## 2. Testing Methodology

The Path Testing Lab uses eight synthetic evidence profiles.

Each profile represents a student with strong interests in one expected specialization.

The testing process:

1. Create a synthetic student profile.
2. Assign evidence strengths to selected properties.
3. Calculate scores for all eight specializations.
4. Calculate specialization coverage.
5. Select the specialization with the highest score.
6. Compare the actual result with the expected result.

**Important:** These tests evaluate the scoring algorithm and knowledge-base weights. They do not simulate the complete adaptive questioning process.

### Evaluation Metric

Accuracy is calculated as:

Accuracy = (Passed Tests / Total Tests) × 100

A test passes when the highest-ranked specialization matches the expected specialization.

---

# 3. Version 1 – Initial Scoring Algorithm

## 3.1 Implementation

The first scoring algorithm calculated the weighted average using only the observed properties.

The denominator was:

`total_observed_weight`

Only properties with available evidence contributed to the denominator.

## 3.2 Test Results

<escape>| Expected | Actual | Actual Score | Coverage | Result |
|---|---|---:|---:|---|
| AI | SE | 100% | 14.29% | Fail |
| DS | DS | Not recorded | Not recorded | Pass |
| CY | MD | 88.89% | 16.67% | Fail |
| SE | AI | 100% | 38.10% | Fail |
| WD | DS | 100% | 11.76% | Fail |
| MD | AI | 100% | 19.05% | Fail |
| NW | AI | 100% | 4.76% | Fail |
| CL | AI | 100% | 14.29% | Fail |</escape>

## 3.3 Overall Results

| Metric | Result |
|---|---:|
| Total Tests | 8 |
| Passed | 1 |
| Failed | 7 |
| Accuracy | 12.5% |

## 3.4 Identified Problems

### A. Score Inflation

Several specializations received 100% despite having very low coverage.

For example, in the AI scenario, multiple unrelated specializations achieved 100% with coverage values as low as approximately 5%.

### B. Weak Specialization Discrimination

The algorithm could not reliably distinguish between specializations with overlapping properties.

### C. Insufficient Evidence Penalty

The scoring algorithm did not sufficiently account for the fact that many relevant properties had not yet been evaluated.

## 3.5 Root Cause

The denominator included only observed property weights.

Consequently, a specialization could obtain a very high score from a small number of matching properties.

## 3.6 Decision

**Version 1 was rejected.**

The scoring denominator needed to account for all relevant properties of each specialization.

---

# 4. Version 2 – Full-Weight Denominator

## 4.1 Implementation

The scoring algorithm was modified to use the total possible weight of all relevant properties.

The denominator became:

`total_possible_weight`

Properties without evidence contributed zero to the weighted sum but remained included in the denominator.

This change reduced the score inflation observed in Version 1.

## 4.2 Test Results

| Expected | Actual | Result |
|---|---|---|
| AI | DS | Fail |
| DS | DS | Pass |
| CY | NW | Fail |
| SE | SE | Pass |
| WD | WD | Pass |
| MD | MD | Pass |
| NW | NW | Pass |
| CL | CL | Pass |

## 4.3 Overall Results

| Metric | Result |
|---|---:|
| Total Tests | 8 |
| Passed | 6 |
| Failed | 2 |
| Accuracy | 75% |

## 4.4 Identified Problems

Version 2 significantly improved the test accuracy.

However, two classification errors remained.

### A. Artificial Intelligence vs. Data Science

Expected: Artificial Intelligence

Actual: Data Science

| Specialization | Score | Coverage |
|---|---:|---:|
| Data Science | 64.71% | 70.59% |
| Artificial Intelligence | 58.73% | 61.90% |

The Data Science scenario was correctly classified, but the AI scenario was classified as Data Science.

The two specializations share several properties, including mathematics, statistics, algorithms, and data analysis.

The current weights and evidence distribution did not sufficiently distinguish between them.

### B. Cybersecurity vs. Computer Networks

Expected: Cybersecurity

Actual: Computer Networks

| Specialization | Score | Coverage |
|---|---:|---:|
| Computer Networks | 49.02% | 58.82% |
| Cybersecurity | 43.33% | 50% |

The evidence included security, technical investigation, networking, and automation.

These properties overlap between cybersecurity, networking, and cloud computing.

Computer Networks received a higher score because its coverage and weighted evidence were higher.

## 4.5 Root Cause

The algorithm combined evidence strength and evidence coverage in one score.

Missing evidence reduced the final score, but this also made the ranking sensitive to differences in specialization coverage.

## 4.6 Decision

**Version 2 was the best-performing version so far.**

It was retained as the baseline for further development, but the AI/DS and CY/NW classification problems remained unresolved.

---

# 5. Version 3 – Fit Score Only

## 5.1 Implementation

The scoring algorithm was modified again.

The denominator was changed back to the sum of observed property weights.

The intention was to calculate compatibility using only the properties for which evidence was available.

The resulting score was interpreted as:

`Fit Score`

Coverage continued to be calculated separately.

## 5.2 Test Results

| Expected | Actual | Result |
|---|---|---|
| AI | SE | Fail |
| DS | DS | Pass |
| CY | MD | Fail |
| SE | AI | Fail |
| WD | DS | Fail |
| MD | AI | Fail |
| NW | AI | Fail |
| CL | AI | Fail |

## 5.3 Overall Results

| Metric | Result |
|---|---:|
| Total Tests | 8 |
| Passed | 1 |
| Failed | 7 |
| Accuracy | 12.5% |

## 5.4 Identified Problems

### A. Overestimated Fit Scores

Multiple specializations received 100% despite having very low coverage.

For example:

- In the SE scenario, all eight specializations received 100%.
- In the MD scenario, all eight specializations received 100%.
- In the NW scenario, AI and DS received 100% despite coverage values below 6%.

### B. Insufficient Evidence Was Ignored

A specialization could receive a perfect Fit Score based on a small number of matching properties.

The score did not indicate whether enough evidence had been collected to justify the result.

### C. Incorrect Rankings

The algorithm frequently ranked specializations with limited evidence above the expected specialization.

## 5.5 Root Cause

Fit Score alone is insufficient for ranking specializations.

It measures compatibility among observed properties but does not account for the amount of evidence collected.

A high compatibility score does not necessarily indicate a reliable recommendation.

## 5.6 Decision

**Version 3 was rejected as a standalone ranking algorithm.**

Fit Score can still be useful as an independent metric, but it should not be used alone to determine the final specialization ranking.

---

# 6. Comparison of All Versions

| Metric | Version 1 | Version 2 | Version 3 |
|---|---:|---:|---:|
| Passed Tests | 1 | 6 | 1 |
| Failed Tests | 7 | 2 | 7 |
| Accuracy | 12.5% | 75% | 12.5% |
| Scoring Approach | Observed weights | All relevant weights | Observed weights |
| Coverage Effect | Implicit | Included in score | Separate |
| Decision | Rejected | Best baseline | Rejected alone |

## Accuracy Comparison

- Version 1: 12.5%
- Version 2: 75%
- Version 3: 12.5%

Version 2 improved accuracy by 62.5 percentage points compared with Versions 1 and 3.

---

# 7. Overall Engineering Analysis

The three experiments revealed an important design issue.

A single score cannot adequately communicate all the information needed to evaluate a specialization.

The system needs to distinguish between:

### 1. Fit Score

Measures how strongly the observed evidence matches a specialization.

### 2. Coverage

Measures how much of the specialization's relevant property weight has been evaluated.

### 3. Confidence

Estimates whether the collected evidence is sufficient and diverse enough to support a reliable recommendation.

These metrics should be calculated and presented separately.

A high Fit Score with low Coverage should not automatically result in a highly confident recommendation.

---

# 8. Planned Improvements – Version 4

The next version will investigate a combined evaluation model.

## Proposed Metrics

| Metric | Purpose |
|---|---|
| Fit Score | Measure compatibility with observed evidence |
| Coverage | Measure evidence completeness |
| Confidence | Estimate recommendation reliability |
| Overall Score | Combine compatibility and coverage for ranking |

## Proposed Overall Score

A possible starting formula is:

`Overall Score = Fit Score × (Coverage / 100)`

This formula is mathematically equivalent to the full-weight approach used in Version 2, but it makes the contribution of each component explicit.

It is a proposed model and must be tested before adoption.

## Planned Investigation

1. Separate Fit Score from Coverage.
2. Investigate how both metrics should affect specialization ranking.
3. Develop a confidence measure based on evidence quantity and diversity.
4. Improve discrimination between AI and Data Science.
5. Improve discrimination between Cybersecurity and Computer Networks.
6. Run all eight synthetic scenarios again.
7. Compare Version 4 with the previous versions.

## Files That Should Remain Unchanged During the Next Experiment

Until the new scoring model is evaluated:

- `knowledge_base.json`
- `questions.json`

This will help isolate scoring changes from knowledge-base and question-design changes.

---

# 9. Development Status

| Component | Status |
|---|---|
| Knowledge Base | Implemented |
| Question Bank | Implemented |
| Evidence Processor | Implemented and tested |
| Adaptive Engine | Implemented and basic tests passed |
| Inference Engine | Implemented; calibration still requires review |
| Explanation Facility | Implemented and tested |
| Streamlit Interface | Implemented |
| Path Testing Lab | Implemented |
| Scoring V1 | Rejected |
| Scoring V2 | Best baseline |
| Scoring V3 | Rejected as standalone ranking |
| Scoring V4 | Planned |

---

# 10. Testing History

| Version | Main Change | Accuracy | Decision |
|---|---|---:|---|
| V1 | Observed-weight denominator | 12.5% | Rejected |
| V2 | Full possible-weight denominator | 75% | Retained as baseline |
| V3 | Fit Score using observed weights | 12.5% | Rejected as standalone ranking |
| V4 | Separate fit, coverage, and confidence | Pending | Planned |

**Last Updated:** November 24, 2026

**Current Best Baseline:** Version 2

**Next Objective:** Develop and evaluate Version 4 without changing the knowledge base or question bank during the initial experiment.

# 11. Version 4 – Separated Scoring Metrics

## Implementation

Version 4 separates the scoring system into three metrics:

- Fit Score: Compatibility with observed evidence.
- Coverage: Percentage of relevant specialization weights covered by evidence.
- Overall Score: Combined compatibility and coverage.

Formula:

Overall Score = Fit Score × (Coverage / 100)

The existing calculate_specialization_score() function
was preserved for backward compatibility.

## Unit Testing

| Test | Result |
|---|---|
| Empty Profile | Passed |
| Evidence Interpretation | Passed |
| Fit Score | Passed |
| Coverage | Passed |
| Overall Score | Passed |
| Unknown Properties | Passed |
| Inference with Empty Evidence | Passed |
| Ranking Consistency | Passed |
| Score Boundaries | Passed |
| Explanation Facility | Passed |

## Path Testing Results

| Metric | Result |
|---|---:|
| Total Tests | 8 |
| Passed | 6 |
| Failed | 2 |
| Accuracy | 75% |

## Failed Scenarios

1. Artificial Intelligence was classified as Data Science.
2. Cybersecurity was classified as Computer Networks.

## Conclusion

Version 4 reproduced the Version 2 ranking behavior.

Separating Fit Score, Coverage, and Overall Score improved
the clarity and maintainability of the scoring architecture
without changing the ranking results.

Version 4 is retained as the current baseline.

## Next Step

Investigate specialization discrimination, particularly:

- Artificial Intelligence vs. Data Science.
- Cybersecurity vs. Computer Networks.

Do not modify the scoring formula until the causes
of these classification errors are understood.

## Rule Calibration and Coverage Testing

**Date:** November 24, 2026

### Changes
- Updated all 24 inference rules.
- Calibrated evidence thresholds to the adaptive evidence scale (1–3).
- Preserved the existing specialization and property structure.

### Test Results
- Knowledge Base Loading: Passed
- Inference Engine Unit Test: Passed
- Scoring Tests: Passed
- Explanation Tests: Passed
- Rule Coverage Test: 8/8 Passed (100%)

### Coverage
All eight specializations were correctly identified
in their corresponding synthetic test scenarios.

### Notes
The coverage test uses controlled synthetic profiles.
Its 100% result does not represent real-world
recommendation accuracy.
