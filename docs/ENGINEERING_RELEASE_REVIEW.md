# Engineering release review and evidence checklist

This is a **reusable review procedure**, not a new firmware release or report of new measurements. Use it with the existing public baseline and any separately authorized candidate. A readable report must distinguish what was actually tested from what is still an assumption.

## 1. Define the scope before testing

| Level | Evidence required | Does not establish |
| --- | --- | --- |
| Buildable | Reproducible source, tool versions, successful synthesis and implementation | That the image works on a physical board |
| Digital capture | Correct image/probe identity, readiness, counters, coding and known-pattern checks | Analog accuracy or a calibrated timing margin |
| Engineering functional comparison | Controlled stimulus, repeated captures, a comparison with the working baseline and documented rollback | Full-frequency or full-range equivalence |
| Calibrated characterization | Traceable references, adequate measurement coverage, defined load and uncertainty | Production approval without applicable review |
| Production qualification | Agreed requirements, timing and interface closure, repeatability, release review and approvals | Unspecified operating conditions |

A PASS applies only to its stated level and test conditions. A test can be successful at one level while later levels remain open.

## 2. Candidate review gates

```mermaid
flowchart TD
    A["Identify baseline and candidate sources"] --> B["Verify simulations and routed implementation"]
    B --> C["Match bitstream + probes"]
    C --> D["Confirm safe fixture and program baseline"]
    D --> E["Capture and verify baseline"]
    E --> F["Program candidate under controlled conditions"]
    F --> G["Capture candidate using unchanged stimulus"]
    G --> H{"Integrity and comparison pass?"}
    H -->|Yes| I["Record bounded engineering result"]
    H -->|No| J["Retain failure; investigate before rerunning"]
    I --> K["Restore known-working baseline and verify"]
    J --> K
    K --> L["Review publication and release scope"]
```

- Identify the exact source revision, implementation reports, executable artifacts and probes for both images. Preserve the old image.
- Review startup behavior, pin/clock constraints and path-specific timing. Positive global slack under existing constraints is not a board-level guarantee; unconstrained interfaces require separate disposition.
- Verify board compatibility and safe stimulus limits. Disable RF before rewiring or programming; confirm actual instrument state, not just a script response.
- Validate the captured sample schema, counter sequence, status semantics, raw-to-signed mapping and clipping before comparing fitted metrics.
- Compare like with like: same physical input mapping, fixture, generator setting, load, clock assumptions and analysis method. Record whether ILA triggers are independent.
- Select acceptance limits **before** examining the candidate results, and report their rationale. A tolerance is an engineering decision, not an instrument uncertainty.
- A stopped or incomplete run is not a PASS. If resuming after an interruption, only reuse data if their identity, integrity and relevant hardware/fixture conditions still match. Otherwise reacquire the affected condition, not every previous run.
- Verify the known-working baseline after rollback. A programming command returning successfully does not, by itself, prove acquisition is restored.

## 3. Interpreting comparisons

For a positive fitted amplitude A in codes, a candidate B measured under the same conditions has a relative code-amplitude change:

`delta_dB = 20 * log10(B / A)`

For repeated positive amplitudes, a useful repeat span is:

`repeat_span_pct = 100 * (max_amplitude / min_amplitude - 1)`

Calculate a SINAD difference by subtracting the two reported dB values. Keep the individual records, count, aggregation method and original precision. Round only for display. These quantities describe the combined test setup; they do not establish absolute input voltage or intrinsic converter gain.

A finite count of zero mismatches does not demonstrate a zero bit-error rate. A small code-amplitude difference does not demonstrate calibrated channel matching. A common-source test with independent ILA triggers does not prove absolute timing alignment.

## 4. Minimal report template

Copy this table into a **local** report first. Fill in actual values, use UNKNOWN for missing information and leave untested items as OPEN. Do not convert a nominal setting into a measured value.

| Field | What to record |
| --- | --- |
| Purpose and scope | Which behavior is being qualified, under which conditions |
| Hardware and software | Board revision, tool/analyzer version, source revision |
| Firmware provenance | Baseline/candidate bitstream and probe SHA-256 digests; matched pairs |
| Source and fixture | Stimulus frequency/level settings, load, connection map; distinguish measured voltage |
| Capture identity | Capture timestamp, filename/digest, schema, count, clock assumption |
| Integrity gates | Counter, status, raw/signed mapping, clipping, missing samples |
| Compared metrics | Per-channel reference and candidate results, limits, pass/hold rationale |
| Repeats and deviations | Number of repeats, spread, rejected captures, corrections, interruptions |
| Rollback | Which artifact was restored and how it was checked |
| Limitations | Unmeasured quantities, coverage, independent triggers, uncertainty |
| Review and publication | Reviewer decision, approved publication scope, artifact location |

Prefer a machine-readable summary alongside the report. Raw data, binaries, personal identifiers, internal paths and unpublished lab results are not required for public documentation. Keep original evidence and checksums in the approved local archive; public claims must be supported by evidence that can be reviewed under the applicable permissions.

## 5. Repository handoff

- [Beginner guide](BEGINNER_GUIDE.md): concepts and offline reproduction.
- [README](../README.md): public architecture, source map, build and hardware procedure.
- [Digital-pattern protocol](DIGITAL_PATTERN_VALIDATION_PROTOCOL.md): digital capture acceptance.
- [RF evidence review](RF_STIMULUS_EVIDENCE_REVIEW.md): stimulus reference planes and metrology.
- [Characterization handoff](ADC_CHARACTERIZATION_HANDOFF.md): engineering evidence scope and open topics.

Documentation changes must never silently replace the known-working artifacts or turn a bounded engineering result into scientific signoff. Use the release-level definitions above in PR descriptions and review decisions.
