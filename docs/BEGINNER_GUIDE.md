# Start here: understanding four-channel ADC capture

This guide is for readers who have never used an FPGA or an ADC. The repository's [README](../README.md) is the detailed implementation reference; this page explains the concepts and gives a first reproducible exercise. No board or Vivado installation is necessary for the first two exercises.

## 1. What problem does this project solve?

An analog-to-digital converter (ADC) measures a voltage and represents it as an integer. A field-programmable gate array (FPGA) receives those integers fast enough to inspect the resulting waveform.

The documented platform is a Red Pitaya STEMlab 125-14 4-Input with two dual-channel converters and a Zynq FPGA. Each channel has a nominal 125 MS/s sample rate and 14-bit words. This repository focuses on **recovering and validating those sample words**, not networking, recording files continuously, or absolute voltage calibration.

```mermaid
flowchart LR
    A["Analog signal"] --> B["ADC converts voltage to codes"]
    B --> C["Forwarded clock + DDR data lanes"]
    C --> D["FPGA delays and reconstructs words"]
    D --> E["Format + status + counter"]
    E --> F["ILA captures a short sample window"]
    F --> G["JTAG exports CSV to PC"]
    G --> H["Python checks integrity and waveform"]
```

SPI is a separate low-speed control path that configures the converter. It does not carry the sampled waveform. Read the [startup and clock architecture](../README.md#5-how-the-board-starts-ps-spi-and-reset) and [DDR reconstruction](../README.md#7-input-delay-and-ddr-reconstruction) after understanding this diagram.

## 2. Five concepts you need before opening Vivado

| Concept | Plain-English explanation | Why it matters here |
| --- | --- | --- |
| Sampling rate | Number of measurements per second | Converts a sample index into time |
| Resolution | Number of code bits in each sample | A signed 14-bit value is in the range -8192 through +8191; this is not a voltage calibration |
| DDR | Data transferred on both clock edges | Seven physical data lanes carry fourteen bits per channel |
| Timing | The receiver must capture stable bits around a clock edge | Input delays and correct edge ordering matter |
| ILA | Logic analyzer implemented inside the FPGA | Lets us inspect sample values, counters and readiness without a continuous streaming system |

At a nominal 125 MS/s, sample spacing is 8 ns. A 4,096-sample window covers 32.768 microseconds of nominal acquisition time; the first-to-last timestamp difference is 32.760 microseconds. Two independently triggered ILA windows can show activity on all channels, but cannot establish simultaneous acquisition or absolute cross-core phase.

## 3. Exercise A — reproduce the existing public comparison

Run from the repository root after cloning. Install Python 3.10 or newer and use a virtual environment.

```powershell
git clone https://github.com/SwastikAwasthi25/redpitayainput.git
cd redpitayainput
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/verify_export.py --require-source
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe scripts/analyze_capture.py --old evidence/data/original_5mhz_ch01.csv --new evidence/data/corrected_5mhz_ch01.csv --output reproducibility_output
```

Expected output: a JSON metrics file and, with matplotlib installed, a waveform comparison PNG in `reproducibility_output/`. This is a new output folder, so you do not overwrite tracked historical results. The supplied historical comparison uses different logical channels and independent captures; it is not a controlled same-channel firmware A/B experiment.

Open the JSON and find:

- **Sample count and counter continuity:** did the recorded sample indices progress as expected?
- **Raw-to-signed mapping:** do both reported representations agree with the actual RTL of this release?
- **Status values:** do readiness/validity bits match the documented meaning for this firmware?
- **Fitted frequency, amplitude and DC offset:** describe the measured signal in code units.
- **Residual RMS and R²:** describe how closely the waveform resembles a sine. A high R² alone cannot establish correct bit ordering or calibrated analog performance.

The original and corrected captures are already published evidence. See [four-channel observations](FOUR_CHANNEL_VALIDATION_20261112.md) for the separate four-channel report.

## 4. Exercise B — compute SINAD and ENOB without hardware

The following deliberately synthetic illustration uses Python's standard library. It is not a measurement from the board. The constructed residual contains a second harmonic and a third harmonic; the record covers complete periods, so the deliberately chosen harmonics are orthogonal to the fundamental.

```python
import math

n = 64
peak = 1000.0
phase = [2 * math.pi * k / n for k in range(n)]
fundamental = [peak * math.sin(p) for p in phase]
residual = [10 * math.sin(2 * p) + 5 * math.cos(3 * p) for p in phase]
samples = [s + e for s, e in zip(fundamental, residual)]

signal_power = sum(s * s for s in fundamental) / n
error_power = sum((y - s) ** 2 for y, s in zip(samples, fundamental)) / n
sinad = 10 * math.log10(signal_power / error_power)
enob = (sinad - 1.76) / 6.02
print(f"SINAD: {sinad:.3f} dB; ENOB at test level: {enob:.3f} bits")
```

Expected: SINAD approximately 39.031 dB and ENOB at the test level approximately 6.191 bits. Real captures require fitting the fundamental, estimating residuals, checking clipping, accounting for sample-clock assumptions and separating noise from harmonics using a documented method. Do not confuse ENOB at a given stimulus level with the advertised bit width or near-full-scale converter performance.

The other dynamic metrics are:

| Metric | Interpretation |
| --- | --- |
| SNR | Fundamental signal power relative to noise, with the specified harmonic exclusions |
| SINAD | Fundamental signal power relative to noise plus distortion |
| THD | Combined harmonic power relative to the fundamental (specify harmonics counted) |
| SFDR | Fundamental relative to the largest measured unwanted spectral component (specify method) |
| ENOB | A conventional SINAD-derived effective bit estimate |

A source, splitter, cable and input loading can all affect these metrics. A generator's dBm setting is not a measurement of voltage at an ADC input. See [RF evidence review](RF_STIMULUS_EVIDENCE_REVIEW.md).

## 5. Exercise C — read the implementation

Follow the [actual module hierarchy](../README.md#4-the-actual-module-hierarchy) in the source snapshot: top-level, SPI initialization, clock forwarding, input delay, DDR unpacking, sample formatting, then the two ILAs.

Questions worth answering before attempting changes:

1. Why does the ADC send a forwarded clock instead of relying on an unrelated FPGA clock?
2. Which two edge samples form each pair of bits?
3. How does a matching bitstream/probe pair help identify the captured signals?
4. Why test known digital patterns before interpreting an analog sine?
5. Why are positive timing slacks necessary but not sufficient to establish correct analog acquisition?

## 6. What to do when ready for hardware

Start with the [rebuild instructions](../README.md#12-clone-test-and-rebuild-a-bitstream) and [hardware procedure](../README.md#13-program-hardware-and-capture-samples). Before changing connections, verify the board revision, safe input range, matching debug artifacts and fixture. Keep the RF output disabled while changing connections or programming. Do not program a different board from this repository's pin constraints.

Use the [digital-pattern protocol](DIGITAL_PATTERN_VALIDATION_PROTOCOL.md) for link diagnostics, the [characterization handoff](ADC_CHARACTERIZATION_HANDOFF.md) for the broader evidence checklist and the [release review guide](ENGINEERING_RELEASE_REVIEW.md) for comparisons and rollback.

**Scope:** Learn with the published baseline. A successful offline exercise or build is not hardware qualification; a successful hardware pilot is not production signoff.
