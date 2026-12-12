# Analog ADC measurement record template

Use one copy per independently configured bench run. This generic template records acquisition conditions, supports reproducible comparisons and prevents an uncontrolled acquisition from being mistaken for a calibrated measurement. It contains no measured lab results or firmware changes.

## Run metadata

| Field | Recorded value |
| --- | --- |
| Run ID / UTC timestamp | |
| Board model and revision | |
| Firmware / probe-file SHA-256 | |
| Capture software version / analyzer revision | |
| Logical channels and confirmed physical input mapping | |
| Sample rate (nominal or independently measured) | |
| Capture length / count | |
| Instrument models and calibration status | |
| Input range, attenuation and safe voltage limit | |
| Source frequency, amplitude, DC offset and load setting | |
| Measured voltage at board input / measurement uncertainty | |
| Filter, attenuator, cable and termination arrangement | |
| Power supply / connected interfaces / environmental conditions | |
| Capture file manifest / SHA-256 fingerprints | |

For unverified settings, write "unknown"; do not infer a physical setup from a filename or script flag.

## Capture acceptance

- [ ] Input connection and safe amplitude verified before enabling stimulus.
- [ ] Correct firmware/probe identities and expected capture cores verified.
- [ ] Expected row count, numeric coding, status and modulo counter continuity checked.
- [ ] No clipping for dynamic-performance tests; deliberate code-density overdrive is separately documented and must stay within the verified safe input rating.
- [ ] Independent records preserved without overwriting originals.
- [ ] Physical changes, rejected records and reasons recorded.
- [ ] Acquisition validity distinguished from analog specification compliance.

## Terminated-input noise

Record termination impedance and placement for every input, source disconnected/disabled status, and per-record DC mean and population standard deviation in correctly decoded ADC codes.

For records of lengths N_i, means m_i and population standard deviations s_i, report pooled within-record RMS as sqrt(sum(N_i * s_i^2) / sum(N_i)). Report variation of m_i separately. Do not confuse pooled within-record RMS with RMS including between-record offset drift. Convert codes to volts only when the code-to-voltage scale is independently established.

For a spectral review, record sample-rate assumption, FFT length, window, normalization and bin spacing. Identify peaks as bin estimates with appropriate resolution; a peak or harmonic coincidence does not establish the physical interference source.

## Dynamic performance and controlled comparisons

Report measured input frequency and amplitude, SNR, SINAD, THD, SFDR and ENOB with the analyzer definitions, window, excluded bins and uncertainty. Distinguish source-limited measurements from converter-only performance. For bandwidth, keep the measured board-input amplitude controlled across frequency. For crosstalk, identify aggressor and victims and distinguish absolute victim level from level relative to the aggressor.

Change one setup variable per isolation comparison; preserve the baseline and repeat when a meaningful change needs confirmation. For repeatability, distinguish records acquired in one session from separate-day or restart measurements. For multi-channel phase comparisons, independently establish synchronization and channel mapping before interpreting absolute sample alignment.

## Summary

| Metric / units | Estimate | Spread / uncertainty | Record IDs | Qualification or limitation |
| --- | --- | --- | --- | --- |
| | | | | |

Record remaining blockers and the next measurement decision. Keep unpublished raw data, diagnostic implementations and detailed institutional results local until release approval. Completing this template does not establish IEEE compliance.
