# ADC characterization — JTAG pickup and generator harmonic diagnostics

**Status:** engineering evidence; not calibrated ADC or production sign-off. This update records RF-off captures from 28 December and manually transcribed analyzer marker readings reported on 28–29 December 2026. No raw ILA captures, instrument trace files, unpublished test plan, or bitstreams are added here.

## 1. JTAG trigger diagnostic (Step94A)

Normal corrected_202 firmware, nominal 125 MS/s, 4096 samples per record, RF disconnected, all four inputs terminated. Ten records per ILA per condition (20 CSVs per condition; 60 total). Condition A was reused after its 20 source-file hashes and parser checks passed. Conditions B and C were acquired in the resumed run with the same reported hardware configuration. The earlier B setup error was a read-only trigger control; the resumed run verified the fixed control values and configured the counter comparator.

| Condition | Channel | Mean raw RMS (codes) | Maximum record RMS (codes) | Repeating template RMS (codes) | Held-out residual RMS (codes) |
|---|---|---:|---:|---:|---:|
| A: immediate, 250 kHz | IN1 | 9.3880 | 9.7745 | 8.2444 | 4.9964 |
| A: immediate, 250 kHz | IN2 | 13.8332 | 14.0514 | 13.0902 | 4.9717 |
| A: immediate, 250 kHz | IN3 | 10.6718 | 10.9105 | 9.6433 | 5.0818 |
| A: immediate, 250 kHz | IN4 | 12.5905 | 13.0689 | 11.7786 | 4.9472 |
| B: counter, 250 kHz | IN1 | 9.3183 | 13.0514 | 2.5052 | 10.4828 |
| B: counter, 250 kHz | IN2 | 13.4307 | 16.4885 | 3.3702 | 14.6288 |
| B: counter, 250 kHz | IN3 | 8.5750 | 11.3767 | 2.4191 | 9.4960 |
| B: counter, 250 kHz | IN4 | 9.3732 | 14.9163 | 2.6116 | 10.9706 |
| C: immediate, 125 kHz | IN1 | 5.2907 | 5.5004 | 2.7357 | 5.0347 |
| C: immediate, 125 kHz | IN2 | 8.0202 | 8.4823 | 6.5221 | 5.2074 |
| C: immediate, 125 kHz | IN3 | 9.3389 | 10.1438 | 8.0952 | 5.2198 |
| C: immediate, 125 kHz | IN4 | 14.3093 | 15.3428 | 13.4054 | 5.6522 |

- B counter comparator: first exported counter = 32768 (0x8000) for all 20 records. Raw noise criterion (all records <=5.5 codes) failed; worst =16.4885 codes. No corrected or template-subtracted values were used for the gate.
- C requested JTAG frequency readback =125000 Hz; A/B =250000 Hz. Readback is not an independent clock measurement. C was not uniformly quieter.
- For each record, subtract its DC mean. The repeating template is the average of the ten centered traces. Held-out residuals use the mean of the other nine traces for each record, not that record itself. This is a diagnostic of repeatable pickup, not a correction to the original evidence.
- At 250 kHz the expected half-clock interval is 2 us; at 125 kHz it is 4 us. A/C strongest derivative-correlation lags within restricted target neighborhoods were 1.904/3.928 (IN1), 2.000/4.056 (IN2), 2.000/4.000 (IN3), 2.000/4.000 us (IN4). Absolute correlations were weak (<=0.092). Because the lag search was constrained near the predicted spacing, the result is supportive, not independent confirmation that the step spacing doubled.
- The data support acquisition-associated repeatable interference; the physical coupling mechanism remains unresolved. A fixed counter equality alone does not guarantee a JTAG-quiet acquisition window. Do not infer cross-pair simultaneous phase from the two separate ILAs.
- Reported derived-only archive SHA-256: `250dc4779282a76c8207138a57f26883f754609403ff2da71018a13122ec83ab`. The archive and raw data remain local; the digest is a provenance pointer, not a new byte-level verification by this commit.

## 2. T2 generator and splitter harmonic marker measurements

Machine-readable observations: [T2_marker_measurements.csv](T2_marker_measurements.csv). The CSV preserves operator-reported repeats, corrected generator power metadata, and missing harmonics. ND = not detected, not zero; empty = not measured. No numeric detection limit is available. All values are marker readings, not trace CSV exports.

Equipment: Siglent SSG3021X source, SSA3032X spectrum analyzer, Mini-Circuits ZAPD-2-252-S+ two-way 50-ohm splitters. Reported configuration: CW, modulation off, 20 kHz span, 1 kHz RBW, preamp off; manual input attenuation as recorded. Red Pitaya excluded from RF path. Source dBm indicates the instrument setting, not measured delivered power. Unused splitter ports terminated in 50 ohms. Manufacturer [splitter datasheet](https://www.minicircuits.com/pdfs/ZAPD-2-252%2B.pdf) lists 5–2500 MHz and 1 W maximum as a splitter.

H2 (dBc) = measured second harmonic dBm minus measured fundamental dBm at the same configuration. Direct measurements at +8.5 dBm, 30 dB analyzer attenuation used as the matching comparator for splitter runs.

| Frequency (MHz) | Direct P1 (dBm) | One splitter P1 | Two splitter P1 | One splitter incremental fixture loss (dB) | Two splitter fixture loss (dB) | Direct H2 (dBc) | One H2 | Two H2 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 6.82 | 3.47 | -0.02 | 3.35 | 6.84 | -44.84 | -45.47 | -45.03 |
| 30 | 6.62 | 3.29 | -0.19 | 3.33 | 6.81 | -46.66 | -46.98 | -46.81 |
| 50 | 6.54 | 3.15 | -0.57 | 3.39 | 7.11 | -47.44 | -48.52 | -46.93 |

Fixture loss includes cables/adapters; not a calibrated splitter S-parameter. At 5 MHz direct H2 at 40 dB attenuation was -45.11 dBc; the 30 dB result was -44.84 dBc. At 10 MHz the corresponding results were -44.60/-45.25 dBc. At 5 MHz, -4 dBm generator setting, measured fundamental was -5.46/-5.45 dBm (20/30 dB attenuation), H2 ND. The earlier nominal -4 dBm row was actually +8.5 dBm per operator correction and remains as a separate repeat. Likewise 50 MHz was +8.5 dBm, not +7 dBm. Initial 5 MHz H3 was -68.54/-69.22 dBc (40/30 dB attenuation).

At 30 MHz H2 varied from -46.66 to -45.07 to -41.72 dBc at 30/40/45 dB attenuation. At 50 MHz it varied from -47.44 to -45.46 to -41.86 dBc. These absolute levels are provisional: analyzer response/noise, peak identification and measurement uncertainty have not been isolated. The one/two splitter values show no substantial worsening at the matched 30 dB analyzer setting but do not prove splitter linearity or exclude frequency-dependent fixture loss.

### Interpretation and scope

A direct 5 MHz source H2 near -45 dBc is comparable with earlier ADC system H2 near -43 dBc at approximately 5 MHz and near-full-scale code amplitude, although the acquisition conditions are not identical. Generator distortion can contribute materially to measured SINAD. If an unchanged -45 dBc H2 were the only error, SINAD would be about 45 dB and uncorrected effective-bit estimate (SINAD - 1.76)/6.02 about 7.18 bits. This is illustrative, not a proof of ADC intrinsic ENOB; harmonic contributions can combine coherently, and noise and other harmonics also matter.

T2 marker acquisition is complete for the recorded +8.5 dBm scope. Full trace archival, high-frequency absolute harmonic qualification, and a matched +7 dBm case at 50 MHz if required are pending. No fabricated trace data are supplied.

## 3. Next experimental gate

Keep RF disconnected and all four inputs terminated. Compare one approved JTAG/USB routing or port change while maintaining power, firmware, terminations and acquisition settings; avoid disturbing the board-side header. Use the existing 10-record-per-ILA noise pilot and retain both old and new results. Do not proceed to higher-power ADC testing until the raw noise gate and actual safe stimulus range are satisfied. T3 will compare direct and attenuated source paths at a fixed generator setting and evaluate harmonic changes against measured signal amplitude. No T1/T3 sign-off yet.
