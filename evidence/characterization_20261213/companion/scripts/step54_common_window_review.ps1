# Windows PowerShell 5.1. Offline only.
$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$pipe = 'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221'
$build = "$pipe\build49_20261212_121827_306"
$a = "$build\audit"
$r = "$build\r"
$old = 'D:\a1c3_20261209_065018_1414321\sweep01\alt01\impl_20261212_094108_800\r'
$utf8 = New-Object System.Text.UTF8Encoding($false)
function Hash([string]$p) {
    if (!(Test-Path -LiteralPath $p -PathType Leaf)) { throw "STOP_MISSING_FILE: $p" }
    (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash
}
function Verify([string]$p,[string]$h) {
    if ($h -notmatch '^[0-9A-Fa-f]{64}$') { throw "STOP_INVALID_EXPECTED_HASH: $p" }
    $actual=Hash $p
    if ($actual -ne $h) { throw "STOP_HASH_MISMATCH: $p EXPECTED=$h ACTUAL=$actual" }
}
function ReadText([string]$p) { if (!(Test-Path -LiteralPath $p -PathType Leaf)) { throw "STOP_MISSING_REPORT: $p" }; [IO.File]::ReadAllText($p) }
function RequireMarker([string]$log,[string]$m) { if ($log -notmatch ('(?m)^'+[regex]::Escape($m)+'\s*$')) {throw "STOP_MISSING_MARKER: $m"} }
function AuditManifests {
    Verify "$build\input_hashes.json" 'F2CB058EB0EEF998746CB13F0CD7FE073D7C5900C499F6C71F32C16B237996F3'
    Verify "$build\output_hashes.json" 'C4F9CE0E1F0104B214B451126C43F413318C737F5B05A6EE0B7826CCE3461400'
    Verify "$r\candidate_routed.dcp" '9CA9023C7B0E55C95C051F8F2FD28489FA9E76F3A2BC91EAD5D67D37F5C7CFA9'
    Verify "$pipe\step50_fix1_review_20261212_131615_821.txt" '04E385CFF31459C8A8DD467DA6F42BE973BF7CAA0CE78894A772773827757540'
    Verify "$old\c3_routed_drc.rpt" 'E7F4A186DD550A183DADEFDE1FE9473592E25FC06686EADBAF8999443BFA5087'
    Verify "$old\c3_routed_methodology.rpt" 'C13A07331B1B1984EA5AC8100ABFE1B4152547873BCAD60E45F2D85C26459B67' 
    Verify "$pipe\adc_sweep_tap_ctrl_PIPE.sv" 'B2CCC21A19E73BC21FA80399FB0B41538AA390D23F5EF64AD72850AF1BBB32A6'
    Verify "$old\c3_routed_cdc_unwaived.rpt" '253EA3995518C9E251828D093E83EE3EB738BF52F20CA95CDF53ADC2122D0E75'
    Verify "$old\candidate_routed.dcp" 'EC1E79B0E8B5D616676968423D87B31EB93073865795B2F3A81354F48921E627'
    $inp = (ReadText "$build\input_hashes.json") | ConvertFrom-Json
    # Windows PowerShell 5.1 emits a JSON array as one pipeline object.
    # Assign first, then enumerate the resulting array outside the pipeline.
    $decoded = ConvertFrom-Json -InputObject (ReadText "$build\output_hashes.json")
    if ($decoded -isnot [System.Array]) { throw 'STOP_OUTPUT_MANIFEST_NOT_ARRAY' }
    $out = @($decoded)
    if ($out.Count -eq 1 -and $out[0] -is [System.Array]) { $out = @($out[0]) }
    foreach ($item in $out) {
        if ($null -eq $item -or $item -is [System.Array] -or $item -isnot [pscustomobject]) { throw 'STOP_OUTPUT_MANIFEST_INVALID_ROW' }
        if ($item.path -isnot [string] -or $item.sha256 -isnot [string]) { throw 'STOP_OUTPUT_MANIFEST_INVALID_FIELDS' }
    }
    $hist=@($inp.historical.PSObject.Properties); $snap=@($inp.current_snapshot.PSObject.Properties)
    if ($hist.Count -ne 46 -or $snap.Count -ne 129 -or $out.Count -ne 106) { throw "STOP_MANIFEST_COUNT: HIST=$($hist.Count) SNAP=$($snap.Count) OUT=$($out.Count)" }
    foreach ($entry in ($hist+$snap)) { Verify $entry.Name ([string]$entry.Value) }
    $seen=@{}
    foreach ($entry in $out) {
        $path=[string]$entry.path
        if (!$path.StartsWith($build+'\',[StringComparison]::OrdinalIgnoreCase) -or $seen.ContainsKey($path)) { throw "STOP_OUTPUT_MANIFEST_PATH: $path" }
        Verify $path ([string]$entry.sha256); $seen[$path]=[string]$entry.sha256
    }
    foreach($path in @("$r\candidate_routed.dcp","$r\sweep_routed_pin_timing.tsv","$r\stdout.txt","$r\stderr.txt","$a\stdout.txt","$a\stderr.txt","$a\final_timing_summary.rpt","$a\final_route_status.rpt","$a\final_drc.rpt","$a\final_methodology.rpt","$a\final_cdc.rpt","$a\final_bus_skew.rpt","$a\final_pulse_width.rpt","$a\final_check_timing.rpt","$r\c3_routed_cdc_unwaived.rpt")) {
        if (!$seen.ContainsKey($path)) { throw "STOP_REQUIRED_ARTIFACT_NOT_PINNED: $path" }
    }
    Write-Host "STEP54_MANIFEST_AUDIT_PASS HISTORICAL=$($hist.Count) SNAPSHOT=$($snap.Count) OUTPUTS=$($out.Count)"
}
Write-Host 'STEP54_STANDALONE_ADC_OFFLINE_COMMON_WINDOW_REVIEW'
Write-Host 'NO_HARDWARE_ACCESS_NO_VIVADO_NO_PROGRAM_NO_GITHUB_PUSH'
$artifactDir="$pipe\bit51_fix1_20261212_134532_201"
$bit="$artifactDir\phaseA2_SWEEP_ALTERNATING_PIPE_DIAGNOSTIC.bit"
$ltx="$artifactDir\phaseA2_SWEEP_ALTERNATING_PIPE_DIAGNOSTIC.ltx"
$manifest="$artifactDir\diagnostic_manifest.json"
function AuditBitgen {
    Verify $bit 'EDB8910E3AF2FCB53CC71E528575203143337C6D5D2FD6897EB5C28B5CFDDACB'
    Verify $ltx '5C798D41222CE05B5FF2DA753A78182779B0A1FE90E8841F0544A68B221B78F3'
    Verify $manifest 'E0640AEFAD2151AA8B5C49B1CD3EE61F4551CF65B16620FB2BDCEBA94FFF13E5'
    $m=ConvertFrom-Json -InputObject (ReadText $manifest)
    if ($m.project -ne 'standalone_four_channel_adc' -or $m.purpose -ne 'alternating_pattern_diagnostic_only' -or $m.hardware_authorization -ne $false -or $m.scientific_signoff -ne $false) {throw 'STOP_MANIFEST_SCOPE'}
    $items=@($m.artifacts)
    if ($items.Count -ne 9) {throw 'STOP_ARTIFACT_COUNT'}
    foreach ($entry in $items) {
        if (!$entry.path.StartsWith($artifactDir+'\',[StringComparison]::OrdinalIgnoreCase)) {throw 'STOP_ARTIFACT_PATH'}
        Verify $entry.path $entry.sha256
    }
    $rollback='D:\a1c3_20261209_065018_1414321\sweep01\bit01'
    Verify "$rollback\phaseA2_SWEEP_CHECKERBOARD_DIAGNOSTIC.bit" 'BF5923BE4978DD1A87B6CC064F4D6FB046EABA90A9723721B7B6CD66F6A92886'
    Verify "$rollback\phaseA2_SWEEP_CHECKERBOARD_DIAGNOSTIC.ltx" '5C798D41222CE05B5FF2DA753A78182779B0A1FE90E8841F0544A68B221B78F3'
    Verify "$rollback\diagnostic_manifest.json" 'B20905C92735ED21BAC5522E1130F55614A9B9BA4CC171D310E3EECCE5385060'
    Write-Host 'STEP54_BIT_LTX_MANIFEST_IDENTITY_PASS'
    Write-Host 'STEP54_PREVIOUS_CHECKERBOARD_ARTIFACTS_PRESERVED' 
}

AuditManifests
AuditBitgen
$startup="$pipe\hw53a_fix1_20261212_150941_616"
Verify "$startup\startup.csv" '083D2001AAF2621DFEE0FB03C307FBF11A499087D7416E950F89605AD062DC7F'
foreach ($label in @('BEFORE','AFTER')) { Verify "$startup\vio_${label}.txt" '9D24A0BCF88B8C278CB38D0CB171CE85B31B8FEDCD980B27142DFB08513DF894' }
$alt="$pipe\hw53b_20261212_151432_240"
$checker='D:\a1c3_20261209_065018_1414321\sweep01\bench_checker_20261211_185632'
$inputManifest=ConvertFrom-Json -InputObject (ReadText "$build\input_hashes.json")
$checkerPins=@($inputManifest.current_snapshot.PSObject.Properties | Where-Object {$_.Name.StartsWith($checker+'\',[StringComparison]::OrdinalIgnoreCase)})
$checkerCsv=@($checkerPins | Where-Object {$_.Name.EndsWith('.csv',[StringComparison]::OrdinalIgnoreCase)})
if ($checkerCsv.Count -lt 96) {throw "STOP_CHECKERBOARD_PINNED_CAPTURE_COUNT=$($checkerCsv.Count)"}
foreach ($p in $checkerPins) {Verify $p.Name ([string]$p.Value)}
Write-Host "STEP54_CHECKERBOARD_SNAPSHOT_HASH_PASS CSV=$($checkerCsv.Count) TOTAL=$($checkerPins.Count)"
# Checkerboard aggregate reference transcribed from Dec 11 Step43 successful console.
# This is not a fresh checkerboard raw CSV decoding or lane-specific BER test.
$check=@(foreach ($t in 0..31) {
    $e = switch ($t) {
        24 { @(0,6144,0,0); break }
        25 { @(162,6144,6129,0); break }
        26 { @(6144,12288,6144,6144); break }
        27 { @(6144,12288,6144,12288); break }
        28 { @(10045,12288,12288,12288); break }
        default { if ($t -lt 24) { @(0,0,0,0) } else { @(12288,12288,12288,12288) } }
    }
    [pscustomobject]@{tap=$t;errors=@($e)}
})
$expectedAlt=@(foreach ($t in 0..31) {
    $e = switch ($t) {
        25 { @(0,6144,0,0); break }
        26 { @(5595,12287,6144,6144); break }
        27 { @(6144,12288,6144,12288); break }
        28 { @(6148,12288,12288,12288); break }
        default { if ($t -lt 25) { @(0,0,0,0) } else { @(12288,12288,12288,12288) } }
    }
    [pscustomobject]@{tap=$t;errors=@($e)}
})
Verify "$alt\capture_hashes.json" '343D2E190442AD382BDDB2263767E8D73194795727A96B0498F52801E5393D0C'
$decoded=ConvertFrom-Json -InputObject (ReadText "$alt\capture_hashes.json")
if ($decoded -isnot [System.Array]) {throw 'STOP_CAPTURE_MANIFEST_ARRAY'}
$entries=@($decoded)
if ($entries.Count -eq 1 -and $entries[0] -is [System.Array]) {$entries=@($entries[0])}
if ($entries.Count -ne 102) {throw "STOP_CAPTURE_MANIFEST_COUNT=$($entries.Count)"}
$seen=@{}
foreach ($e in $entries) {
    if ($e.path -isnot [string] -or $e.sha256 -isnot [string] -or !$e.path.StartsWith($alt+'\',[StringComparison]::OrdinalIgnoreCase) -or $seen.ContainsKey($e.path)) {throw 'STOP_CAPTURE_MANIFEST_ENTRY'}
    Verify $e.path $e.sha256
    $seen[$e.path]=$e.sha256
}
foreach ($t in 0..31) {foreach ($rep in 1..3) {
    $p=Join-Path $alt ('tap_{0:D2}_repeat_{1}.csv' -f $t,$rep)
    if (!$seen.ContainsKey($p)) {throw "STOP_UNPINNED_CAPTURE=$p"}
}}
foreach ($n in @('sweep_summary.tsv','live_startup.csv','restored_tap4.csv','sweep.tcl','stdout.txt','stderr.txt')) {if (!$seen.ContainsKey("$alt\$n")) {throw "STOP_MISSING_EVIDENCE=$n"}}
Write-Host 'STEP54_ALTERNATING_102_EVIDENCE_HASHES_PASS'
$log=(ReadText "$alt\stdout.txt")+"`n"+(ReadText "$alt\stderr.txt")
RequireMarker $log 'STEP53B_ALTERNATING_32_TAP_SWEEP_COMPLETE'
RequireMarker $log 'COMPLETED_SWEEP_CAPTURES=96'
if ($log -match '(?im)^\s*(ERROR:|FATAL:)') {throw 'STOP_SWEEP_LOG_ERROR'}
if ($log -notmatch '(?m)^STEP53B_TAP4_RESTORATION_PASS errors \{0 0 0 0\} phases \{[01] [01] [01] [01]\} samples 4096\s*$') {throw 'STOP_RESTORATION_MARKER'}
# Independently decode all 96 alternating captures, using the exact Step53A schema.
$header='Sample in Buffer,Sample in Window,TRIGGER,u_adc_bridge/u_adc_ila/adc_twos_ch0_delayed[13:0],u_adc_bridge/u_adc_ila/adc_twos_ch1_delayed[13:0],u_adc_bridge/u_adc_ila/fifo_dout_1[13:0],u_adc_bridge/u_adc_ila/fifo_dout[27:14],u_adc_bridge/u_adc_ila/counter12[15:0],u_adc_bridge/u_adc_ila/single_ila_status[3:0]'
function Analyze([string]$p) {
    $lines=[IO.File]::ReadAllLines($p)
    if ($lines.Length -ne 4098 -or $lines[0] -cne $header -or $lines[1] -cne 'Radix - UNSIGNED,UNSIGNED,UNSIGNED,HEX,HEX,HEX,HEX,HEX,HEX') {throw "STOP_CSV_SCHEMA=$p"}
    $a0=@(0,0,0,0); $a1=@(0,0,0,0); $prev=-1
    for ($i=0;$i -lt 4096;$i++) {
        $x=$lines[$i+2].Split(',')
        if ($x.Length -ne 9 -or $x[0] -cne [string]$i -or $x[1] -cne [string]$i -or $x[2] -cne [string][int]($i -eq 0)) {throw "STOP_CSV_INDEX=$p ROW=$i"}
        for($k=3;$k -le 8;$k++){if($x[$k] -notmatch '^[0-9A-Fa-f]{1,4}$'){throw "STOP_CSV_HEX=$p ROW=$i"}}
        $counter=[Convert]::ToInt32($x[7],16)
        if ($i -gt 0 -and $counter -ne (($prev+1) -band 65535)) {throw "STOP_COUNTER=$p ROW=$i"}
        $prev=$counter
        if ([Convert]::ToInt32($x[8],16) -ne 7) {throw "STOP_STATUS=$p ROW=$i"}
        $ref=if($i%2 -eq 0){8192}else{8191}
        for($c=0;$c -lt 4;$c++) {
            $value=[Convert]::ToInt32($x[$c+3],16)
            if($value -gt 16383){throw "STOP_SAMPLE_WIDTH=$p ROW=$i"}
            if($value -ne $ref){$a0[$c]++}
            if($value -ne (16383 -bxor $ref)){$a1[$c]++}
        }
    }
    $errs=@(); $phases=@()
    for($c=0;$c -lt 4;$c++){$errs += [Math]::Min($a0[$c],$a1[$c]);$phases += [int]($a0[$c] -gt $a1[$c])}
    [pscustomobject]@{errors=$errs;phases=$phases}
}
$rows=@(Import-Csv -LiteralPath "$alt\sweep_summary.tsv" -Delimiter "`t")
if ($rows.Count -ne 96) {throw 'STOP_SUMMARY_COUNT'}
$summary=@(); $cz=@(); $az=@(); $common=@()
foreach ($t in 0..31) {
    $total=@(0,0,0,0)
    foreach ($rep in 1..3) {
        $p=Join-Path $alt ('tap_{0:D2}_repeat_{1}.csv' -f $t,$rep)
        $res=Analyze $p
        $row=$rows[$t*3+$rep-1]
        if ($row.tap -ne [string]$t -or $row.repeat -ne [string]$rep -or $row.epoch -ne [string]($t+2)) {throw "STOP_SUMMARY_ORDER=$t/$rep"}
        foreach ($c in 0..3) {
            if ($row."ch${c}_errors" -ne [string]$res.errors[$c] -or $row."ch${c}_phase" -ne [string]$res.phases[$c]) {throw "STOP_SUMMARY_DISAGREEMENT=$t/$rep/$c"}
            $total[$c]+=$res.errors[$c]
        }
    }
    if (($total -join ',') -ne ($expectedAlt[$t].errors -join ',')) {throw "STOP_ALTERNATING_CONSOLE_DISAGREEMENT=$t"}
    $cpass=($check[$t].errors -join ',') -eq '0,0,0,0'
    $apass=($total -join ',') -eq '0,0,0,0'
    if ($cpass){$cz+=$t};if($apass){$az+=$t};if($cpass -and $apass){$common+=$t}
    $summary += [pscustomobject]@{tap=$t;checker_ch0=$check[$t].errors[0];checker_ch1=$check[$t].errors[1];checker_ch2=$check[$t].errors[2];checker_ch3=$check[$t].errors[3];alternating_ch0=$total[0];alternating_ch1=$total[1];alternating_ch2=$total[2];alternating_ch3=$total[3];common_pass=($cpass -and $apass)}
    Write-Host "STEP54_TAP=$t CHECKER=$($check[$t].errors -join ',') ALTERNATING=$($total -join ',') COMMON_PASS=$($cpass -and $apass)"
}
foreach($p in @("$startup\startup.csv","$alt\live_startup.csv","$alt\restored_tap4.csv")) {if (((Analyze $p).errors -join ',') -ne '0,0,0,0'){throw "STOP_SMOKE=$p"}}
if (($cz -join ',') -ne ((0..23) -join ',') -or ($az -join ',') -ne ((0..24) -join ',') -or ($common -join ',') -ne ((0..23) -join ',')) {throw 'STOP_WINDOW_DISAGREEMENT'}
foreach($e in $entries){Verify $e.path $e.sha256}
AuditManifests
AuditBitgen
$outDir="$pipe\review54_$(Get-Date -Format 'yyyyMMdd_HHmmss_fff')"
if(Test-Path -LiteralPath $outDir){throw 'STOP_OUTPUT_EXISTS'}
$null=New-Item -ItemType Directory -Path $outDir
$summary | Export-Csv -LiteralPath "$outDir\combined_tap_summary.csv" -NoTypeInformation -Encoding UTF8
$report=[ordered]@{classification='engineering_diagnostic_only';checkerboard_source='Step43 console aggregates; raw capture hashes pinned in Step49 snapshot; no fresh checkerboard CSV decode';alternating_source='independent reanalysis of 96 hash-pinned CSV captures and comparison to Step53B TSV and console';checkerboard_zero_taps=$cz;alternating_zero_taps=$az;common_zero_taps=$common;common_samples_checked=2359296;both_sweeps_channel_sample_checks=3145728;baseline_tap=4;baseline_distance_to_tested_window_edges=@(4,19);midpoint_candidates=@(11,12);recommendation='retain startup tap 4 provisionally; avoid unnecessary retuning; physical lower failure boundary unobserved';limitations=@('separate routed builds and sessions','phase selected independently per capture and channel','not an independent per-bit BER or absolute channel alignment test','no PVT characterization','retained CDC and missing SPI output delays','no scientific or production signoff')}
[IO.File]::WriteAllText("$outDir\review.json",($report|ConvertTo-Json -Depth 6),$utf8)
Write-Host 'STEP54_ALTERNATING_RAW_CSV_REANALYSIS_PASS CAPTURES=96'
Write-Host 'STEP54_COMMON_WINDOW_PASS TAPS=0..23'
Write-Host 'STEP54_PROVISIONAL_TAP4_RETAIN MIDPOINT_CANDIDATES=11,12'
Write-Host "STEP54_REVIEW_DIRECTORY=$outDir"
Write-Host "STEP54_REVIEW_SHA256=$(Hash "$outDir\review.json")"
Write-Host 'STEP54_OFFLINE_REVIEW_COMPLETE_NORMAL_MODE_VALIDATION_PENDING'
Write-Host 'NO_HARDWARE_CHANGE_NO_GITHUB_PUSH_NOT_SCIENTIFIC_SIGNOFF'
