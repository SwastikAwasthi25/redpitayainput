# Proposed coupled-resonator high-Q band-pass filter
**31 December 2026 — calculated candidate, not built or measured; independent design review and component availability pending.**

## Purpose and evidence
The 5 MHz source-only H2 estimate at +7 dBm was −45.40 dBc; the ADC system measured −44.03 dBc under the corresponding direct T3 condition. At 30 MHz +5 dBm the source-only estimate was −49.25 dBc (only 4.7 dB above analyzer floor) and the ADC system measured −53.63 dBc. The [T2 marker results](../../2026-12-29/JTAG94_and_T2_results.md) and [T3 measurements](../../2026-12-30/T3/README.md) do not isolate source and ADC distortion: harmonic amplitudes can add coherently, and the source/analyzer and ADC reference planes differ. A DC–400 MHz low-pass filter cannot selectively remove 10 MHz or 60 MHz. The filter should be placed after the generator, not after the ADC. Clock spectral purity is a separate issue.
 
## Topology (50 ohm both ports)
```
50-ohm source --- Ce ---o--- Ck ---o--- Ce --- 50-ohm load
                        |         |
                      L1 || C1  L2 || C2
                        |         |
                       GND       GND
```
Each shunt resonator is an inductor and capacitor connected in parallel to the same ground. All three coupling capacitors are in series with the signal path. This is distinct from a low-pass ladder. Earlier two-component numbers describe a single series-resonant band-pass prototype **only when wired in series between 50-ohm ports**: ideal loaded Q=10 gives 31.83 uH/31.83 pF at 5 MHz and 5.305 uH/5.305 pF at 30 MHz, with about 23.54 dB H2 rejection. They are superseded as the preferred candidate by the more selective coupled-resonator topology.

## Numerical design
Target fractional bandwidth 0.05 (filter Q=f0/BW=20), not a claim that the coils have Q=20. f0 is the geometric center; f1, f2 = f0(sqrt(1+FBW²/4) ∓ FBW/2). Choose equal L values; solve three positive capacitor values for center matching and −3.0103 dB at both band edges. Circuit response uses the ABCD cascade of series capacitor, shunt tank, series capacitor, shunt tank, series capacitor; S21=2/(A+B/50+50C+D). S11=0 at f0 in the ideal model. It is a numerically tuned candidate, not a claim of an exact Butterworth response at all frequencies.

| Parameter | 5 MHz | 30 MHz |
|---|---:|---:|
| L1=L2 | 1 µH | 180 nH |
| C1=C2 | 832.804936 pF | 127.578509 pF |
| Ce (two) | 154.770071 pF | 24.770875 pF |
| Ck (one) | 35.549645 pF | 5.487637 pF |
| Ideal −3 dB edges | 4.876562–5.126562 MHz | 29.259374–30.759374 MHz |
| Ideal bandwidth | 250 kHz | 1.5 MHz |
| Ideal H2 rejection relative to fundamental | 42.089 dB | 42.005 dB |
| Model coil Q=100: insertion loss / H2 rejection | 2.450 / 39.645 dB | 2.449 / 39.562 dB |
| Model coil Q=50: insertion loss / H2 rejection | 4.775 / 37.327 dB | 4.773 / 37.244 dB |

![Calculated passband and harmonics, not measurements](model_response.svg)

[Numeric model outputs](model_summary.csv) · [Reproducible Python model](../../../../scripts/model_coupled_bpf.py).

Run from repository root:
```sh
python -m pip install numpy scipy matplotlib
python scripts/model_coupled_bpf.py --out /tmp/bpf-model
```
The model checks ideal center match, edge transmission, fractional bandwidth, and lossless power conservation. With finite coil Q it assumes series loss R=omega*L/Q and does not retune or include capacitor ESR, self-resonance, stray coupling, tolerances, nonlinearity, cable effects or mismatch. The ideal and finite-Q curves are predictions only. Values are not yet verified stock items; do not order or build without checking available RF inductors, Q/SRF data, C0G/NP0 capacitors, trimmers, board layout, grounding and assembly. Particularly at 30 MHz, a few pF of stray capacitance can materially shift the design.

## Acceptance / next measurements
1. Independent review and actual parts/BOM, including realistic SPICE model or measured vendor data; tune the filter center with the actual 50-ohm fixture.
2. Board disconnected: measure unfiltered and filtered P1 and harmonics using the same analyzer reference plane, stable CW and appropriate attenuation/RBW. Turn RF off for fixture changes. Verify insertion loss, passband width, H2/H3, analyzer floor, and ideally S11/S21 using calibrated VNA if available. ND is a bound only when the detection floor is known. An indicative planning objective is source H2 below −80 dBc at the ADC input reference plane (roughly 35 dB extra rejection for a −45 dBc source); actual allowable source residual depends on the intended ADC uncertainty and SINAD budget. This is not a confirmed acceptance threshold.
3. Complete the pending near-signal RF-on/off analyzer traces with 2 MHz span and 1 kHz RBW, with generator/board configurations recorded.
4. Only after fixture validation and lab approval, redo matched-amplitude ADC tests (no automatic level compensation). Existing revised T3 limits: 5 MHz <=+7 dBm, 30 MHz <=+5 dBm generator setting, absolute 5500 signed codes. Actual voltage limits and new mismatch must be assessed separately; scope substitution and code checks are not proof of input voltage. Start low; RF off before changes. Do not infer a calibrated ENOB, ADC-only H2 or production release if source residual remains unresolved.

## Design references
- [General design procedure for coupled-resonator BPFs, Microwave Journal](https://www.microwavejournal.com/articles/3102-a-general-design-procedure-for-bandpass-filters-derived-from-low-pass-prototype-elements-part-i)
- [Low-pass to band-pass transformation, University of Birmingham thesis](https://etheses.bham.ac.uk/id/eprint/8651/1/Noori18PhD.pdf), Section 2.2.3.
