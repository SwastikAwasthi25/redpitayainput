# Analysis methods and interpretation, by figure
All data use nominal sample rate where stated. No independent calibrated timing or voltage standard has been established. Recalculate from raw CSVs for a formal thesis uncertainty budget. Data filenames begin with the figure number; see FIGURE_INDEX.csv and ACQUISITION_MAP.csv for source identity.

| Figure | Calculation / processing | Important boundary |
|---|---|---|
| 01 historical dynamic | Step63A/69B condition means, 10 records; free-frequency sine fit; compare -10 and -4 dBm separately; relative to same-channel 1 MHz amplitude in dB. | Different source levels, no full-scale normalization. |
| 02 frequency sweep | Step86B three-record condition means, fitted amplitude, SINAD, nonharmonic SNR (joint H2–H10), THD, Hann-bin residual SFDR, ENOB; previous Step85 -4 dBm shown as separate hollow points. | 60 MHz 0 dBm is HOLD, not filled. |
| 03 repeatability | 100(max peak−min peak)/mean peak; scope Vpp entered by operator; fit frequency minus actual programmed set frequency. | Relative to nominal timebase, not ADC clock accuracy. |
| 04 fixture | Step68C nominal-frequency least-squares and Step70A–D independent scope sine-wave fits. Loss = 20 log10(Vpp_branch/Vpp_direct) in signed dB; plotted positive loss = −that. | Matched-load measurement only. Earlier and corrected splitter fixtures differ. |
| 05 upper band | Direct operator scope Vpp at each 51–60 MHz point, no interpolation except connecting lines. Matched ideal Vpp = 2 sqrt(2 P R) = 632.46 mV at 0 dBm, 50 ohm. | Scope monitor discrepancy, no measured impedance or intrinsic roll-off. |
| 06 harmonics | Step69C joint harmonic projections and residual FFT, orders folded modulo Fs into 0…Fs/2; source analyzer trace relative to carrier, floor screen preserved in table. | Analyzer bucket/floor or distortion can contaminate result. |
| 07 channel matching | Tone ratio 20 log10(victim peak/driven peak) for each driven/victim combination; max−min gain spread in dB. | Not calibrated isolation/crosstalk, channel diagonal excluded. |
| 08 shunt | Step76 accepted and retained HOLD means from different source settings; Step71E balanced system comparison at 10/60 MHz. | Setup change and HOLD retained; no voltage calibration. |
| 09 gain/histogram | Step84A peak vs scope-plane Vpp/2, offset from fit intercept term. Step85 count per signed code and grouped sine-CDF transition-width screen. | Only visited code region; no full-scale DNL/INL. |
| 10 restart/A-B | Candidate minus baseline gain in dB and SINAD in dB; before/after RMS means per input, tone re-fit mean. | Only one tested source/frequency, no causal noise claim. |
| 11 weak detection | Frequency pinned from known-tone reference; fitted peak and 20 log10(tone RMS/residual RMS); operator corrected swapped physical channel labels after raw hash review. | Detection pilot; no false-alarm or power calibration. |
| 12 amplitude ramp | Peak=(max−min)/2, dBFS=20 log10(peak/8192); separate independent raw endpoint sine fits and H2–H5 joint LS. | Several intermediate source powers inferred; graph uses sequence rather than assuming dBm. |
| 13 waveform/FFT | Source raw rows decoded and signed conversion verified (raw XOR 0x1fff, two's complement), 4096 continuous counters. Fundamental frequency by FFT coarse seed then bounded minimization of least-squares residual; fit DC, sin, cos. Residual = samples−fit. Hann-windowed rFFT, coherent gain normalized, zero-padded 65536. | Native spacing 30.518 kHz; not better resolution through padding. Reduced spectrum CSV (every eighth displayed FFT point); raw waveform retained privately. |
| 14 fractional phase | Common fitted frequency minimizes combined four-channel residual; phase atan2(cos coefficient, sin coefficient), wrapped pair difference then lag=−Δphi/(2πf). Integer correlation peak separately checked. | No sub-clock hardware timestamp, no calibrated physical aperture skew. |
| 15 within-pair phase | Phase derived from two simultaneous channels within one ILA; three records at each nominal frequency, compare principal delay. | Do not compare ILA1 to ILA2 using independent triggers. |
| 16 noise RMS | Per 4096-sample record DC removed; RMS = sqrt(mean((x−mean(x))²)); mean/max across 50 or 10 windows. | Different sample counts; no JTAG-reposition inference. |
| 17 noise correlation | Pearson normalized covariance per record for full band; Hann-windowed averaged cross PSD and auto PSD; band coefficient = sum(Re Sxy) / sqrt(sum(Sxx)·sum(Syy)) over positive bins ≤1 MHz or >1 MHz (excluding DC). Full-band Pearson is mean of per-record correlations; band coefficient is not the mean of per-window Pearson. | Common-frame single-ILA all six; dual-ILA only within pairs. |
| 18 PSD/coherence | Hann window, one-sided PSD scaled by Fs·sum(w²), averaged records; cross spectrum averaged then coherence = |Sxy|²/(Sxx·Syy). | PSD in code²/Hz, no voltage calibration; original 50-window spectra only. |
| 19 strongest bin | Step92B locally calculated max non-DC PSD bin, values transcribed from terminal. | First non-DC bin not proof of a physical tone. |
| 20 digital | Common tap window from historical lane-error test; WNS/WHS/pulse-width margins directly from Vivado STA reports. | Tap numbers are not time measurements. No external SPI timing signoff. |
| 21 noise reduction | Direct old/new RMS and bin-8 band power from Step69B reconciliation; log scale on power. | Bin-8 band power, not exact line frequency. |
| 22 transition and response | Grouped first transition best-fit error; code response=20 log10(A60/A5); scope-plane normalized uses (A60/V60)/(A5/V5). | Remote scope mismatch can inflate apparent normalized response. |
| 23 alignment | Before data from historical documented summary, after fit from received 1 MHz common-frame CSV. Digital delay 8 cycles × 8 ns = 64 ns. | Before raw absent; no causal skew or physical IDELAY delay claim. |

## Core equations
- Fit: x[n] = c + a sin(2π f n/Fs) + b cos(2π f n/Fs); least-squares coefficients with f selected by minimizing residual.
- Fitted peak A = sqrt(a²+b²); DC c; tone RMS A/sqrt(2); SINAD = 20 log10(tone RMS/residual RMS).
- ENOB at test amplitude = (SINAD−1.76)/6.02. Do not interpret a full-scale normalized number as measured ENOB. For ideal full-scale comparison, measure close to target dBFS under a qualified fixture.
- THD = 20 log10(sqrt(sum(A_h²))/A); SNR excludes simultaneously modeled harmonics; earlier H2–H10, newest endpoint H2–H5. Alias f_h = |((h·f+Fs/2) mod Fs)−Fs/2|.
- Hann spectral amplitude: 2 |FFT(x·w)| / sum(w) for interior bins. DC/Nyquist need one-sided endpoint handling. Zero padding does not change physical resolution.
- Phase lag above; integer counter steps only identify no skipped/repeated samples. Negative principal lag means second channel leads with the stated phase convention.
- For sinusoidal histogram, ideal CDF F(x)=1/2+arcsin((x−c)/A)/π within support. Compare observed cumulative counts against expected sine density; grouping used to reduce uncertainty of sparse per-code counts; unvisited endpoints are not demonstrably missing codes.
- No quantified combined uncertainty from cable delay, fixture voltage plane, source harmonic purity, timebase, temperature or amplitude calibration. Quantities labeled nominal/estimated/fixture-inclusive must remain so.

## Software and provenance
Historical analyses use the original campaign scripts and derived exports named in ACQUISITION_MAP.csv. Latest reanalysis code is `build_atlas.py` (NumPy/SciPy/Pandas/Matplotlib); it generates plots and extracts/validates the received archive tables and raw endpoints. `make_index.py` traverses archived members and path/hash references. Source archives and raw samples remain in lab/authorized handoff; a public checkout alone can analyze the exported plot CSVs but cannot independently rerun every raw-data calculation. No hardware operation is performed by either script.

Official device reference: [AMD/Xilinx UG471, 7 Series FPGAs SelectIO Resources User Guide, pp. 115 and 124](https://docs.amd.com/api/khub/documents/IbGcnPFe6eF19RHma_Y~IA/content). IDELAYCTRL calibrates delay taps using its supplied REFCLK; tap resolution is specified by device data sheet. The actual implementation reference must be checked before converting taps to time.
