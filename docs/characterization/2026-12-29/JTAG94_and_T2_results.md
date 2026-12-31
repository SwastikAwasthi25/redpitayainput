# ADC characterization — JTAG pickup and generator harmonic diagnostics

**Status:** engineering evidence; not calibrated ADC or production sign-off. This update records RF-off captures from 28 December and manually transcribed analyzer marker readings reported on 28–29 December 2026. No raw ILA captures, instrument trace files, unpublished test plan, or bitstreams are added here.

**31 December follow-up:** the requested 40 B/C raw records are now [published with original capture manifests](../2026-12-28/JTAG94_trigger_diagnostics/) at commit `65d9649a624df477672c21cfbc86071b82a2abad`. The historical report below retains its original acquisition status; condition A's raw files are not asserted to be published. T3 has been completed as engineering evidence; see the [current handoff](../2026-12-31/HANDOFF_STATUS.md). The high-Q source-filter model is [here](../2026-12-31/BPF/README.md), not measured hardware.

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
- Reported derived-only archive SHA-256: `250dc4779282a76c8207138a57f26883f754609403ff2da71018a13122ec83ab`. At the time of this report the archive and raw data were local; the digest is a provenance pointer, not a new byte-level verification by this report. B/C raw records were subsequently published as noted above.

## 2. T2 generator and splitter harmonic marker measurements

Machine-readable observations: [T2_marker_measurements.csv](T2_marker_measurements.csv). The CSV preserves operator-reported repeats, corrected generator power metadata, and missing harmonics. ND = not detected, not zero; empty = not measured. No numeric detection limit is available. All values are marker readings, not trace CSV exports.

Equipment: Siglent SSG3021X source, SSA3032X spectrum analyzer, Mini-Circuits ZAPD-2-252-S+ two-way 50-ohm splitters. Planned configuration: CW, modulation off, narrow span, 1 kHz RBW, preamp off; manual input attenuation as recorded. Subsequent operator clarification reported 1 MHz RBW for the targeted rechecks (see Section 4); actual RBW for every earlier row is not independently verified. Red Pitaya excluded from RF path. Source dBm indicates the instrument setting, not measured delivered power. Unused splitter ports terminated in 50 ohms. Manufacturer [splitter datasheet](https://www.minicircuits.com/pdfs/ZAPD-2-252%2B.pdf) lists 5–2500 MHz and 1 W maximum as a splitter.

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

T2 marker acquisition is complete for the recorded +8.5 dBm scope. Full trace archival and high-frequency absolute harmonic qualification remain pending. Additional matched-power rechecks, including the 50 MHz +7 dBm case, are recorded in Section 4. No fabricated trace data are supplied.

## 3. Next experimental gate

Keep RF disconnected and all four inputs terminated. Compare one approved JTAG/USB routing or port change while maintaining power, firmware, terminations and acquisition settings; avoid disturbing the board-side header. Use the existing 10-record-per-ILA noise pilot and retain both old and new results. The raw noise gate remains unresolved. The original higher-power ADC plan has been superseded by the restricted staged protocol in Section 5; the noise finding does not constitute a T1 pass. T3 will compare direct and attenuated source paths at a fixed generator setting and evaluate harmonic changes against measured signal amplitude. No T1/T3 sign-off yet.


## 4. Supplemental T2 harmonic rechecks (29 December 2026)

Operator-reported marker values; no analyzer trace export. Generator connected directly to the analyzer, without the Red Pitaya. H2 dBc = H2 dBm - P1 dBm; margin = H2 dBm - local noise-floor dBm.

| Source MHz | Source dBm | ATT dB | P1 dBm | H2 dBm | Local floor dBm | H2 dBc | Margin dB | Interpretation |
|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | +8.5 | 30 | 6.80 | -7.55 | -51.0 | -14.35 | 43.45 | Unresolved fundamental skirt |
| 1 | +8.5 | 40 | 6.55 | -7.56 | -41.0 | -14.11 | 33.44 | Unresolved fundamental skirt |
| 5 | -4 | 20 | -5.76 | -56.90 | -61.0 | -51.14 | 4.10 | Low margin |
| 5 | -4 | 30 | -5.80 | -50.60 | -51.0 | -44.80 | 0.40 | Floor-limited |
| 50 | +7 | 30 | 5.11 | -43.20 | -50.7 | -48.31 | 7.50 | Indicative |
| 50 | +7 | 40 | 5.10 | -39.30 | -40.3 | -44.40 | 1.00 | Floor-limited |
| 5 | +7 | 30* | 5.40 | -40.00 | -50.9 | -45.40 | 10.90 | Better margin; provisional |
| 30 | +5 | 30* | 3.25 | -46.00 | -50.7 | -49.25 | 4.70 | Low margin; indicative |

The first six rechecks were reported to have used 1 MHz RBW, not the intended 1 kHz. At 1 MHz source frequency the operator observed overlap with the fundamental skirt near 2 MHz: the apparent H2 is not an isolated harmonic measurement. Large apparent margin above a remote noise floor does not establish harmonic identity. No replacement narrow-RBW result at 1 MHz has been reported. For the two revised-power rows (*) 30 dB attenuation and 10 kHz RBW were requested; actual instrument readback was not separately reported. Do not treat these as calibrated absolute harmonic limits. The two revised-power rows are the direct-generator reference for T3, provided its accepted source setting matches; if a lower setting is retained, acquire a corresponding source reference rather than relabeling these measurements. No 50 MHz ADC run is planned in the revised T3 scope.

## 5. Pre-T3 scope-substitution voltage verification

The generator, short board-local tee and 50-ohm end-cap remained in the reference fixture; the scope replaced the RP, with direct tee connection, prescribed 1 Mohm input, DC coupling and 1X setting. The undamaged terminator was reported as 50.6 ohms DC (49–51 ohm criterion). A DC resistance check does not establish RF return loss. These are manually transcribed scope-plane readings, not an independent measurement or uncertainty bound of the connected RP voltage.

| Frequency MHz | Generator dBm | Vpp mV | Reported Vmin mV | Reported Vmax mV |
|---:|---:|---:|---:|---:|
| 5 | -4 | 430 | +210 | -220 |
| 5 | -2 | 530 | -275 | +250 |
| 5 | 0 | 660 | -335 | +320 |
| 5 | +2 | 850 | -430 | +415 |
| 5 | +4 | 1065 | -540 | +520 |
| 5 | +6 | 1320 | -675 | +650 |
| 5 | +7 | 1470 | -754 | +728 |
| 30 | -4 | 428 | -219 | +209 |
| 30 | -2 | 526 | -269 | +256 |
| 30 | 0 | 650 | -329 | +320 |
| 30 | +2 | 844 | -423 | +410 |
| 30 | +4 | 1040 | -535 | +510 |
| 30 | +5 | 1170 | -590 | +575 |

The first row has apparently interchanged minimum/maximum labels; preserved exactly as reported, pending confirmation. Measured Vpp rose monotonically on both sweeps. The reported endpoint extrema were within +/-850 mV scope-plane screening threshold (96 mV headroom at 5 MHz, 260 mV at 30 MHz). All Vpp values were below 1700 mV. This screening is not a guarantee of actual board voltage with mismatch and uncertainty.

### Revised T3 status (not yet acquired)

The earlier higher-power plan was withdrawn. The operator reports approval of a restricted staged T3 protocol on IN4: 5 MHz no higher than +7 dBm, 30 MHz no higher than +5 dBm, 50 MHz deferred. Begin at -4 dBm, increase cautiously and stop at unexpected amplitude scaling or an absolute sample-code threshold of 5500; the revised script conservatively stops at equality as well. RF must be switched off manually before changing connections and upon any hold. Keep accepted source power fixed across zero/one/two splitter conditions; lower-power transition pilots are retained separately. Use the existing immediate-trigger 250 kHz JTAG capture path, normal firmware, and RF-off records before and after. T3 acquisition, T4/T5, actual board-voltage calibration, and scientific/production signoff are not complete. No new raw acquisition files or firmware artifacts are included in this update.
