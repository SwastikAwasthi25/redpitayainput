# T3 — splitter and matched-amplitude harmonic investigation

**29–30 December 2026 · COMPLETE_T3_REVISED_ENGINEERING_NOT_SIGNOFF**

Standalone STEMlab 125-14 4-IN characterization (not CAL10/VDIF).

![T3 results — amplitude, H2, matched controls and RF-off RMS](T3_results.svg)

## Evidence and verification

- Derived ZIP SHA-256: `4b677d9dfc510f4855c9d6173e83fc394b4f83b52c087596119b66980240886b` (matched operator console).
- Archive summary.json and records.csv cross-checked: 122 unique accepted capture paths, corresponding SHA-256 values and peak/H2 or RF-off RMS figures agree. Raw sample hashes were checked during acquisition resume, not independently recomputed from the derived archive. **30 December publication update:** all 122 accepted raw waveform CSVs were subsequently hash-verified against the accepted-record table in the Git index and published in commit `65d9649a624df477672c21cfbc86071b82a2abad`. See [raw acquisition index](raw/RAW_INDEX.csv); the original lab copies also remain retained.
- 80 accepted RF-on records (8 conditions × 10), 20 RF-off before, 2 after baseline restart, 20 RF-off after. Mislabeled duplicate and partial pilots excluded from accepted statistics, not deleted. Operator corrected swapped fixture labels; actual two-splitter condition recovered via hash verification; correct one-splitter condition subsequently acquired. Original capture path names retained for provenance; corrected condition column is authoritative.
- Board power-cycled overnight and corrected_202 verified original volatile image restored. 5 MHz fixed-source measurements and subsequent matching controls span sessions. No flash or PS write reported.

## Setup and methodology

CW generator, modulation off → zero/one/two ZAPD-2-252-S+ splitters in series (unused outputs each terminated 50 Ω) → board-local SMA tee with 50.6 Ω shunt → IN4, LV. IN1–IN3 terminated; no scope or filter during capture. Immediate ILA trigger at read-back JTAG 250 kHz; nominal sampling 125 MS/s, 4096 samples/record. Ten accepted records per tone condition. Revised approved staged source ramp starting −4 dBm, ceiling +7 dBm for 5 MHz and +5 dBm for 30 MHz; absolute signed-code stop at 5500. Scope substitution is not a measured in-circuit voltage bound.

Per original capture analyzer: fundamental fitted amplitude peak, H2 joint harmonic fit, SINAD tone-to-residual ratio; ENOB at test level = (SINAD − 1.76)/6.02. Values below are arithmetic means and sample SD (n−1) across accepted records. Relative amplitude loss = 20 log10(direct mean peak / splitter mean peak) at fixed frequency/source setting. SD represents within-condition repeatability, not systematic measurement uncertainty. No new raw-sample reanalysis.

## Fixed-source results
| MHz | Splitters | Source dBm | Peak codes mean ± SD | Loss dB | H2 dBc mean ± SD | SINAD dB | ENOB at level | Max abs |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 0 | 7 | 4758.17 ± 0.638 | 0.00 | -44.03 ± 0.037 | 42.97 | 6.85 | 4802 |
| 5 | 1 | 7 | 3245.79 ± 0.501 | 3.32 | -44.76 ± 0.049 | 43.05 | 6.86 | 3296 |
| 5 | 2 | 7 | 2201.81 ± 0.236 | 6.69 | -45.22 ± 0.065 | 42.49 | 6.77 | 2258 |
| 30 | 0 | 5 | 3499.87 ± 0.482 | 0.00 | -53.63 ± 0.240 | 48.08 | 7.69 | 3587 |
| 30 | 1 | 5 | 2354.74 ± 0.412 | 3.44 | -54.53 ± 0.164 | 47.49 | 7.60 | 2426 |
| 30 | 2 | 5 | 1590.96 ± 0.293 | 6.85 | -54.78 ± 0.294 | 45.64 | 7.29 | 1657 |

Zero clipped samples across 80 accepted RF-on records; largest observed absolute code 4802, below 5500. Loss is inferred from relative ADC code amplitude, not independently calibrated RF insertion loss.

## Matched amplitude controls (5 MHz)
| Match splitter count | Direct dBm | Splitter peak | Direct peak ± SD | Amplitude mismatch | Splitter H2 dBc | Direct H2 dBc ± SD | Direct − splitter H2 dB |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3.60 | 3245.79 | 3218.51 ± 0.285 | -0.84% | -44.76 | -46.48 ± 0.117 | -1.71 |
| 2 | 0.50 | 2201.81 | 2254.56 ± 0.366 | 2.40% | -45.22 | -47.97 ± 0.176 | -2.75 |

Direct controls show 1.71 and 2.75 dB more negative H2 at similar amplitudes (within 0.85% and 2.40%). Input amplitude alone does not explain observed H2 across these configurations. Distortion cannot be uniquely localized to source, splitter, fixture, board or ADC. Source operating point, impedance, harmonic phase and cross-session differences confound attribution. T2 source-only reference: 5 MHz +7 dBm H2 −45.40 dBc (10.9 dB above analyzer floor); 30 MHz +5 dBm H2 −49.25 dBc (only 4.7 dB above floor). Separate source-only dBc values are not directly subtractable.

## RF-off RMS (codes, mean / maximum)
| State | IN1 | IN2 | IN3 | IN4 |
|---|---:|---:|---:|---:|
| Before (10 per ILA) | 9.78 / 10.26 | 6.41 / 6.71 | 6.07 / 6.25 | 6.22 / 6.44 |
| After restart (1 per ILA) | 4.88 / 4.88 | 4.99 / 4.99 | 5.24 / 5.24 | 4.86 / 4.86 |
| Final (10 per ILA) | 4.92 / 5.24 | 4.99 / 5.22 | 5.03 / 5.24 | 4.86 / 5.07 |

Before and after: IN1–3 direct terminated, IN4 retains local tee and shunt, generator RF OFF. Restart: source disconnected. Initial IN1 exceeded the T1 7.5-code screening threshold; final noise close to historical quiet conditions does not erase the prior anomaly. No full T1 acceptance or cross-ILA physical alignment claim.

## Conclusion and next steps

T3 revised acquisition complete, engineering evidence only. No further T3 capture requested at this milestone. Hold T4/T5 pending verified source filtering and approval. The revised high-Q band-pass candidate and model are [documented here](../../2026-12-31/BPF/README.md); hardware performance is not yet measured. The dedicated 2 MHz span / 1 kHz RBW near-signal RF-on/off analyzer trace is pending. See the [current handoff](../../2026-12-31/HANDOFF_STATUS.md). Calibrated full-scale ENOB, absolute input voltage, systematic uncertainty and four-channel physical timing alignment remain separate scientific requirements; neither this report nor the capture script is production/scientific sign-off.

[Accepted record-wise metrics with source capture identifiers and hashes](T3_accepted_records.csv) (derived subset, not raw ILA samples).
