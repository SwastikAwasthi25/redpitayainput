# Supplemental wideband analyzer traces — 31 December 2026

**Supplemental T2 evidence only. Requested near-signal noise acquisition remains pending.** Three original SSA3032X CSV exports received in archive 79.zip. Filenames are retained. Based on filename and strong observed peak, 79_5 and 79_30 are interpreted as the 5 and 30 MHz RF-on sweeps; 79base is a presumed RF-off baseline, not a verified generator RF state. Actual generator frequency/power, physical connectivity and averaging count are not recorded in the CSV headers. The intended settings from the measurement request were 5.007 MHz/+7 dBm and 30.019 MHz/+5 dBm; the exports do not independently establish these settings.

## Verified export metadata

All three traces: 751 points, start 2 MHz, stop 200 MHz, span **198 MHz**, point spacing **264 kHz**, RBW 1 kHz manual, VBW 1 kHz auto, attenuation 20 dB (manual for tone traces; auto for baseline), preamp OFF, 50 ohm, trace A average (log power), **positive peak detector**, and continuous sweep. Trace B/C/D blank. A trace average is not equivalent to the requested average detector. RBW and point spacing are different quantities. Do not infer fine-offset phase noise from this coarse grid or translate the median to calibrated dBm/Hz.

| Trace | Median displayed level (dBm, all 751 points) | Largest displayed point (dBm) | Displayed peak MHz |
|---|---:|---:|---:|
| 79base | -82.16 | -81.31 | 154.328 |
| 79_5 | -81.82 | +5.06 | 4.904 |
| 79_30 | -81.81 | +3.27 | 29.984 |

Max within ±264 kHz of each nominal harmonic (reference frequencies from the request); subtract displayed fundamental peak to get indicative dBc. Grid locations are not precise carrier frequency estimates.

| Nominal tone | H2 peak dBm / dBc | H3 peak dBm / dBc |
|---|---:|---:|
| 5.007 MHz | -39.73 / -44.79 | -58.84 / -63.90 |
| 30.019 MHz | -46.14 / -49.41 | -65.96 / -69.23 |

These source-spectrum peaks are consistent with earlier T2 H2 estimates; interpretation as generator-only requires confirmation of the fixture. No filtered response or ADC ENOB claim. No precise noise density or absolute calibrated harmonic level is claimed; the wideband trace and positive-peak detector constrain interpretation.

## Still required
With Red Pitaya disconnected, save two matched RF-on/off pairs at 5.007 MHz/+7 dBm and 30.019 MHz/+5 dBm. Each must use 2 MHz span centered on tone, 1 kHz RBW, 20 dB attenuation (manual), preamp off, average detector, same trace settings and connection for both states. Retain RF-off traces separately with the same span and center. Confirm header before repeating any acquisition. These three files cannot substitute for the four requested traces.

## Original SHA-256
- `79base.csv`: `d10f51dc8289225852b329be26411192ab8b38605da3d2e18c21643ff1e27939`
- `79_5.csv`: `73fcccc9e0e026c8c24a72486a1a20b412fbb2fcc6db34ce40301e1a78ac8110`
- `79_30.csv`: `29c3e38f0ba71766d259ccb2a767372efa937103d5d065085f4b35a38490ad51`

Related: [handoff](../HANDOFF_STATUS.md), [T2](../../2026-12-29/JTAG94_and_T2_results.md).
