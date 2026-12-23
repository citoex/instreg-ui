# From signature to application

An empirical test for institutional regionalism, version 0.1.0, reviewed on 23 December 2026. This directory is separate from the React calculator. The experiment reads [Affinity.csv](../../src/data/Affinity.csv), verifies the pinned bytes and compares all rows with the [JavaScript table](../../src/data/Affinity.js) used by the app. It evaluates the historical ranking only. The original support and competing-initiative percentages have different meanings and are outside the probability comparison.

## Run locally

From the repository root, use a recent Node.js release with the built-in test runner. Tested on Node 24. No package install, web server, credentials or network connection is required.

```sh
node --test research/validation/test.cjs
node research/validation/model.cjs
node research/validation/build.cjs Instreg_Validation.html
```

Open the generated file locally. Choose a horizon and an agreement, inspect partner dates, or export the records as CSV. Use a fresh destination filename for each build. The builder refuses to replace an existing file. For a machine-readable report, run `node research/validation/model.cjs --json`.

- [Evidence and public sources](evidence.json) define the signing rosters, commencement dates, source conflicts, legal triggers and two forward checks.
- [Model](model.cjs) contains the calculations. [Tests](test.cjs) cover missing observations, deadlines, duplicate identities, information leakage, rankings, treaty families, consent rules and future cases.
- [Display template](viewer.html.in) and [builder](build.cjs) turn the same output into a self-contained viewer. The export uses two-letter country codes. The historical table excludes some partners. Missing values stay missing.

## Questions and units

The estimated event is legal application of the specified instrument to a focal economy and partner within H calendar months of both signatures. A pair receives one record per instrument. Ratification, tariff preferences for a particular shipment, actual trade and political support are distinct outcomes. We use 24 months for the primary exercise. Results at 12, 18 and 36 months expose the effect of this choice.

The historical date limit is 30 June 2020. Four Australian comparisons have complete 24-month observation by then. The later rosters become known at signature. Follow-up ends on 23 December 2026 or an earlier documented bound. This is a retrospective reconstruction from public records, including later registers. It is not a forecast recorded in 2020. No claim is made that the selected episodes exhaust the region.

| Signed instrument | Focal economy | Signature | Timely at 24 months | Role |
|---|---|---|---:|---|
| AANZFTA | Australia | 27 Feb 2009 | 10/11 | History |
| Original TPP | Australia | 4 Feb 2016 | 0/11 | History |
| PACER Plus | Australia | 14 Jun 2017, Vanuatu on 7 Sep | 0/10 | History |
| Original CPTPP | Australia | 8 Mar 2018 | 6/10 | History |
| RCEP | Japan | 15 Nov 2020 | 11/14 | Test |
| Pacific Alliance–Singapore | Singapore | 26 Jan 2022 | 0/4 | Test |
| UK accession to CPTPP | United Kingdom | 16 Jul 2023 | 9/11 | Test |

A later start counts as zero only for the specified deadline. A missing event requires documented observation through the deadline before receiving zero. A cohort with incomplete follow-up is withheld as a whole. PACER Plus entered into force after the freeze, yet the 24-month window had already closed. Singapore's Pacific Alliance agreement first applied in May 2025, beyond even the 36-month window. The table counts 71 partner records, with seven instruments and fewer independent treaty families. Japan's treatment of Myanmar is specific to Japan.

## Probability and ordering

The baseline is the mean timely fraction across earlier instruments, each receiving one vote. At 24 months the value is (10/11 + 0 + 0 + 6/10) / 4 = 83/220. The candidate separates the share of earlier instruments with any timely link from the partner's timely frequency among those active instruments where the partner was observed. Multiply these two rates. Fall back to the baseline when the history is empty. This is a deliberately simple transfer assumption across different focal economies. Five of 29 test records require the fallback. No coefficient was fitted to the test outcomes.

The Brier score averages squared probability errors within each instrument, then averages over instruments. Smaller is better. A constant 0.5 yields 0.25. For the ranking comparison use all pairs consisting of one timely partner and one later partner in the same instrument. Award one for correct order, half for a tie, zero otherwise. The mean is the area under the ROC curve (AUC). Higher is better. A single outcome class provides no ordering test.

| Result at 24 months | Baseline Brier | Partner Brier | 2019 affinity AUC | Partner AUC |
|---|---:|---:|---:|---:|
| RCEP | 0.3352 | 0.3063 | 0.8182 | 0.5152 |
| Pacific Alliance–Singapore | 0.1423 | 0.0981 | — | — |
| UK accession | 0.3432 | 0.4557 | 0.9722 | 0.2222 |
| Equal weight per instrument | 0.2736 | 0.2867 | — | — |

The candidate loses overall despite smaller errors on two instruments. For UK accession, removing the original TPP and CPTPP from the history to avoid family overlap reverses the overall result to 0.2528 versus 0.2213. Removing the earlier CPTPP alone also reverses the comparison. The historical trade ranking merits replication. Two informative groups cannot support a general accuracy claim. The 2019 table is never used to fit pre-2019 outcomes.

## Dates and interpretation

The primary UK dates follow the UK trading schedule and the parliamentary record. The New Zealand depositary table reviewed for this study gives later Australian and Brunei dates. Substituting both reduces the UK figure from 9/11 to 8/11 and the original ranking AUC to 0.8125. Alternative dates are retained explicitly. For original CPTPP dates, Japan Customs and the depositary agree on Peru in September 2021. The ten-day DFAT difference is immaterial for the historical windows.

For the conditional rule checks, the observed political acts are inputs. Add the treaty delay to the qualifying threshold date, after any waiting period. The replay covers the observed branch of each clause. RCEP uses separate approval pools. The Pacific Alliance calculation uses Chile's ratification date as a proxy for receipt of the relevant notice. UK accession uses the 15-month fallback. All three calculations reproduce the reported first dates. These are consistency checks. No model predicted political acts from the text.

For a pool requiring k of n approvals, n − k + 1 refusals suffice to block a fully willing pool. If only m approvals are recorded, withholding m − k + 1 of those approvals would delay the observed opening, with all other actions held fixed. Mandatory participants remain separate. The 625-day UK difference holds actual notification dates fixed under a hypothetical unanimity rule. It cannot identify a causal change in negotiating behaviour.

## Forward record

The published 180-day schedule for the ASEAN digital agreement implies 13 May 2027, subject to the final text and official confirmation. Separately, follow three CPTPP working groups opened on 27 November 2026 through 27 November 2028. The frozen ranking puts the Philippines ahead of Indonesia for a proposed test of time to protocol signature. Keep the UAE in the cohort without imputing a rank. A same-day signature is a tie. If neither signs by the deadline the ordering is unresolved. This tests an earlier stage and remains separate from the application scores.

To extend the evidence, retain the original dated file, identify the new source and observation period, and rerun the sensitivity checks. Keep a distinct record of what was knowable on the forecast date. When observations accumulate, compare whole treaty families across time and record unresolved or abandoned negotiations before estimating launch-to-signature probabilities.
