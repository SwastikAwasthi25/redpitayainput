# RF-off noise diagnostic — 28 December 2026

**Disposition: HOLD — engineering diagnostic only, not a completed T1 characterization.**

Three ten-record-per-ILA pilots (20 raw CSV files per condition; 60 locally retained total) used the original corrected_202 normal dual-ILA firmware, 4096 samples per record, and nominal 125 MSPS. RF generator and oscilloscope were physically disconnected. Channel-pair ILA captures are independent. The first run restored the verified original image; subsequent runs retained it. Live identity, raw decoding, continuity and capture checks passed. All runs failed the 7.5-code per-record RMS screen.

## Conditions and measured time-domain RMS

| Condition | IN1 mean / max | IN2 mean / max | IN3 mean / max | IN4 mean / max |
|---|---:|---:|---:|---:|
| A — original termination, laptop charger connected | 9.3687 / 9.6477 | 13.5494 / 13.9134 | 10.4918 / 10.8421 | 26.4798 / 28.9146 |
| B — IN4 termination replaced, charger connected | 9.3914 / 9.5614 | 13.1300 / 13.3947 | 10.2525 / 10.4755 | 11.4878 / 11.6306 |
| C — replacement retained, laptop on battery | 9.5829 / 10.1702 | 13.5442 / 13.7431 | 10.5195 / 11.1474 | 12.2519 / 13.1739 |

Units: ADC codes; mean/max of per-record population standard deviations after subtracting each record mean. Each channel has 40,960 samples per condition in 10 separate records.

## Offline spectral comparison

| Channel | A PSD RMS | B PSD RMS | A below-1 MHz RMS | B below-1 MHz RMS | dominant bin (both), kHz |
|---|---:|---:|---:|---:|---:|
| IN1 | 9.724 | 9.697 | 8.440 | 8.398 | 61.035 |
| IN2 | 8.028 | 7.916 | 6.423 | 6.299 | 30.518 |
| IN3 | 9.054 | 8.659 | 7.571 | 7.106 | 30.518 |
| IN4 | 28.056 | 12.163 | 27.324 | 11.126 | 61.035 |

PSD RMS is the square root of the integrated positive-frequency one-sided Hann-windowed PSD. It need not equal the unwindowed time-domain RMS, particularly for nonstationary records. The A-condition fraction of PSD power below 1 MHz was 75.33%, 64.02%, 69.92%, and 94.85% for IN1–4 respectively. Relative to previous Step92 original-normal PSD RMS, A-condition noise-power changes were +6.293, +4.537, +5.491, and +15.613 dB.

| IN3–IN4 metric | A | B |
|---|---:|---:|
| Mean per-record Pearson correlation | 0.7286 | 0.6180 |
| Below-1 MHz normalized band cross spectral coefficient | 0.9411 | 0.9251 |
| Above-1 MHz normalized band cross spectral coefficient | 0.1995 | 0.1091 |

The band coefficient uses the real cross spectrum normalized by the geometric mean of integrated auto spectra; it is not magnitude-squared coherence. Nominal FFT spacing is 30.5176 kHz; reported dominant bins are not precise physical tone frequencies. C-condition PSD and correlation exports were generated locally, but numeric comparison has not been transcribed here.

## Findings and limitations

- Operator later observed the original IN4 terminator was physically damaged at its rear. Condition A is retained as abnormal termination diagnostic evidence, not a valid normal-performance result.
- IN4 mean RMS fell 56.6% (about 7.25 dB in mean-RMS-derived power ratio) after replacement; other channels changed relatively little. This is consistent with a termination contribution, not a calibrated causal isolation measurement.
- Removing laptop charger did not improve noise in that trial. Residual low-frequency correlated interference remains; its physical source is not proven.
- All channels still exceed the provisional acceptance criterion. Stop further driven-board measurements pending setup investigation; no claim of completed T1, normal board noise performance, calibrated physical channel alignment, or intrinsic ADC noise isolation.
- This note records console-derived results reported by the operator. Original captures remain local until separately uploaded and verified. Prior evidence: [raw handoff](../raw_handoff/), [methodology](../../2026-12-23/METHODOLOGY.md).
