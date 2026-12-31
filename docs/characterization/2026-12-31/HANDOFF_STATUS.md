# Standalone four-input ADC — engineering handoff, 31 December 2026
**Acquisition/analysis phase handoff; not scientific or production sign-off.** Separate from ADC-VDIF/CAL10. No new board capture or firmware change for this handoff. Filter design/parts review handed to the collaborating researcher; T4/T5 remain on hold.

## Evidence map
| Work | Evidence / location | Status and limits |
|---|---|---|
| Digital capture and 14-bit integrity | [Baseline validation](../../FOUR_CHANNEL_VALIDATION_20261112.md); [digital validation protocol](../../DIGITAL_PATTERN_VALIDATION_PROTOCOL.md) | Exercised logical channels; no calibrated analog-performance inference from digital pass |
| IDELAY and single-ILA phase | [alignment report](../../SINGLE_ILA_8CYCLE_ALIGNMENT_20261112.md); [graph atlas and phase methodology](../2026-12-23/README.md) | Success in tested data; integer pipeline latency and fitted fractional phase are different from physical aperture skew; cable-swap and cross-pair validation still open |
| Original characterization and plots | [graph atlas](../2026-12-23/README.md), [acquisition map](../2026-12-23/ACQUISITION_MAP.csv), [methodology](../2026-12-23/METHODOLOGY.md) | 28 accepted 0 dBm conditions across 1–50 MHz, not full absolute calibration; 60 MHz 0 dBm incomplete |
| Weak signals | [graph atlas evidence](../2026-12-23/README.md) | −40 dBm detection at 10 MHz demonstrated on IN1/IN2 after operator label correction; IN3/IN4 not completed at that level; not calibrated sensitivity |
| Step86B and Step92 | [200 raw-capture handoff](../2026-12-28/raw_handoff/) | 90 Step86B + 100 original Step92A + 10 Step92B single-ILA CSVs |
| Step88 level sweep | [4 requested IN4 CSVs and capture-level metadata](../2026-12-21/Step88_IN4_raw/) | +7 dBm confirmed; +3/+5/+8 dBm inferred, not confirmed generator settings |
| T1A noise | [three diagnostic conditions](../2026-12-28/T1A_noise_diagnostics/) | 60 raw CSVs; damaged cap identified, replacement reduced IN4 noise; unresolved raw-noise gate, not full T1 acceptance |
| Step94 JTAG | [diagnostic results](../2026-12-29/JTAG94_and_T2_results.md), [40 B/C raw CSVs](../2026-12-28/JTAG94_trigger_diagnostics/) | Counter trigger 250 kHz did not pass raw 5.5-code gate; immediate 125 kHz not uniformly quieter. Repeatable acquisition-related interference supported, exact coupling mechanism unresolved |
| T2 source harmonics | [marker table and method](../2026-12-29/JTAG94_and_T2_results.md), [CSV](../2026-12-29/T2_marker_measurements.csv) | Manual marker readings, not exported analyzer traces; 1 MHz RBW affected targeted rechecks; source H2 comparison provisional |
| T3 fixed-source and matched controls | [results/graphs](../2026-12-30/T3/README.md), [accepted record metrics](../2026-12-30/T3/T3_accepted_records.csv), [raw index](../2026-12-30/T3/raw/RAW_INDEX.csv) | 80 accepted tone + 42 RF-off, zero rail clips on accepted tones; largest absolute code 4802; engineering acquisition complete |
| Filter candidate | [calculated BPF design](BPF/README.md) | Numerical ideal/finite-Q model only; no measured filter response or finalized BOM |

## Latest raw data publication
Local publication console recorded `ALL_166_RAW_CSVS_VERIFIED_IN_GIT_INDEX` and remote commit `65d9649a624df477672c21cfbc86071b82a2abad`. The repository tree contains 122 T3 raw waveform CSVs, 4 Step88 raw waveform CSVs and 40 Step94 B/C CSVs. T3/Step94 hashes matched acquisition records/manifests; Step88 checked reported extrema, format and capture length, with SHA-256 calculated at export (not an independent historical acquisition hash). Raw files and original capture paths retained. Use T3 condition field and RAW_INDEX.csv rather than original folder names; some original physical splitter labels were incorrect. No claim that every historical raw record on the lab laptop has been published.

## Summary of recent results
| f (MHz) | Source setting (dBm) | Splitters | Mean peak codes | Mean H2 dBc |
|---:|---:|---:|---:|---:|
| 5 | +7 | 0 | 4758.17 | −44.03 |
| 5 | +7 | 1 | 3245.79 | −44.76 |
| 5 | +7 | 2 | 2201.81 | −45.22 |
| 30 | +5 | 0 | 3499.87 | −53.63 |
| 30 | +5 | 1 | 2354.74 | −54.53 |
| 30 | +5 | 2 | 1590.96 | −54.78 |
| 5 | +3.60 | 0 (match one splitter) | 3218.51 | −46.48 |
| 5 | +0.50 | 0 (match two splitters) | 2254.56 | −47.97 |

Final RF-off largest per-record RMS 5.24 codes (rounded). Earlier anomalous noise is retained and does not pass all T1 gates. Source-only H2 at 5 MHz +7 dBm approximately −45.40 dBc and at 30 MHz +5 dBm approximately −49.25 dBc. The latter is low-margin. Matched controls show that amplitude is not the sole explanation for H2 changes. Source harmonics are a plausible contributor; generator, fixture and ADC harmonic phasors cannot be separated by subtracting dBc readings.

## Upper-band observations
Original fixture (generator, tee, scope and RP connected), operator-reported 51–60 MHz Vpp in mV:
51:404, 52:393, 53:377, 54:360, 55:342, 56:321, 57:299, 58:275, 59:248, 60:222.
The voltage falls when RP is connected; replacement cables and tee did not resolve it. With a 50-ohm termination substituted for RP the reported reading was above 400 mVpp at 60 MHz. This supports a setup-dependent loading/transfer issue, not proof of an individual board input impedance or threshold. Refer to the graph atlas for the 60 MHz 0 dBm hold. Do not extrapolate the power/frequency operating envelope.

## Next work — no duplicate ADC acquisition
- Pending analyzer-only near-signal noise traces: board disconnected; requested span 2 MHz, RBW 1 kHz, RF on and off, matching recorded settings/attenuation and local noise floor. No evidence that these dedicated trace exports were completed.
- Independent high-Q BPF review, actual parts inventory, tuning, calibrated RF response verification (insertion loss, passband and harmonic rejection). Separate clock-filter question remains open. DC–400 MHz low-pass filter does not reject H2 at 10 or 60 MHz for the present tones.
- T4/T5 held until filter/source purity and lab approval; no new RF source maximum derived from the model. Preserve approved T3 ceiling +7 dBm (5 MHz), +5 dBm (30 MHz), absolute 5500 codes; verify applicable voltage/fixture safety anew. No 50 MHz ADC T3 run under revised scope.
- Resume filtered-source ADC measurements at matched, measured code amplitudes using the same definitions only after source residual and uncertainty are characterized. Remaining calibrated ENOB, absolute gain, input impedance, linearity, full weak-signal sweep, jitter, physical cross-pair skew and production timing/CDC sign-off are distinct open requirements.

The present record establishes completed engineering work and explicit holds, not a claim of full ADC characterization. No firmware, FPGA bitstream, flash or PS write is part of this documentation update.
