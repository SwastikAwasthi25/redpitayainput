# ADC acquisition evidence — 23 December 2026

Companion to the [graph atlas](../README.md), [acquisition map](../ACQUISITION_MAP.csv), [methodology](../METHODOLOGY.md) and [raw/source index](../RAW_AND_SOURCE_FILE_INDEX.csv). The repository owner requested publication of the available measurement evidence.

- **raw/**: original scope, spectrum-analyzer and ILA waveform CSVs, compressed in native source archives where applicable. 66 nonempty raw CSV members/files. Step 89 contains twelve original terminated-noise CSVs only, without workstation logs.
- **derived/**: received condition summaries, per-record metrics, histogram counts, spectra, hash inventories and campaign reports.
- **timing_reports/**: routed timing/CDC/DRC reports (not new acquisitions).
- **analysis_packages/**: previous offline reconciliation and fixture qualification packages plus supporting offline analysis source/results.
- ARCHIVE_MANIFEST.csv records SHA-256, byte count, original source archive and publication treatment. MEMBER_MANIFEST.csv pins individual members; raw waveform CSV bytes are preserved. Certain non-waveform reports remove workstation identifiers and local lab-root paths; their archive hashes differ.
- Historical B.zip contained 12 zero-byte CSVs and is not included as measured data. No missing capture is synthesized. Full original ILA datasets for some earlier sweeps and Step 92A/B are still lab-local; see the acquisition map for availability. No claim of a new acquisition, calibrated full-scale ENOB, full production qualification, or physical cross-domain time alignment is made.

## Usage

Download a source archive, extract it under its original capture folder names, and verify SHA-256 against the manifest. Data are archived rather than duplicating tens of megabytes of uncompressed waveform text; individual CSVs retain native instrument column headers. Original analysis may refer to local Windows paths; relocate to your local evidence root. Redacted public review packages are for interpretation, not byte-identical reruns of an original manifest lock. Graph atlas numerical tables are independently available under ../data/.
