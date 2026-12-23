# Regional agreements and negotiating histories

This research module records dated changes in trade arrangements across a fixed sample of 48 economies and regional organisations. The first snapshot is 31 May 2019. The last is 23 December 2026. All dates use the calendar of the reporting source.

## Reproduce

Use Python 3.10 or later. No third-party packages, network requests or credentials are required. The first command runs consistency checks. The second also writes the pair-by-date panel and a source-linked JSON ledger to a fresh directory.

```sh
python -B research/network/network.py
python -B research/network/network.py network-results
```

The sample includes ASEAN (AS), the EAEU (EA) and the EU (EU) as separate entities. These are local identifiers. The panel covers 1,128 unordered pairs at nine dates. Membership changes outside the sample are recorded as context. The calculator and the earlier [application timing experiment](../validation/README.md) are independent.

| Date | Pairs with recorded coverage | With two or more routes | Operating routes summed across pairs |
|---|---:|---:|---:|
| 2019-05-31 | 219 | 27 | 248 |
| 2019-12-31 | 221 | 27 | 250 |
| 2020-12-31 | 239 | 42 | 284 |
| 2021-12-31 | 247 | 46 | 297 |
| 2022-12-31 | 273 | 100 | 394 |
| 2023-12-31 | 283 | 128 | 439 |
| 2024-12-31 | 284 | 129 | 441 |
| 2025-12-31 | 284 | 129 | 443 |
| 2026-12-23 | 288 | 129 | 447 |

These counts describe this reconstruction under the rules below. A missing record can reflect a gap in collection. Counts provide no estimate of trade utilisation or political influence.

## Coding

- Each instrument keeps an identity through time. The ledger maps instrument IDs to affected pairs. A multilateral agreement can affect many pairs. Counting these as independent negotiations would inflate evidence. A succession event such as NAFTA to USMCA closes the earlier path.
- The active count covers reciprocal preferential routes coded A (in force), V (provisional application) or J (partial withdrawal of concessions with residual coverage). Both broad and specifically tagged limited arrangements are included. A separate T flag records the India–Pakistan trade interruption without declaring a treaty exit. Each projection records the last dated observation, including cases with no recent update.
- In the network, two participants in the same plurilateral agreement receive an inferred link on the later of two start dates, unless a counterpart exception applies. In bloc agreements, external partners connect to the organisation. Separate mediated paths allow exploration at member level. Internal ASEAN goods relations use a common group date. Member dates for four external ASEAN agreements are observations by the baseline only.
- RCEP uses a 14-member projection plus China, Singapore and Viet Nam paths with Myanmar where at least one direction is documented. Korea, Japan and New Zealand have separate non-application evidence. The remaining eight Myanmar paths are unresolved. The 2023 Viet Nam amendment is retrospective. The dataset reconstructs legal timing with later information.
- The main panel excludes unilateral preferences, compacts, digital-only and framework instruments, and candidate accessions. Proposals without a sufficiently defined participant set remain unprojected. Dates of precision YYYY or YYYY-MM take effect in the panel only by the end of the interval. Individual records can be stale.
- H, D and W identify the last observed interruption, discontinuation or non-participation. A paused episode can resume. X identifies replacement. A proposal with no update receives no inferred failure date. The full event history is available in ledger.json even when later entry appears in the panel.
- Each ledger event lists a date, a stage and source keys. Sources are linked in the same JSON file. The cut is retrospective. Treat it as development data. The eligibility rules and missing evidence preclude a claim of exhaustive coverage.

## Provenance and updating

[ADB ARIC](https://aric.adb.org/database/fta-status) supplies 205 candidate records. The registry stores selected dates and public-source links. A numerical ID is a local identifier within this frozen extract. [WTO RTA-IS](https://rtais.wto.org/ui/PublicAllRTAList.aspx), depositaries, customs notices and government communications provide corrections and additions. ADB's summary can predate an official event. In particular, see Canada–Indonesia, the separate India–New Zealand mandates, Pacific membership cohorts and successive EU trade mandates. The code records the overrides above the projection functions.

To extend the series, preserve the current files as a dated vintage. Add a source, append a dated transition or a separate mandate, document applicability exceptions, and check dates and coverage before revising the expected totals. Keep blank pairs distinct from documented absences. For any forecast, assemble a separate dataset of observations known at the forecast origin.
