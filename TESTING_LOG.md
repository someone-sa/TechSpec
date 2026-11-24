# TechSpec – Testing & Development Log

## 1. Project Information

- **Project:** TechSpec – Technical Specialization Expert System
- **Testing Component:** Path Testing Lab
- **Testing Type:** Synthetic Evidence Testing
- **Knowledge Base:** knowledge_base.json
- **Scoring Engine:** scoring.py

---

## 2. Baseline Test – Version 1

**Date:** 24 November 2026

**Objective:**

Evaluate whether the scoring engine can correctly identify the intended specialization from synthetic student evidence profiles.

**Test Coverage:**

Eight specializations were tested:

1. Artificial Intelligence (AI)
2. Data Science (DS)
3. Cybersecurity (CY)
4. Software Engineering (SE)
5. Web Development (WD)
6. Mobile Development (MD)
7. Computer Networks (NW)
8. Cloud Computing (CL)

### 2.1 Test Results

| Expected Specialization | Actual Result | Score | Status |
|---|---|---:|---|
| AI | Software Engineering | 100% | Failed |
| DS | Data Science | — | Passed |
| CY | Mobile Development | 88.89% | Failed |
| SE | Artificial Intelligence | 100% | Failed |
| WD | Data Science | 100% | Failed |
| MD | Artificial Intelligence | 100% | Failed |
| NW | Artificial Intelligence | 100% | Failed |
| CL | Artificial Intelligence | 100% | Failed |

**Note:** The displayed score is the score of the actual predicted specialization, not necessarily the expected specialization.

### 2.2 Overall Results

- Total tests: 8
- Passed: 1
- Failed: 7
- Accuracy: 12.5%

### 2.3 Observed Problems

**Problem 1 – Score Inflation**

Several specializations received 100% scores despite having very low evidence coverage.

Example:

- Software Engineering: 100% score, 14.29% coverage.
- Web Development: 100% score, 5% coverage.

**Problem 2 – Weak Specialization Discrimination**

The engine frequently selected specializations that were not the intended results.

Examples:

- AI scenario → Software Engineering.
- Cybersecurity scenario → Mobile Development.
- Software Engineering scenario → AI.
- Mobile Development scenario → AI.

**Problem 3 – Shared Properties**

Several specializations share common properties, which can make distinguishing them difficult.

Examples:

- AI and Data Science.
- Cybersecurity and Computer Networks.
- Software Engineering, Web Development, and Mobile Development.
- Computer Networks and Cloud Computing.

**Problem 4 – Insufficient Evidence Coverage**

The current scoring approach can produce high scores even when only a small proportion of a specialization's relevant properties has been observed.

---

## 3. Root Cause Analysis

The initial investigation identified a problem in:

`scoring.py` → `calculate_specialization_score()`

The original calculation divides the weighted evidence sum by the sum of observed weights only.

Consequently, missing evidence does not reduce the score.

This can inflate scores and produce misleading rankings.

---

## 4. Planned Improvements

The following improvements have been identified:

1. Modify the scoring denominator to include all relevant specialization weights.
2. Re-run all eight synthetic path tests.
3. Evaluate the distinction between closely related specializations.
4. Review the knowledge-base weights if failures remain.
5. Review the synthetic test scenarios to ensure that each represents a sufficiently distinctive profile.
6. Test the adaptive question-selection engine separately from the scoring engine.
7. Re-evaluate early stopping conditions.

---

## 5. Development Status

| Item | Status |
|---|---|
| Path Testing Lab | Implemented |
| Initial baseline testing | Completed |
| Score inflation identified | Confirmed |
| Scoring correction | Proposed, not yet applied |
| Second testing round | Pending |
| Knowledge-base review | Pending |
| Adaptive engine testing | Pending |

---

## 6. Testing History

| Version | Description | Passed | Failed |
|---|---|---:|---:|
| V1 | Initial synthetic path testing | 1/8 | 7/8 |
| V2 | Pending scoring correction | — | — |

**Important:** V1 represents the original baseline. Its results must remain unchanged in this document so that future improvements can be compared against the original system.