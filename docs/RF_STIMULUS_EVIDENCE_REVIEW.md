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

## Derived-record reconciliation

Before requesting new acquisitions, verify the digest of each report and cross-reference each derived record to its original capture identity. Check that the condition grid is complete, channels are mapped to the expected capture interface, repeated records are unique, and summary CSVs agree with their canonical report. Recompute group means, extrema, relative level changes and channel spread from the record-level metrics; preserve the original averaging convention (for example, mean of record dB values versus pooled linear powers).

For a sine fit with peak amplitude A and residual RMS r, the signal power estimate is A²/2 and the SINAD estimate is 10 log10(A²/(2r²)). When a harmonic projection partitions residual power into harmonic and non-harmonic components, check the identity 10^(-SINAD/10) = 10^(-SNR/10) + 10^(THD_dBc/10) at record level, with consistent units and reference. This identity tests arithmetic consistency, not the validity of the original spectral algorithm or raw samples.

Use an explicit full-scale code reference for dBFS. An ENOB indicator computed as (SINAD - 1.76)/6.02 from a low-amplitude tone must not be presented as a measured full-scale ENOB. For nominal sample rate Fs, fold an analog harmonic h*f0 into [0, Fs/2] when inspecting sampled data. Do not equate source harmonic dBc with aggregate sampled THD or with a largest-bin SFDR estimate. A comparison between direct-source and system-path response taken at different reference planes or sessions is a diagnostic flag, not a calibrated de-embedding.

If a scalar report cannot identify the relevant spectral peak or harmonic, select only the necessary existing raw captures, verify their original hashes and audit the time-domain decode and spectrum before scheduling new experiments. Report-level checks and raw-data checks are separate evidence grades.

## Level-dependent residual diagnostics

For targeted raw-audit results at multiple excitation levels, retain a per-record list of the strongest residual spectral bins after fundamental removal, not just their scalar SFDR. Aggregate the dominant-bin counts for each condition and channel. Compare bin locations with folded harmonic frequencies using the actual exported transform bin spacing as a resolution limit; proximity is evidence of consistency, not unique causal identification. A low-frequency maximum can represent a colored-noise band rather than a resolved deterministic tone.

Report the projected harmonic levels separately from aggregate THD. With identical signal reference and a consistent projected power partition, the non-harmonic share of total residual power is 10^((SINAD - SNR)/10). Thus, the largest individual harmonic can limit SFDR while the sum of other residual components limits SINAD. Comparing this share and the dominant-bin distribution between levels helps choose a follow-up test without repeating all captures.

After a raw audit, record input provenance, decode guards, independent fit or search method, metric comparison tolerances, and any mismatches. An audit that runs on a measurement computer can export a compact derived-only report with original capture identities; distinguish locally executed raw checks from downstream verification of that derived report. Keep both grades of evidence explicit.

## Multi-output fixture balance and reference-plane checks

With the device under test disconnected, characterize the distribution network under a declared reference load. Disable the source during connection changes, retain the same measurement lead and instrument settings for each port, and terminate other outputs in their intended reference impedance. Record each physical branch identity, cable routing, splitter configuration and source setting independently of the exported waveform. Capture a direct source reference in the same session. For a cascade, a matched reference load characterizes the fixture only; it may not reproduce a complex or high-impedance converter input.

For each branch and frequency, obtain the fundamental peak-to-peak amplitude from an independently checked sine fit. Report raw peak-to-peak, fitted frequency and within-record amplitude variation separately. Segment consistency within one acquisition does not establish repeatability across reconnections.

With the same source and reference impedance, branch amplitude spread is 20 log10(Vmax/Vmin). A branch frequency ratio is 20 log10(Vbranch(f2)/Vbranch(f1)); a fixture insertion-loss estimate additionally requires the direct reference amplitude at each frequency, the same source setting and reference plane, and a documented uncertainty budget. A comparison to a prior direct measurement can be useful as a screen but is not calibrated insertion loss. Do not conflate branch spread with frequency response or compare the fitted voltage across different load conditions as if they were equivalent.

When outputs form strongly matched subgroups but differ between groups, inspect the shared upstream path and stage depth before blaming individual end branches. Test the relevant upstream split independently with the other port correctly terminated, then isolate downstream assemblies and leads one at a time. Preserve the original evidence; do not infer a specific component fault from an amplitude pattern alone. If a fixture-screening spread conflicts with an earlier system-channel spread, reconcile port mapping, reference-plane loading, topology and session state before attributing the difference to converter gain or applying any correction.

## Fixture remediation and requalification

If a defective or intermittent lead is identified, mark it out of service and preserve the failed configuration's raw records. Assign a new fixture revision after correcting the problem. Record the lead identity and its position, component/port assignment, termination scheme, and any concurrent changes. Where several variables changed, a recovered response supports the corrected configuration but does not uniquely establish the contribution of each changed component.

Recheck every distribution output under the same source settings and declared matched-load conditions. Compare the pre- and post-correction maximum-to-minimum amplitude spread, retaining the individual fitted fundamental values and acquisition identities. A balanced response at one frequency and level is an engineering screen only; qualify the in-band reference point and same-configuration direct reference before extracting frequency response or insertion loss. A previous reference acquired with a different cable state cannot establish calibrated loss in the repaired fixture. Preserve historical board measurements without applying corrections from the new fixture unless their original load, stimulus, routing, and voltage reference can be independently reconciled.

## Discrepancy-first instrument and fixture preflight

Pause the acquisition campaign when an unexpected discrepancy appears. Before attributing it to the device under test or scheduling a complete sweep, check the instrument settings and calibration status, source frequency/level and output condition, scope impedance/coupling/attenuation, connector condition, correct termination, port mapping, and the identity and condition of every lead in the affected path. Obtain a direct source reference with a known-good measurement lead and a documented reference impedance. Where necessary, substitute a known-good cable or use an independent instrument reference, changing one variable at a time. Recheck one affected condition under the corrected configuration before expanding the measurement grid. Record the preflight result, retain the original data, and repeat only conditions whose measurement validity depends on the changed configuration.

For a two-frequency matched-load check, use an in-band reference and measured direct-scope amplitude at each frequency. For an unchanged fixture, division paths can be compared using 20 log10((Vbranch(f2)/Vdirect(f2))/(Vbranch(f1)/Vdirect(f1))). This removes the measured direct-reference amplitude ratio for the screening comparison but is not a device-input voltage calibration, a full-band sweep, or uncertainty-qualified de-embedding. Apply the same reference impedance and reconcile source/fixture state before comparing datasets.

## Paired scope-plane and converter amplitude screening

A characterized source or matched-load splitter output does not establish the voltage at a high-impedance converter input. For a low-level engineering pilot, a short tee at the driven input can connect the source and a correctly terminated oscilloscope through a known-good monitor lead. The scope's termination provides the monitor branch load; do not add another termination in parallel without accounting for it. Record the physical reference plane, monitor impedance and cable, source settings, driven connector, and termination of unused inputs. Verify input range and safe voltage before increasing stimulus. A direct high-impedance acquisition is a distinct load condition and must not be pooled with the tee-loaded acquisition as though they were identical.

For each condition, retain the oscilloscope observation alongside the ADC fundamental amplitude and acquisition identity. Use a sine fit to estimate ADC peak-to-peak amplitude in codes, then divide by observed scope peak-to-peak voltage to obtain a scope-plane conversion factor. Compare these factors across levels or channels rather than normalizing to nominal generator settings alone. Check mapping, code consistency, capture counters, clipping, and residuals before using a record. Independent ILA captures do not establish inter-channel phase synchronization. A single-point per-channel comparison is a gain-matching screen; a two-level comparison is a local response screen, not a DNL/INL, full-scale linearity, or absolute calibration result. Scope accuracy, cable loss, mismatch, input loading, and repeatability remain uncertainty contributors.

If an acquisition is taken with a different physical topology from that described by the original capture script, retain the original metadata and raw files. Record the operator-confirmed correction in a separate, versioned sidecar linked to the original record identities and hashes; do not silently rewrite or retake otherwise usable evidence. Keep numerical measurement results and internal artifacts in the authorized private evidence set pending publication review.

## Reference discrepancies and multi-channel pilot audit

Record the measured monitor voltage and the nominal voltage implied by the generator setting as different fields. A nominal value cannot substitute for an inconsistent measured reference. When a capture has valid digital samples but an unresolved voltage reference, retain it for code-domain analysis and mark voltage-normalized gain and response as unavailable. A subsequent direct matched-load reference checks the source and instrument path; it does not retroactively measure the voltage at the converter input in a different fixture. If a tee is connected through separate transmission lines, the scope and converter planes may differ because of mismatch and electrical length, even when the monitor input is correctly terminated.

Use sequential single-input excitation with appropriately terminated unused inputs when identifying channel mapping or screening driven-to-undriven tone coupling. A multi-output fixture driving every input is a separate common-stimulus system test. For repeatability, distinguish independently acquired records from repeated processing of a single raw capture. Inspect each channel for fitted frequency, fundamental amplitude, clipping, residual metrics and repeat spread. Compare channel amplitude spread and response across frequencies as fixture-inclusive observations unless the converter-input stimulus is independently qualified under the same loading. Independent acquisition triggers do not establish relative phase, delay or synchronized capture.

For the final offline reconciliation, inventory the original raw files by digest, verify channel and record identities, and retain explicit links to any superseded metadata and correction sidecars. Recompute selected record metrics using the declared decoder, sampling-rate assumption and harmonic-folding convention. Keep separate acceptance states for raw-data integrity, valid code-domain metrics, voltage-reference validity and characterization coverage. A successful offline audit does not resolve a disputed analog reference or complete unmeasured linearity, bandwidth, jitter or uncertainty requirements. Export only the derived evidence needed for authorized review; raw captures remain local.

## Fine-sweep troubleshooting near the upper measurement band

When the scope voltage collapses only after the converter branch is attached, first hold the affected condition. Do not compensate by raising source power or substituting nominal voltage. Compare three documented configurations under constant source settings: direct matched-load scope reference; tee with a known matched load replacing the converter; and the tee connected to the converter. The substitution is a fixture diagnostic, not a measurement of converter input impedance. A high-impedance input can have frequency-dependent capacitive loading; cable electrical length, reflections and frontend response may matter. Scalar voltage alone cannot determine complex impedance or identify a unique causal mechanism.

If repeatable, collect a finer scope-only sweep over the affected frequency interval while retaining every reported point. Record the actual frequency, measured peak-to-peak voltage, reference-plane identity and source setting. For adjacent points report the voltage difference, and relative to a declared reference point report:

- percentage change = 100 × (V(f)/V(ref) − 1);
- amplitude ratio in dB = 20 log10(V(f)/V(ref)) for positive measured amplitudes.

Plot the measured voltages and normalized values separately, label scope-only observations distinctly from captured ADC results, and do not interpolate unmeasured dynamic metrics. A monotonic monitor-voltage trend does not by itself demonstrate ADC clipping, intrinsic converter bandwidth, or a calibrated pole. An independently characterized input-plane fixture and, where appropriate, low-level complex reflection measurements are needed before assigning a physical cause.

## Partial-range and repeatability reporting

Keep sine-histogram coverage, interior empty-code counts, grouped width/transition deviations, and individual-code DNL/INL separate. A grouped interior screen cannot certify missing-code performance over the full conversion range. Document the number of selected samples, analyzed interval, model assumptions and finite counting uncertainty. For repeated sine fits, the peak spread is 100 × (max(A) − min(A))/mean(A); for a restart comparison report before and after means as a separate signed relative change. Neither quantity is an instrument uncertainty budget. Retain raw evidence locally and release only approved results.
