# Four-input ADC characterization: graph atlas and acquisition index
**23 December 2026 | STEMlab 125-14 4-IN | engineering evidence, not production signoff**

This is the standalone ADC/ILA characterization, not the ADC-to-VDIF integration. **31 December follow-up:** see the [current engineering handoff and raw-data links](../2026-12-31/HANDOFF_STATUS.md) for subsequent evidence, T2/T3 results and filtered-source work still pending. Historical figures retain their original provenance and limits.
Start with [the figure index](FIGURE_INDEX.csv), then [acquisition-to-figure map](ACQUISITION_MAP.csv).
Every numbered graph has its corresponding numeric table(s) under `data/`. Graphs are individually downloadable under `graphs/`. The acquisition index identifies source archives, raw filenames or verified patterns, setup, instrument, image, conditions, and evidence boundary. Relative lab locations are for the authorized collaborator; no absolute personal paths, raw ILA streams, bitstreams, or hardware logs are required on the public repository.

## Main findings
- Four channels exercised; 28 accepted 0 dBm-source conditions across 1, 5, 10, 20, 30, 40, 50 MHz; 60 MHz accepted at prior -4 dBm, not 0 dBm. 60 MHz monitor mismatch remains open.
- Direct board-local shunt tee, IN4, 5.007 MHz: raw re-fit -3.157 dBFS, SINAD 42.451 dB, ENOB 6.759 bits, H2 -43.194 dBc. No rail samples. Earlier -4 dBm anchor: -15.941 dBFS, SINAD 44.348 dB, ENOB 7.074 bits. Near-scale performance did not improve; H2 origin unresolved.
- IN1/2 detected at nominal -40 dBm, 10 MHz (corrected label inversion). No accepted -40 dBm entries for IN3/4. Known-tone detection is not calibrated sensitivity.
- Step92A original 50 windows per ILA; Step92B ten common-frame single-ILA windows, ten rollback windows per ILA. Six-pair full-band Pearson available for single ILA; cross-spectral band coefficient near zero above 1 MHz and ~0.62–0.70 below. No reposition result; JTAG connection lost. Single-ILA full spectra not received; only terminal summaries. Baseline restored according to operator log.
- Real historical single-ILA 1 MHz record: all principal phase lags within ~2.2 ns in that record. Cross-pair physical aperture alignment and cable swap correction NOT established.

## How can an 8 ns sampled waveform yield a fractional phase estimate?
The nominal sample clock is 125 MHz, hence Ts = 8 ns. The 16-bit counter confirms contiguous **integer** sample spacing; neither it nor ILA gives a fractional timestamp. From measured amplitude samples x[n], independently fit DC plus sine and cosine at a common estimated tone frequency f:
```
x[n] = c + a sin(2π f n Ts) + b cos(2π f n Ts)
phase = atan2(b, a)
Δphase = wrap(phase_second - phase_first)
principal_lag_seconds = -Δphase / (2π f)
```
At 1 MHz, an 8 ns delay corresponds to 2.88 degrees; fitted IN3 relative to IN1 phase +0.790125 degrees implies -2.194768 ns (lead). All integer cross-correlation peaks are at zero samples. The fitted continuous waveform is a model supported by many amplitude measurements, not a new sampling clock or measured fine timestamp. Phase is modulo 360 degrees; delay is modulo the tone period. Noise, distortion, gain, offsets, timebase and branch mismatch affect the result. Repeat across frequencies with known equal-length/cable-swap reference and verified sample alignment to establish physical skew / uncertainty.

**IDELAY is separate.** IDELAYE2 changes the input-lane sampling relationship before the DDR capture. Common zero-error tap window 0–23 and retained tap 4 were tested digitally; the 8-sample alignment means a nominal 64 ns pipeline correction, not eight IDELAY taps. Neither the output counter nor sine fit measures IDELAY tap size. A tap-to-time value requires the actual IDELAYCTRL clock, implementation and calibrated device delay; do not divide 8 ns by a tap count. FPGA STA slack is also not ADC channel phase. Independent dual ILA captures cannot yield cross-pair absolute phase. A shared frame (single ILA) makes analysis possible, but FIFO/domain latency still needs verification.
 
## Definitions and limits
Amplitude dBFS = 20 log10(fitted peak / 8192); SINAD = 20 log10((peak/sqrt(2))/residual RMS); ENOB = (SINAD−1.76)/6.02. ENOB at test level, not extrapolated full-scale ENOB. Earlier fits use H2–H10 removal for SNR, latest two-raw re-fit H2–H5, so compare like definitions only. At Fs=125 MS/s and N=4096, native FFT bin spacing is 30.517578 kHz. Zero padding only interpolates. Scope Vpp is at the observed scope plane. Generator dBm assumes a 50-ohm reference load; the RP port is high-Z nominal, so dBm is not measured absorbed input power. No new ADC measurement at 60 MHz 0 dBm; no inferred full range INL/DNL, calibrated sensitivity, jitter, absolute gain, physical cross-pair skew, or production release. 
Remaining work: source/filter spectral purity and near-full-scale dynamics for all channels; actual RP-plane voltage and upper-band fixture diagnosis; calibrated full-range linearity/DC; quantified interchannel delay with cable swap and synchronized timebase; independent clock/jitter and uncertainty; complete weak-signal sweep; controlled repeatability and production timing/CDC disposition.

## Reproduction
Use numeric CSVs with the matching graph number; provenance is in the acquisition map. The source build script `build_atlas.py` uses the original received archive layout and raw endpoints when available; files retained only on lab laptop must be supplied from that machine for independent reanalysis. See raw index in authorized handoff. No hardware access is required to read the results. Do not relabel a HOLD or fill missing points with another condition.
