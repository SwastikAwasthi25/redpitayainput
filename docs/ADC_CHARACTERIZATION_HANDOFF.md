# ADC characterization: engineering progress and measurement handoff

**Status checkpoint: 12 December 2026.** Standalone four-input ADC / ILA project; not the ADC–VDIF recorder.

This public documentation records the workflow and qualitative progress only. New numerical bench results, captures, lab-specific implementation changes, build products and detailed internal evidence remain local until applicable publication clearance is established. No IEEE conformance, deployment or scientific signoff is claimed.

## Work completed locally

- Established the corrected two-ILA baseline and exercised all four logical channels (see the existing November validation reports).
- Exercised independent converter test patterns with complete capture windows, status checks and sample-counter continuity.
- Performed a common input-delay sweep in diagnostic firmware, reviewed the observed passing window and retained the baseline setting provisionally.
- Restored the original normal-acquisition image with matching probe file and provenance checks; reviewed the two independent ILA captures.
- Collected terminated-input noise records, independently checked RMS and spectral analysis, and made a controlled Ethernet-connected/disconnected comparison.
- Preserved prior evidence separately from new runs. The normal release and public source snapshot have not been replaced by the experimental diagnostic implementation.

## Characterization checklist (IEEE 1241-oriented)

| Task | Status |
| --- | --- |
| Frequency/test planning | Prepared |
| Digital link patterns | Local engineering evidence collected |
| Input-delay margin | Local common-setting sweep reviewed |
| Connector-to-logical-channel mapping | Open |
| Terminated-input noise | Measured locally; interpretation and uncertainty remain |
| SNR, SINAD, THD, SFDR, ENOB | Formal multi-frequency/level tests open |
| Gain and offset | Open |
| DNL, INL, missing codes | Open |
| Analog bandwidth | Open |
| Clock/aperture jitter | Open |
| Crosstalk | Open |
| Channel matching | Open |
| Generator purity | Open |
| Separate-day repeatability | Open |
| Final results and uncertainty report | Open |

## Next measurement sequence

1. Record board revision, safe input range, source/load settings, physical connector, instrument calibration and capture identity. With the generator output disabled, change only the intended input connection.
2. Map each physical connector using a verified low-amplitude sine and observe all logical channels, leaving other inputs terminated.
3. Measure dynamic performance at low, middle and high frequencies and at documented signal levels. Characterize source purity independently; avoid calling a source-limited result ADC-only performance.
4. Collect adequate code-density records for gain, offset, DNL and INL; report coverage and uncertainty. Never exceed the verified safe input rating.
5. Sweep analog bandwidth using measured input amplitude. Measure crosstalk and within-domain matching; cross-domain absolute timing needs independent synchronization evidence.
6. Repeat representative measurements on a separate day after a controlled restart. Record uncertainty, deviations and limitations.

## Evidence and review gates

Retain matched firmware/probe identities, immutable capture hashes, run setup notes, schema and counter/status checks, analyzer version and machine-readable outputs. Compare finite observed mismatch counts rather than claim a BER guarantee. A common delay sweep is not a per-lane calibrated eye; periodic patterns cannot uniquely prove every permutation or sample slip. Two independent ILA records are not simultaneous four-channel sampling.

Keep unresolved timing/CDC findings, intermittent debug connectivity and analog interference as separate engineering risks. Do not reopen RTL or reroute without a concrete defect relevant to the measurement. See [digital pattern protocol](DIGITAL_PATTERN_VALIDATION_PROTOCOL.md), [November four-channel validation](FOUR_CHANNEL_VALIDATION_20261112.md) and [experimental alignment report](SINGLE_ILA_8CYCLE_ALIGNMENT_20261112.md).

Publication gate: obtain applicable clearance before releasing new measurement tables, raw data, diagnostic RTL, bitstreams or lab-specific reports. This document does not authorize their release.
