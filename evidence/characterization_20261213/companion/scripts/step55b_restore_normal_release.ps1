# Windows PowerShell 5.1. Restore only the pinned November corrected_202 release.
[CmdletBinding()]
param([switch]$AuthorizeNormalRestore)
if (!$AuthorizeNormalRestore) {throw 'STOP_EXPLICIT_NORMAL_RESTORE_AUTHORIZATION_REQUIRED'}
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
    Write-Host "STEP55B_MANIFEST_AUDIT_PASS HISTORICAL=$($hist.Count) SNAPSHOT=$($snap.Count) OUTPUTS=$($out.Count)"
}
Write-Host 'STEP55B_NORMAL_RELEASE_VOLATILE_PL_RESTORE'
Write-Host 'BOARD_ON_GENERATOR_OFF_NO_FLASH_NO_PS_WRITE'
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
    Write-Host 'STEP55B_BIT_LTX_MANIFEST_IDENTITY_PASS'
    Write-Host 'STEP55B_PREVIOUS_CHECKERBOARD_ARTIFACTS_PRESERVED' 
}

function AuditSweepEvidence {
$review="$pipe\review54_20261212_152550_639\review.json"
Verify $review 'C424A3245209AEF41CA05A19D035FD6293FE3CC1A68711AA9EF9CAF4A76A2E70'
$m=ConvertFrom-Json -InputObject (ReadText $review)
if (($m.common_zero_taps -join ',') -ne ((0..23) -join ',') -or $m.baseline_tap -ne 4) {throw 'STOP_STEP54_REVIEW_SCOPE'}
$alt="$pipe\hw53b_20261212_151432_240"
Verify "$alt\capture_hashes.json" '343D2E190442AD382BDDB2263767E8D73194795727A96B0498F52801E5393D0C'
$rows=ConvertFrom-Json -InputObject (ReadText "$alt\capture_hashes.json")
if ($rows -isnot [array] -or $rows.Count -ne 102) {throw 'STOP_CAPTURE_MANIFEST_COUNT'}
foreach($entry in $rows){if (!$entry.path.StartsWith($alt+'\',[StringComparison]::OrdinalIgnoreCase)){throw 'STOP_CAPTURE_PATH'};Verify $entry.path $entry.sha256}
Write-Host 'STEP55B_STEP54_AND_SWEEP_EVIDENCE_PASS'
}

$original='D:\rp-adc-ila-puzzle-trial\adc_clock_sandbox\adc_validation_trial_202'
$repo="$HOME\Downloads\ADC-GitHub-Repository\redpitaya-4ch-adc-validation"
$release="$repo\fpga\releases\corrected_202"
$normalBit="$original\adc_ddr_corrected_202.bit"
$normalLtx="$original\adc_ddr_corrected_202.ltx"
function AuditNormalRelease {
    $prov=@(Import-Csv -LiteralPath "$repo\fpga\provenance_manifest.csv")
    foreach($item in @(
        @{name='adc_ddr_corrected_202.bit';sha='60729C27EA92562049FBADF4B12A7C9BFAB2630B3DA15F16AFBE4B545C733642';bytes=4045690},
        @{name='adc_ddr_corrected_202.ltx';sha='8A3EE7A2D9F5BA9F84D919F35DCB38F6F530B337DFC0EF2F6D0D60FE568F78AD';bytes=41511}
    )) {
        foreach($dir in @($original,$release)) {
            $path=Join-Path $dir $item.name
            Verify $path $item.sha
            if ((Get-Item -LiteralPath $path).Length -ne $item.bytes) {throw "STOP_NORMAL_SIZE: $path"}
        }
        $rows=@($prov | Where-Object {$_.repo_relative_path -eq ('fpga/releases/corrected_202/'+$item.name)})
        if ($rows.Count -ne 1 -or $rows[0].sha256 -ne $item.sha -or [long]$rows[0].size_bytes -ne $item.bytes) {throw "STOP_HISTORICAL_PROVENANCE: $($item.name)"}
    }
    Write-Host 'STEP55B_NORMAL_RELEASE_ORIGINAL_BACKUP_PROVENANCE_PASS'
}
$vivado='D:\2025.2\Vivado\bin\vivado.bat'
if (!(Test-Path -LiteralPath $vivado -PathType Leaf)) {throw 'STOP_VIVADO_NOT_FOUND'}
if (@(Get-Process | Where-Object {$_.ProcessName -match '^(vivado|xsim|xelab|xvlog|hw_server|cs_server|chipscope)$'}).Count -gt 0) {throw 'STOP_CLOSE_EXISTING_VIVADO_HARDWARE_SESSIONS_FIRST'}
AuditManifests
AuditBitgen
AuditSweepEvidence
AuditNormalRelease
$outDir="$pipe\hw55b_$(Get-Date -Format 'yyyyMMdd_HHmmss_fff')"
if (Test-Path -LiteralPath $outDir) {throw 'STOP_OUTPUT_EXISTS'}
$null=New-Item -ItemType Directory -Path $outDir
$tcl=@'
proc main {} {
    open_hw_manager
    connect_hw_server -allow_non_jtag
    set targets [get_hw_targets]
    if {[llength $targets] != 1} {error STOP_EXPECTED_ONE_HW_TARGET}
    set t [lindex $targets 0]
    if {![string match */Digilent/210299BC6FBB $t]} {error STOP_TARGET_IDENTITY}
    current_hw_target $t
    set_property PARAM.FREQUENCY 250000 $t
    if {[get_property PARAM.FREQUENCY $t] != 250000} {error STOP_JTAG_FREQUENCY}
    open_hw_target
    set devs [get_hw_devices]
    puts "STEP55B_DEVICES=$devs"
    if {[llength $devs] != 2 || [llength [get_hw_devices -quiet arm_dap_0]] != 1 || [llength [get_hw_devices -quiet xc7z020_1]] != 1} {error STOP_CHAIN}
    set d [get_hw_devices xc7z020_1]
    current_hw_device $d
    if {[get_property IDCODE_HEX $d] ne "23727093"} {error STOP_IDCODE}
    puts STEP55B_EXPECTED_JTAG_CHAIN_250KHZ_PASS
    set bit {D:/rp-adc-ila-puzzle-trial/adc_clock_sandbox/adc_validation_trial_202/adc_ddr_corrected_202.bit}
    set ltx {D:/rp-adc-ila-puzzle-trial/adc_clock_sandbox/adc_validation_trial_202/adc_ddr_corrected_202.ltx}
    set_property PROGRAM.FILE $bit $d
    set_property PROBES.FILE $ltx $d
    set_property FULL_PROBES.FILE $ltx $d
    puts STEP55B_PL_PROGRAM_START
    program_hw_devices $d
    puts STEP55B_PL_PROGRAM_COMMAND_RETURNED
    after 2000
    refresh_hw_device $d
    set ilas [get_hw_ilas -of_objects $d]
    set vios [get_hw_vios -quiet -of_objects $d]
    puts "STEP55B_LIVE_ILAS=$ilas"
    puts "STEP55B_LIVE_VIOS=$vios"
    foreach i $ilas {
        report_property $i
        puts "STEP55B_ILA_PROBES $i [get_hw_probes -of_objects $i]"
    }
    if {[llength $ilas] != 2 || [llength $vios] != 0} {error STOP_NORMAL_DEBUG_INVENTORY}
    puts STEP55B_NORMAL_DEBUG_INVENTORY_PASS
    # Two independent captures, only smoke evidence; not simultaneous or calibrated noise data.
    set n 0
    foreach i $ilas {
        incr n
        if {[get_property STATIC.MAX_DATA_DEPTH $i] < 4096} {error STOP_NORMAL_CAPTURE_DEPTH}
        set_property CONTROL.DATA_DEPTH 4096 $i
        set_property CONTROL.WINDOW_COUNT 1 $i
        set_property CONTROL.TRIGGER_POSITION 0 $i
        run_hw_ila -trigger_now $i
        wait_on_hw_ila -timeout 2 $i
        set data [upload_hw_ila_data $i]
        set dest [format "normal_smoke_%d.csv" $n]
        write_hw_ila_data -csv_file $dest $data
        if {![file isfile $dest] || [file size $dest] == 0} {error STOP_EMPTY_CAPTURE}
        puts "STEP55B_CAPTURE_EXPORTED $i $dest"
    }
    puts STEP55B_TWO_NORMAL_SMOKE_CAPTURES_EXPORTED
    close_hw_target
    disconnect_hw_server
    close_hw_manager
}
if {[catch {main} msg opts]} {puts stderr "STOP_STEP55B: $msg"; puts stderr [dict get $opts -errorinfo]; exit 1}
puts STEP55B_RESTORE_AND_CAPTURE_EXECUTION_PASS
exit 0
'@
[IO.File]::WriteAllText("$outDir\restore_normal.tcl",$tcl,$utf8)
Write-Host "STEP55B_WORK_DIRECTORY=$outDir"
try {
    $cmd='/d /s /c ""'+$vivado+'" -mode batch -source restore_normal.tcl -log vivado.log -journal vivado.jou"'
    $proc=Start-Process -FilePath $env:ComSpec -ArgumentList $cmd -WorkingDirectory $outDir -RedirectStandardOutput "$outDir\stdout.txt" -RedirectStandardError "$outDir\stderr.txt" -NoNewWindow -PassThru -Wait
    $log=(ReadText "$outDir\stdout.txt")+"`n"+(ReadText "$outDir\stderr.txt")
    Write-Host "STEP55B_NATIVE_EXIT=$($proc.ExitCode)"
    Write-Host $log
    if ($proc.ExitCode -ne 0 -or $log -match '(?im)^\s*(ERROR:|FATAL:)') {throw 'STOP_STEP55B_CHECK_PROGRAM_MARKER_BEFORE_RETRY'}
    foreach($marker in @('STEP55B_EXPECTED_JTAG_CHAIN_250KHZ_PASS','STEP55B_PL_PROGRAM_COMMAND_RETURNED','STEP55B_NORMAL_DEBUG_INVENTORY_PASS','STEP55B_TWO_NORMAL_SMOKE_CAPTURES_EXPORTED','STEP55B_RESTORE_AND_CAPTURE_EXECUTION_PASS')) {RequireMarker $log $marker}
    foreach($n in 1,2){
        $csv="$outDir\normal_smoke_$n.csv"
        $lines=[IO.File]::ReadAllLines($csv)
        if ($lines.Count -ne 4098) {throw "STOP_NORMAL_CAPTURE_LINE_COUNT: $csv COUNT=$($lines.Count)"}
        Write-Host "STEP55B_CAPTURE_FILE=$csv SHA256=$(Hash $csv) LINES=$($lines.Count)"
        $lines[0..5] | Write-Host
        $lines[4095..4097] | Write-Host
    }
} finally {AuditManifests; AuditBitgen; AuditSweepEvidence; AuditNormalRelease}
Write-Host 'STEP55B_NORMAL_RESTORE_SMOKE_EVIDENCE_READY_REVIEW_PENDING'
Write-Host 'NO_FLASH_NO_PS_WRITE_NO_GITHUB_PUSH_NOT_SCIENTIFIC_SIGNOFF'
