# December ADC characterization — collaborator handoff
       
Handoff checkpoint: 16 December 2026. This index tracks the existing engineering evidence for the standalone four-input ADC validation, not the ADC–VDIF recorder. The project owner reports supervisor permission for public release of the requested evidence. The index does not establish scientific signoff.

**Transfer status: published to `main` on 16 December 2026.** The acquisition workstation completed collection and pushed the original evidence in [commit f3a6560](https://github.com/SwastikAwasthi25/redpitayainput/commit/f3a656036e2af3ad08a82be353b48f03bc17006c). The [evidence bundle](../evidence/characterization_20261213/) contains 785 committed files, including 400 primary capture CSVs, historical comparison captures, mapping and checkerboard evidence, 18 companion scripts, review reports and the spectrum archive. The transfer manifest contains 784 entries (excluding itself). Collection checks passed on the acquisition workstation; the published manifest's five requested review hashes and spectrum archive hash match the recorded identities. This is not a fresh independent reanalysis of every published capture.

### Recipient verification

Clone or update the repository (use a clean checkout if local changes exist), then run from the repository root:

```bash
python scripts/verify_handoff_manifest.py evidence/characterization_20261213
```

Expected: `HANDOFF_LISTED_FILES_HASH_MATCH=784`. See [collection status](../evidence/characterization_20261213/collection_status.json), [transfer manifest](../evidence/characterization_20261213/SHA256SUMS.csv), [original review and capture directories](../evidence/characterization_20261213/pipeline/), [companion scripts](../evidence/characterization_20261213/companion/scripts/) and [spectrum archive directory](../evidence/characterization_20261213/companion/spectrum/). Original scripts may require path adaptation; review before execution. Do not run acquisition/programming scripts merely to inspect evidence. The transferred bundle is preserved unchanged.

## Primary capture inventory

| Group | Original run directory | Capture CSVs |
| --- | --- | ---: |
| Terminated noise, earlier | hw56b_20261212_155903_845 | 40 |
| Terminated noise, later | hw56b_20261213_130025_630 | 40 |
| IN1 leakage | hw66a_20261213_132231_581 | 20 |
| IN2 leakage | hw66a_20261213_132843_453 | 20 |
| IN3 leakage | hw66a_20261213_133233_106 | 20 |
| IN4 leakage | hw66a_20261213_133540_248 | 20 |
| Dynamic, -10 dBm, 1 MHz | hw62a_20261213_120159_936 | 20 |
| Dynamic, -10 dBm, 5 MHz | hw62a_20261213_120923_141 | 20 |
| Dynamic, -10 dBm, 10 MHz | hw62a_20261213_121215_604 | 20 |
| Dynamic, -10 dBm, 20 MHz | hw62a_20261213_121546_833 | 20 |
| Dynamic, -10 dBm, 30 MHz | hw62a_20261213_121855_193 | 20 |
| Dynamic, -10 dBm, 60 MHz | hw62a_20261213_122231_975 | 20 |
| Dynamic, -4 dBm, 1 MHz | hw60b_20261213_120616_387 | 20 |
| Dynamic, -4 dBm, 5 MHz | hw62c_20261213_124259_986 | 20 |
| Dynamic, -4 dBm, 10 MHz | hw62c_20261213_123810_213 | 20 |
| Dynamic, -4 dBm, 20 MHz | hw60d_20261213_123338_644 | 20 |
| Dynamic, -4 dBm, 30 MHz | hw60d_20261213_123048_465 | 20 |
| Dynamic, -4 dBm, 60 MHz | hw60d_20261213_122611_767 | 20 |

Total: 400 primary CSVs, comprising 80 noise, 80 leakage and 240 dynamic records. Each ILA CSV contains two logical channels and 4096 samples per channel. The two ILA cores do not establish absolute simultaneous four-channel alignment.

## Review identity index

| Review | Folder | Report SHA-256 |
| --- | --- | --- |
| 58B | review58b_20261212_171437_509 | 6F554B41A9587D3540280444B62F7D34F56320174657203A89E7AF5C04F9916E |
| 63A Fix1 | review63a_fix1_20261213_072214_230506 | 05E41A8149DC24F5F7E4645FCC1CB094177E303FC19ED2BF44F9730B6F36B9FA |
| 64A | review64a_20261213_073634_119830 | 2618DAC8362F6ACA702BBA27637A1AA8A8F97E4D49322748AF7E4C74E4ECE777 |
| 65A | review65a_20261213_073834_631469 | DE54B65B8247177C262A92A3D1D9D1238E2B0A7169785E9557DD190F032374D5 |
| 67 | review67_20261213_081026_544556 | C97C16F4EF2C7140E5573ABD3769BAC8491660215B075ED5B84FFE233B0FEA63 |

The supporting checkerboard sweep has 96 sweep captures; the pinned snapshot includes auxiliary CSVs and must be distinguished from the sweep count. Preserve historical and rejected data as separate scopes. Use the [manifest verifier](../scripts/verify_handoff_manifest.py) on the transferred bundle and independently recompute measurement metrics. Original reviewers may depend on absolute Windows paths or additional protected build inputs.

## Setup questions

- Both terminated-noise runs used the Step 56B acquisition script, which sets JTAG to 250000 Hz and checks readback. This is the documented programmed JTAG frequency; it is not a measurement of the actual ADC sampling frequency.
- The normal volatile FPGA image was restored on 13 December before the later noise run. A specific physical cause of noise reduction has not been established. Exact adapter changes, power-cycle history, cable and grounding differences are not confirmed.
- For the terminated-noise runs, the operator confirmed all four inputs terminated and generator disconnected. For the single-driven-input leakage runs, the other three inputs were terminated. LV/HV jumper positions and the driven-input load were not independently recorded; do not infer them from amplitude.
- The dynamic runs used three cascaded two-way splitters, according to the operator. Exact model numbers, frequency response, insertion loss and filter inventory are unconfirmed.
- The later terminated-noise run reported RMS values of 5.9779, 6.0828, 6.6490 and 6.5171 codes for CH0–CH3, respectively. The previous values were 23.5411, 31.2013, 11.6480 and 5.9873 codes. The observed reduction in the nominal 244 kHz band is not proof of a particular root cause.
- All twelve current directed leakage paths were measured in the engineering pilot; reported mean ratios ranged from -57.74 to -76.37 dB. These are observed system-path tone ratios, not certified ADC-only isolation.

## RF source survey

The original SSA3032X broad-sweep archive is named `A (1).zip` and has SHA-256 `293c8fea8c9d1fa3bfdb7b6127ee7e31abcd0916d98521f766952c05ef2d8447`. Twelve trace files were inspected: 751 points each. Filename example `30.10.csv` means 30 MHz at a nominal -10 dBm source setting. Marker metadata can be stale; peaks below are selected from the actual trace in the expected fundamental region.

| MHz | -10 dBm trace peak (dBm) | -4 dBm trace peak (dBm) | Auto RBW |
| ---: | ---: | ---: | --- |
| 1 | -11.83 | -5.83 | 100 kHz |
| 5 | -11.91 | -5.90 | 300 kHz |
| 10 | -12.01 | -6.00 | 1 MHz |
| 20 | -12.03 | -6.06 | 1 MHz |
| 30 | -12.19 | -6.24 | 1 MHz |
| 60 | -12.28 | -6.29 | 1 MHz |

Additional trace audit: in the nominal -10 dBm files at 5, 10, 20, 30 and 60 MHz, the largest recorded point occurs at the lower sweep boundary (100 kHz), at -9.93, -8.73, -8.72, -8.70 and -8.69 dBm respectively. The table above describes the expected fundamental region, not the global maximum. The boundary feature requires a controlled narrow-span/attenuation check; it is not yet established to be a real generator spur. Do not use these broad traces alone to certify source purity.

The broad sweep does not establish weak-harmonic source purity. Narrow-RBW harmonic checks, actual board-input voltage measurement, calibrated dynamic performance and bandwidth, linearity, jitter, phase/delay matching and separate-session repeatability remain open. The oscilloscope archive B.zip contained empty CSVs and is not a voltage measurement.

The earlier approximate engineering workload estimate is not a formal percentage of completed IEEE 1241 tests. Use the actual evidence and measurement scope to decide which tests need further work.

## 17 December — repeated scope voltage check (Step 68B Fix1)

The three-file rehearsal archive `PartB_rehersed_68B.zip` (SHA-256 `FA3106FC71B6D839BFB691972C9683D534877D8AD045D026BE401B1F5F88237F`) was inspected offline. Each trace declares 64000 positions, 1 GSa/s, 100 mV amplitude scale and 4 mV resolution. The operator reports that an external 50-ohm terminator was connected throughout; its resistance, location and RF behavior have not been independently verified.

| Setting | Fitted fundamental Vpp | Fitted frequency | Disposition |
| --- | ---: | ---: | --- |
| 1 MHz, -10 dBm | 414.233 mV | 1000003 Hz | Repeatable but absolute reference unresolved |
| 60 MHz, -10 dBm | 743.954 mV | 60000241 Hz | Repeatable but absolute reference unresolved |
| 60 MHz, -4 dBm | Not accepted | Not fitted | 16644 nonnumeric positions and 17057 samples at -524 mV |

The complete numeric traces were fitted by least squares to a sinusoid plus DC offset, refining frequency near the FFT peak using the nominal exported sample interval. A nominal -10 dBm sine delivered into 50 ohms corresponds to 200 mVpp. The observed disagreement is +6.32 dB at 1 MHz and +11.41 dB at 60 MHz. Do not infer generator output power from the scope readings until the load and scaling are verified. Next: controlled same-cable comparison against the spectrum analyzer at 1 MHz, test the scope with and without a known RF termination, confirm 1x channel scaling, and only then repeat the 60 MHz check with sufficient vertical headroom. Absolute board-input voltage and source qualification remain on HOLD. Raw rehearsal traces are not included in this documentation commit.
