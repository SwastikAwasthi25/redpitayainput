# Digital test-pattern validation protocol

This is a generic engineering test procedure for a four-channel, 14-bit ADC interface. It complements the existing experimental ILA documentation; it is not a new firmware release or a scientific qualification report.

## Capture acceptance criteria

1. Identify the programmed image and matching probe configuration. Record the converter coding mode, sample clock assumption and delay setting.
2. Select the ADC's internal digital test pattern using its device-specific documentation. Leave the external generator disabled.
3. Acquire independent complete capture windows. Keep the original data private when publication clearance has not been established.
4. Decode all channel words as unsigned 14-bit containers before comparing their bit patterns. For offset-binary to two's-complement conversion, the sign-bit XOR is 0x2000, provided the converter really is configured for offset binary.
5. Check sample indices, modulo counter continuity, readiness/validity and any available sticky loss indicators using the status definition of the actual firmware version. Never infer a new status layout from an older release.
6. Compare every channel word against the expected pattern, count mismatching words and individual XOR bit positions, and retain the capture identity and analysis parameters.
7. Use independent test patterns and repeat at different input-delay settings. Distinguish finite observed error counts from an operating-margin or BER guarantee.

## Reference comparison algorithm

The following standalone Python function compares a single channel against two alternating expected 14-bit words. Set the phase from a declared expectation or choose it once from the first valid word; do not independently reselect the phase at each sample.

```python
def compare_alternating(words, first, second):
    if not words or first == second:
        raise ValueError("nonempty samples and distinct expected words required")
    if not all(isinstance(x, int) and 0 <= x < (1 << 14)
               for x in [first, second, *words]):
        raise ValueError("expected unsigned 14-bit containers")
    lane_errors = [0] * 14
    word_errors = 0
    for i, observed in enumerate(words):
        expected = second if i % 2 else first
        difference = observed ^ expected
        word_errors += bool(difference)
        for bit in range(14):
            lane_errors[bit] += (difference >> bit) & 1
    return {
        "words": len(words),
        "word_errors": word_errors,
        "observed_bits": 14 * len(words),
        "bit_errors": sum(lane_errors),
        "lane_errors": lane_errors,
    }

# Synthetic examples only; these are not bench measurements.
assert compare_alternating([0, 0x3fff] * 4, 0, 0x3fff)["bit_errors"] == 0
assert compare_alternating([0, 0x3ffe], 0, 0x3fff)["bit_errors"] == 1
```

This function is only the word-comparison component. Validate CSV structure, capture length, sample continuity, status and cross-channel behavior separately before accepting a capture.

## Limits and follow-on tests

An alternating all-zero/all-one sequence exercises both logic levels but cannot uniquely identify bit permutations. A checkerboard sequence provides additional edge/bit-order coverage but cannot resolve all same-parity permutations. Both period-two sequences can miss even-sample slips. A counter in one clock domain is not a source counter in another domain.

Sweep input delay using documented and independently verified hardware configurations. Record passing and failing settings, preserve the known-good image, and verify the selected setting again. Do not claim a measured eye width from a single passing tap. Use controlled analog stimuli and independently established connector mapping for subsequent analog testing; a digital pattern test does not establish SNR, ENOB, analog bandwidth, calibrated gain or absolute channel alignment.

For any published results, distinguish observed sample counts from a continuous recording, disclose unresolved timing/CDC findings, and obtain applicable lab publication clearance before sharing new measurements or implementation artifacts.
