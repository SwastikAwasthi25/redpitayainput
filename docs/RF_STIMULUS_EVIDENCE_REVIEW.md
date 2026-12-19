# RF stimulus evidence review

This checklist is for offline review of oscilloscope and spectrum-analyzer exports before interpreting ADC dynamic metrics. It is a generic procedure, not a characterization result or an IEEE 1241 conformance statement.

## Record identity and reference plane

- Preserve the original export and its digest. Record generator frequency and level separately from analyzer markers and filenames, and resolve any conflicting labels with the operator.
- Record cable/adapter chain, load impedance, scope attenuation setting, analyzer input attenuation, RBW/VBW, detector, preamplifier, averaging mode and span. Check the actual exported settings rather than assuming requested settings were applied.
- Distinguish a direct terminated bench measurement from voltage at the board input. A tee connected to two instruments changes the fixture and can change the delivered signal; comparison measurements should use a documented, reproducible reference plane.
- For a sinusoid across a known resistive load, the equivalent power is \(P=V_{pp}^2/(8R)\). This conversion does not establish traceable instrument calibration or account for fixture loss.

## Time-domain checks

Validate finite samples and monotonic timestamps; infer the exported sample spacing from the file rather than equating it with the acquisition setting. Record raw peak-to-peak and sine-fit amplitude separately. Fit a DC term and sine/cosine coefficients; compare odd/even subsequences against the same timebase to flag export-phase artifacts. Preserve a long, native-resolution trace when short exports appear processed. A scope-fit harmonic is a combined source-and-scope observation.

## Spectrum checks

1. Parse the selected trace only, checking the declared point count and frequency order. Inspect the local peak near the requested carrier instead of accepting a global maximum or stale marker.
2. For harmonic order \(h\), inspect the neighborhood of \(h f_0\); compare its peak to the carrier in the same trace to calculate apparent dBc. Compare the harmonic neighborhood with a local noise-floor estimate, excluding the candidate tone region.
3. Averaging reduces random trace fluctuations but does not replace a suitable resolution bandwidth. Use a narrower RBW and documented sweep settings when a candidate is near the noise floor.
4. The exported frequency spacing and RBW are distinct. Broad swept positive-peak traces may contain a tone in a detector bucket even when the displayed coordinate differs from its true frequency. Do not report bucket coordinates as precise frequency estimates. For quantitative work, use an appropriate narrow span and sufficiently fine grid.
5. Check repeatability and analyzer-generated distortion (for example, via a controlled attenuation comparison where suitable); retain unresolved components as such. A detected harmonic in one setup is not an independently certified source-only harmonic or purity claim over all stimulus settings.

## ADC interpretation

Use the measured board-input amplitude and a qualified reference for absolute gain or full-scale metrics. An unknown source/measurement discrepancy is an explicit hold, not a numeric correction factor. Keep dynamic pilot results, noise, gain, linearity, bandwidth, jitter, crosstalk, phase/delay matching and controlled repeatability as separate acceptance gates. Record the evidence each gate actually supports and leave unsupported claims open.

Raw lab traces, hardware configurations and unpublished numerical results are outside the scope of this checklist.
