# ADC characterization: engineering progress and measurement handoff

**Status checkpoint: 21 December 2026.** Standalone four-input ADC / ILA project; not the ADC–VDIF recorder.

This public documentation records the workflow and qualitative progress only. New numerical bench results, captures, lab-specific implementation changes, build products and detailed internal evidence remain local until applicable publication clearance is established. No IEEE conformance, deployment or scientific signoff is claimed.

## Work completed locally

- Established the corrected two-ILA baseline and exercised all four logical channels (see the existing November validation reports).
- Exercised independent converter test patterns with complete capture windows, status checks and sample-counter continuity.
- Performed a common input-delay sweep in diagnostic firmware, reviewed the observed passing window and retained the baseline setting provisionally.
- Restored the original normal-acquisition image with matching probe file and provenance checks; reviewed the two independent ILA captures.
- Collected terminated-input noise records, independently checked RMS and spectral analysis, and made a controlled Ethernet-connected/disconnected comparison.
- Completed local connector mapping, a two-level frequency-response pilot, a terminated-input offset/noise comparison, and a single-driven-input leakage pilot. Independently rechecked accepted captures; rejected runs remain separate. These are system-path engineering measurements, not calibrated converter specifications.
- Preserved prior evidence separately from new runs. The normal release and public source snapshot have not been replaced by the experimental diagnostic implementation.

- Reviewed a targeted baseline/candidate hardware comparison and rollback. The later measurements use the known-working baseline; a functional A/B result does not transfer calibration or qualify the candidate for production.
- Expanded sequential single-input dynamic measurements across multiple frequencies at recorded source settings, compared record-to-record repeatability and retained previous accepted conditions separately.
- Reviewed partial-range sine code-density screens, relative gain/offset, directed leakage, within-domain phase, and a controlled restart. These are bounded engineering observations only.
- Investigated an upper-band monitor-amplitude discrepancy using a direct matched-load reference, termination substitution and finer frequency steps. The affected higher-level capture remains on hold when its verified voltage-reference screen fails. Scope-only observations are not new ADC captures.
- Consolidated the local handoff with calculated indicators, plots, provenance and open qualification gates. Detailed bench results remain in the authorized review material.

## Operating-level sweep closure and weak-signal pilot

The existing operating-level dynamic sweep is closed as an engineering work package by the repository owner. Retain the earlier accepted frequency/level conditions and the held upper-band condition as distinct evidence; do not repeat the whole sweep solely to change its status. Near-full-scale dynamic qualification and a calibrated input-plane reference remain open where required by acceptance criteria.

The next work package is a descending-source-level known-tone acquisition screen. Use the verified baseline, RF-off references and a strong-tone anchor to establish the fitted frequency, then freeze the frequency when assessing weak captures. Compare independently acquired weak records to RF-off fitted amplitude and residual noise; do not search the noise spectrum for an apparent best-fit tone. Record source settings separately from input-plane power. A provisional detection screen does not establish an absolute sensitivity, false-alarm rate or transient detection threshold. Treat this as planned until hardware evidence is reviewed.

## Characterization checklist (IEEE 1241-oriented)

| Task | Status |
| --- | --- |
| Frequency/test planning | Prepared |
| Digital link patterns | Local engineering evidence collected |
| Input-delay margin | Local common-setting sweep reviewed |
| Connector-to-logical-channel mapping | Local mapping reviewed |
| Terminated-input noise | Measured locally; interpretation and uncertainty remain |
| SNR, SINAD, THD, SFDR, ENOB | Expanded sequential multi-frequency pilot reviewed at applied levels; near-full-scale qualification open |
| Gain and offset | Relative response and digital offset reviewed; absolute calibration open |
| DNL, INL, missing codes | Partial-range grouped code-density screen reviewed; per-code full-range qualification open |
| Analog bandwidth | System-path response and finer scope-only upper-band sweep reviewed; disputed reference and calibrated bandwidth open |
| Clock/aperture jitter | Noise-equivalent calculation only; independent jitter measurement open |
| Crosstalk | Directed single-input leakage screens reviewed; uncertainty and calibrated isolation open |
| Channel matching | Combined-path amplitude and within-domain phase reviewed; de-embedding and cross-domain timing open |
| Generator purity | Limited source-path harmonic screen reviewed; independent source/instrument qualification open |
| Separate-day repeatability | Bounded repeated measurements and controlled restart reviewed; qualified near-full-scale and long-term repeatability open |
| Final results and uncertainty report | Local engineering handoff completed; scientific uncertainty budget and acceptance decision open |

## Remaining measurement sequence (conditional on acceptance scope)

1. Record board revision, safe input range, source/load settings, physical connector, instrument calibration and capture identity. With the generator output disabled, change only the intended input connection.
2. Reuse accepted connector mapping and capture evidence unless a configuration change requires revalidation.
3. Qualify the source and input voltage before extending the existing dynamic pilot to calibrated levels; avoid calling a source-limited result ADC-only performance.
4. Collect adequate code-density records for gain, offset, DNL and INL; report coverage and uncertainty. Never exceed the verified safe input rating.
5. Sweep analog bandwidth using measured input amplitude. Measure crosstalk and within-domain matching; cross-domain absolute timing needs independent synchronization evidence.
6. Reuse existing controlled-restart and independent-repeat evidence. If qualification requires additional evidence, agree on acceptance limits and collect only the missing conditions. Record uncertainty, deviations and limitations.

## Evidence and review gates

Retain matched firmware/probe identities, immutable capture hashes, run setup notes, schema and counter/status checks, analyzer version and machine-readable outputs. Compare finite observed mismatch counts rather than claim a BER guarantee. A common delay sweep is not a per-lane calibrated eye; periodic patterns cannot uniquely prove every permutation or sample slip. Two independent ILA records are not simultaneous four-channel sampling.

When comparing sessions, separate changes in stimulus level from changes in hardware initialization or environment. A reduction in a spectral feature does not identify its physical source. For leakage, report the observed tone ratio and the measurement floor, rather than treating a small victim-channel estimate as certified isolation.

Keep unresolved timing/CDC findings, intermittent debug connectivity and analog interference as separate engineering risks. Do not reopen RTL or reroute without a concrete defect relevant to the measurement. See [digital pattern protocol](DIGITAL_PATTERN_VALIDATION_PROTOCOL.md), [November four-channel validation](FOUR_CHANNEL_VALIDATION_20261112.md) and [experimental alignment report](SINGLE_ILA_8CYCLE_ALIGNMENT_20261112.md).

## Firmware-candidate qualification protocol

Use this as a general checklist for any future initialization or capture firmware change. It is not a report of a new build or measurement.

- Keep the known-working bitstream and matching probe file unchanged; record their file identities separately from those of the candidate.
- Review the exact changed source and verify reset/restart behavior in simulation before implementation. Track the expected transaction sequence, frame boundaries and reset-state behavior.
- Review routed timing by path class, not only the global worst slack. In particular, distinguish ADC input timing from internal debug-memory timing. An unconstrained output is not a demonstrated passing interface.
- For an external timing assessment, account for source clock insertion, data-path delay, sampling edge, board propagation and uncertainty. A sensitivity sweep with widened input delays is not a measured board timing budget.
- Prepare a matching bitstream/probe pair from the reviewed implementation. Confirm the device and debug-core identity before any capture.
- Use a targeted comparison of the known-working and candidate images under one unchanged, previously qualified stimulus fixture. Verify data schema, counter continuity, status, raw-to-signed mapping and repeatability. Keep independent ILA triggers explicitly separate.
- If a test fails, stop and check instrument settings, cables, termination and firmware identity before repeating measurements. Retain failed evidence and keep the tested baseline available for rollback.
- Distinguish engineering functional qualification from calibrated converter characterization and production signoff. A new image must not silently inherit the earlier image's measured performance.

Publication gate: obtain applicable clearance before releasing new measurement tables, raw data, diagnostic RTL, bitstreams or lab-specific reports. This document does not authorize their release.
