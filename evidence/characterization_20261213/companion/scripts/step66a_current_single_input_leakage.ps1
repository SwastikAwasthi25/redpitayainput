# Windows PowerShell 5.1. Current-session single-input leakage pilot; nominal generator settings only.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidateSet('IN1','IN2','IN3','IN4')][string]$InputConnector,
[switch]$Confirm1007080HzMinus16dBmZeroOffset,[switch]$ConfirmSafeInputRange,[switch]$ConfirmOtherThree50Ohm,[switch]$ConfirmDirectConnectionNoSplitter,
[string]$SetupNote='')
if (!$ConfirmDirectConnectionNoSplitter -or !$Confirm1007080HzMinus16dBmZeroOffset -or !$ConfirmSafeInputRange -or !$ConfirmOtherThree50Ohm -or [string]::IsNullOrWhiteSpace($SetupNote)) {throw 'STOP_CONFIRM_PHYSICAL_SETUP_FIRST'}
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
    Write-Host "STEP66A_MANIFEST_AUDIT_PASS HISTORICAL=$($hist.Count) SNAPSHOT=$($snap.Count) OUTPUTS=$($out.Count)"
}
Write-Host 'STEP66A_CURRENT_SINGLE_INPUT_LEAKAGE_CAPTURE'
Write-Host 'NO_PROGRAM_NO_PS_WRITE_NO_GITHUB_PUSH'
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
    Write-Host 'STEP66A_BIT_LTX_MANIFEST_IDENTITY_PASS'
    Write-Host 'STEP66A_PREVIOUS_CHECKERBOARD_ARTIFACTS_PRESERVED' 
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
Write-Host 'STEP66A_STEP54_AND_SWEEP_EVIDENCE_PASS'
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
    Write-Host 'STEP66A_NORMAL_RELEASE_ORIGINAL_BACKUP_PROVENANCE_PASS'
}

$smoke="$pipe\hw55b_20261212_154002_652"
$log=(ReadText "$smoke\stdout.txt")+"`n"+(ReadText "$smoke\stderr.txt")
if ($log -match '(?im)^\s*(ERROR:|FATAL:)') {throw 'STOP_RESTORE_LOG_ERRORS'}
foreach($marker in @('STEP55B_EXPECTED_JTAG_CHAIN_250KHZ_PASS','STEP55B_PL_PROGRAM_COMMAND_RETURNED','STEP55B_NORMAL_DEBUG_INVENTORY_PASS','STEP55B_TWO_NORMAL_SMOKE_CAPTURES_EXPORTED','STEP55B_RESTORE_AND_CAPTURE_EXECUTION_PASS')) {RequireMarker $log $marker}
$specs=@(
    @{n=1;sha='70ECEC38ABAA4BA89993DD37F4CBD1A4E26EDD53F9C4E2E4D09CE91C7F45E7DB';uuid='988CAB086EA150AEA790D0B6E6393671';pair='12';channels=@(0,1);suffix=@(3,7,2,6)},
    @{n=2;sha='547E0CA3ADA0CA17BE27715F08B1DC74C8B575A12C1B01B9CEEE1E9C78A5D191';uuid='A089B1EF51C85A4EA456C16053509ABB';pair='34';channels=@(2,3);suffix=@(1,5,0,4)}
)
function AuditAll {
    AuditManifests; AuditBitgen; AuditSweepEvidence; AuditNormalRelease
    foreach($spec in $specs){Verify (Join-Path $smoke ('normal_smoke_'+$spec.n+'.csv')) $spec.sha}
}
function ParseHex([string]$v,[int]$max,[string]$where) {
    if ($v -notmatch '^[0-9A-Fa-f]{1,4}$') {throw "STOP_INVALID_HEX: $where $v"}
    $x=[Convert]::ToInt32($v,16)
    if ($x -gt $max) {throw "STOP_WIDTH: $where $v"}
    return $x
}
function ReviewCapture($spec,[string]$p,[int]$record) {
    $lines=[IO.File]::ReadAllLines($p)
    if ($lines.Count -ne 4098) {throw "STOP_LINE_COUNT: $p"}
    $base='u_adc_bridge/u_adc_ila/'
    $ch=$spec.channels; $su=$spec.suffix
    $header=@('Sample in Buffer','Sample in Window','TRIGGER',
        ($base+('adc_raw[{0}]_{1}[13:0]' -f $ch[0],$su[0])),
        ($base+('adc_signed[{0}]_{1}[13:0]' -f $ch[0],$su[1])),
        ($base+('adc_raw[{0}]_{1}[13:0]' -f $ch[1],$su[2])),
        ($base+('adc_signed[{0}]_{1}[13:0]' -f $ch[1],$su[3])),
        ($base+'counter'+$spec.pair+'[15:0]'),($base+'status'+$spec.pair+'_sync[3:0]')) -join ','
    if ($lines[0] -cne $header -or $lines[1] -cne 'Radix - UNSIGNED,UNSIGNED,UNSIGNED,HEX,HEX,HEX,HEX,HEX,HEX') {throw "STOP_CSV_SCHEMA: $p"}
    $cosSum=@(0.0,0.0);$sinSum=@(0.0,0.0)
    $sum=@(0.0,0.0);$sq=@(0.0,0.0);$lo=@(8192,8192);$hi=@(-8193,-8193)
    $mappingErrors=@(0,0);$counterErrors=0;$statusErrors=0;$prev=-1;$first=-1
    for($i=0;$i -lt 4096;$i++) {
        $f=$lines[$i+2].Split(',')
        if ($f.Count -ne 9 -or $f[0] -cne [string]$i -or $f[1] -cne [string]$i -or $f[2] -cne ([string]([int]($i -eq 0)))) {throw "STOP_CSV_INDEX_OR_TRIGGER: $p ROW=$i"}
        $counter=ParseHex $f[7] 65535 "$p counter row $i"
        $status=ParseHex $f[8] 15 "$p status row $i"
        if ($i -eq 0) {$first=$counter} elseif ($counter -ne (($prev+1) -band 65535)) {$counterErrors++}
        $prev=$counter
        if ($status -ne 15) {$statusErrors++}
        $angle=2.0*[Math]::PI*33.0*$i/4096.0
        $co=[Math]::Cos($angle);$si=[Math]::Sin($angle)
        for($j=0;$j -lt 2;$j++) {
            $raw=ParseHex $f[(3+2*$j)] 16383 "$p raw row $i"
            $signed=ParseHex $f[(4+2*$j)] 16383 "$p signed row $i"
            if (($raw -bxor 8191) -ne $signed) {$mappingErrors[$j]++}
            $v=$signed; if ($v -ge 8192) {$v-=16384}
            $sum[$j]+=$v; $sq[$j]+=[double]$v*$v
            $cosSum[$j]+=$v*$co; $sinSum[$j]+=$v*$si
            $lo[$j]=[Math]::Min($lo[$j],$v);$hi[$j]=[Math]::Max($hi[$j],$v)
        }
    }
    if ($counterErrors -ne 0 -or $statusErrors -ne 0 -or ($mappingErrors -join ',') -ne '0,0') {throw "STOP_SMOKE_CONTENT_REVIEW: ILA=$($spec.n)"}
    $metrics=@(for($j=0;$j -lt 2;$j++) {
        $mean=$sum[$j]/4096.0
        $sd=[Math]::Sqrt([Math]::Max(0.0,$sq[$j]/4096.0-$mean*$mean))
        $tone=2.0*[Math]::Sqrt($cosSum[$j]*$cosSum[$j]+$sinSum[$j]*$sinSum[$j])/4096.0
        [pscustomobject]@{channel=$ch[$j];tone_peak_codes=$tone;mean_codes=$mean;population_std_codes=$sd;min=$lo[$j];max=$hi[$j];mapping_errors=$mappingErrors[$j]}
    })
    [pscustomobject]@{ila=$spec.n;uuid=$spec.uuid;record=$record;file=[IO.Path]::GetFileName($p);sha256=(Hash $p);samples=4096;counter_errors=$counterErrors;status_errors=$statusErrors;first_counter=$first;last_counter=$prev;channels=$metrics}
}
$smokeReview="$pipe\review56a_20261212_154722_185\smoke_review.json"
function AuditPrior {
    AuditAll; Verify $smokeReview '7C3947D346BFBB4D61134B79850B47518FE8ADBF31774AB40EF85EB62A0B5E3D'
    Verify "$pipe\hw56b_20261212_155903_845\noise_review.json" '532B205D0DC547E3DCBAF34512997908E7A161B8C3A5F2913AD990A2A0B668A5'
    Verify "$pipe\hw56b_20261212_161136_867\noise_review.json" '651C84FF9055CD0600FA5AC08AFE3B6887503CDEFC741851CE4D336E05AB8585'
    Verify "$pipe\review56c_20261212_103558_046706\spectrum_review.json" '932B5F0774A57CC07B7390F0C5926FD9681C8FD291216594C8A9DFCFBCDCE5E7'
}
$in1dir="$pipe\hw58a_20261212_165613_157"
$in1hash='EC29CFA56776D0D3C77D654F888485F3BCC2FA685B847163D58D140F7CA6E6CB'
function AuditIN1 {
    $p=Join-Path $in1dir 'mapping_review.json'
    Verify $p $in1hash
    $m=ConvertFrom-Json -InputObject (ReadText $p)
    if ($m.setup.physical_input -ne 'IN1' -or $m.candidate_channel -ne 0 -or !$m.candidate_pass -or $m.clipped_channel_records -ne 0 -or @($m.capture_results).Count -ne 6) {throw 'STOP_IN1_PRIOR_SCOPE'}
    foreach($rec in $m.capture_results){if($rec.file -notmatch '^map_ila[12]_0[123]\.csv$'){throw 'STOP_IN1_FILENAME'};Verify (Join-Path $in1dir $rec.file) $rec.sha256}
    Write-Host 'STEP66A_FIX1_IN1_CAPTURE_IDENTITY_PASS'
}
$vivado='D:\2025.2\Vivado\bin\vivado.bat'
if (!(Test-Path -LiteralPath $vivado -PathType Leaf)) {throw 'STOP_VIVADO_NOT_FOUND'}
if (@(Get-Process | Where-Object {$_.ProcessName -match '^(vivado|xsim|xelab|xvlog|hw_server|cs_server|chipscope)$'}).Count -gt 0) {throw 'STOP_CLOSE_EXISTING_VIVADO_HARDWARE_SESSIONS_FIRST'}
function AuditCurrent {
    Verify "$pipe\review63a_fix1_20261213_072214_230506\review.json" '05E41A8149DC24F5F7E4645FCC1CB094177E303FC19ED2BF44F9730B6F36B9FA'
    Verify "$pipe\review64a_20261213_073634_119830\review.json" '2618DAC8362F6ACA702BBA27637A1AA8A8F97E4D49322748AF7E4C74E4ECE777'
    Verify "$pipe\review65a_20261213_073834_631469\review.json" 'DE54B65B8247177C262A92A3D1D9D1238E2B0A7169785E9557DD190F032374D5'
    Write-Host 'STEP66A_CURRENT_REPORT_IDENTITIES_PASS'
}
AuditPrior; AuditIN1; AuditCurrent
$outDir="$pipe\hw66a_$(Get-Date -Format 'yyyyMMdd_HHmmss_fff')"
if (Test-Path -LiteralPath $outDir) {throw 'STOP_OUTPUT_EXISTS'}
$null=New-Item -ItemType Directory -Path $outDir
$setup=[ordered]@{physical_input=$InputConnector;direct_connection_no_splitter_operator_confirmed=$true;other_three_50ohm_operator_confirmed=$true;safe_input_range_operator_confirmed=$true;generator_settings_operator_confirmed=$true;generator_set_dbm=-16;generator_set_offset_v=0;generator_set_frequency_hz=1007080;scope_connected=$false;measured_vpp=$null;measured_offset_v=$null;measured_frequency_hz=$null;nominal_sample_rate_hz=125000000;tone_bin=33;operator_note=$SetupNote;utc=[DateTime]::UtcNow.ToString('o');release='corrected_202';hardware_setup_independently_verified=$false;classification='CURRENT_SINGLE_INPUT_LEAKAGE_PILOT'}
[IO.File]::WriteAllText("$outDir\setup.json",($setup | ConvertTo-Json),$utf8)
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
    puts "STEP66A_DEVICES=$devs"
    if {[llength $devs] != 2 || [llength [get_hw_devices -quiet arm_dap_0]] != 1 || [llength [get_hw_devices -quiet xc7z020_1]] != 1} {error STOP_CHAIN}
    set d [get_hw_devices xc7z020_1]
    current_hw_device $d
    if {[get_property IDCODE_HEX $d] ne "23727093"} {error STOP_IDCODE}
    puts STEP66A_EXPECTED_JTAG_CHAIN_250KHZ_PASS
    set ltx {D:/rp-adc-ila-puzzle-trial/adc_clock_sandbox/adc_validation_trial_202/adc_ddr_corrected_202.ltx}
    set_property PROBES.FILE $ltx $d
    set_property FULL_PROBES.FILE $ltx $d
    refresh_hw_device $d
    set ilas [get_hw_ilas -of_objects $d]
    if {[llength $ilas] != 2 || [llength [get_hw_vios -quiet -of_objects $d]] != 0} {error STOP_NORMAL_DEBUG_INVENTORY}
    array set cores {}
    foreach i $ilas {
        set u [get_property CORE_UUID $i]
        switch -- $u {
            988CAB086EA150AEA790D0B6E6393671 {set n 1; set cell u_adc_bridge/u_adc_ila/u_ila_12}
            A089B1EF51C85A4EA456C16053509ABB {set n 2; set cell u_adc_bridge/u_adc_ila/u_ila_34}
            default {error "STOP_UNEXPECTED_UUID $u"}
        }
        if {[info exists cores($n)] || [get_property CELL_NAME $i] ne $cell} {error STOP_CORE_MAPPING}
        if {[get_property STATIC.MAX_DATA_DEPTH $i] != 4096 || [get_property STATIC.PORTS.COUNT $i] != 6} {error STOP_ILA_CONFIG}
        foreach {port width} {0 14 1 14 2 14 3 14 4 16 5 4} {
            if {[get_property STATIC.PORTS.PORT_${port}.WIDTH $i] != $width} {error STOP_ILA_PORT_WIDTH}
        }
        set cores($n) $i
        set_property CONTROL.DATA_DEPTH 4096 $i
        set_property CONTROL.WINDOW_COUNT 1 $i
        set_property CONTROL.TRIGGER_POSITION 0 $i
    }
    puts STEP66A_NORMAL_DEBUG_IDENTITY_PASS
    for {set k 1} {$k <= 10} {incr k} {
        foreach n {1 2} {
            set i $cores($n)
            run_hw_ila -trigger_now $i
            wait_on_hw_ila -timeout 2 $i
            set data [upload_hw_ila_data $i]
            set dest [format "map_ila%d_%02d.csv" $n $k]
            if {[file exists $dest]} {error STOP_CAPTURE_EXISTS}
            write_hw_ila_data -csv_file $dest $data
            if {![file isfile $dest] || [file size $dest] == 0} {error STOP_CAPTURE_EMPTY}
            puts "STEP66A_CAPTURE_EXPORTED ILA=$n RECORD=$k FILE=$dest"
        }
    }
    close_hw_target
    disconnect_hw_server
    close_hw_manager
}
if {[catch {main} msg opts]} {puts stderr "STOP_STEP66A: $msg"; puts stderr [dict get $opts -errorinfo]; exit 1}
puts STEP66A_20_CAPTURES_EXPORTED
exit 0

'@
[IO.File]::WriteAllText("$outDir\mapping_capture.tcl",$tcl,$utf8)
Write-Host "STEP66A_WORK_DIRECTORY=$outDir"
try {
    $cmd='/d /s /c ""'+$vivado+'" -mode batch -source mapping_capture.tcl -log vivado.log -journal vivado.jou"'
    $proc=Start-Process -FilePath $env:ComSpec -ArgumentList $cmd -WorkingDirectory $outDir -RedirectStandardOutput "$outDir\stdout.txt" -RedirectStandardError "$outDir\stderr.txt" -NoNewWindow -PassThru -Wait
    $newlog=(ReadText "$outDir\stdout.txt")+"`n"+(ReadText "$outDir\stderr.txt")
    Write-Host "STEP66A_NATIVE_EXIT=$($proc.ExitCode)"
    if ($proc.ExitCode -ne 0 -or $newlog -match '(?im)^\s*(ERROR:|FATAL:)') {Write-Host $newlog;throw 'STOP_STEP66A_CAPTURE_EXECUTION'}
    foreach($marker in @('STEP66A_EXPECTED_JTAG_CHAIN_250KHZ_PASS','STEP66A_NORMAL_DEBUG_IDENTITY_PASS','STEP66A_20_CAPTURES_EXPORTED')) {RequireMarker $newlog $marker}
    $files=@(Get-ChildItem -LiteralPath $outDir -Filter 'map_ila*.csv' -File)
    if ($files.Count -ne 20) {throw 'STOP_CAPTURE_COUNT'}
    $results=@(foreach($k in 1..10){foreach($spec in $specs){
        $name='map_ila{0}_{1:D2}.csv' -f $spec.n,$k
        RequireMarker $newlog "STEP66A_CAPTURE_EXPORTED ILA=$($spec.n) RECORD=$k FILE=$name"
        ReviewCapture $spec (Join-Path $outDir $name) $k
    }})
    if ($results.Count -ne 20) {throw 'STOP_REVIEW_COUNT'}
    $summary=@(foreach($ch in 0..3){
        $values=@(foreach($rec in $results){foreach($m in $rec.channels){if($m.channel -eq $ch){$m}}})
        if($values.Count -ne 10){throw 'STOP_CHANNEL_RECORD_COUNT'}
        $stats=$values | Measure-Object -Property tone_peak_codes -Average -Minimum -Maximum
        Write-Host ('STEP66A_INPUT={0} CH={1} TONE_PEAK_CODES_MEAN={2:F4} MIN={3:F4} MAX={4:F4}' -f $InputConnector,$ch,$stats.Average,$stats.Minimum,$stats.Maximum)
        [pscustomobject]@{channel=$ch;records=10;tone_mean=$stats.Average;tone_min=$stats.Minimum;tone_max=$stats.Maximum}
    })
    $ranked=@($summary | Sort-Object -Property tone_mean -Descending)
    $winner=$ranked[0];$otherMax=($ranked[1..3] | Measure-Object -Property tone_max -Maximum).Maximum
    $ratio=$winner.tone_min/[Math]::Max(0.001,$otherMax)
    $expected=[int]($InputConnector.Substring(2))-1
    $candidatePass=($winner.channel -eq $expected -and $winner.tone_min -ge 400 -and $winner.tone_max -le 1100 -and $ratio -ge 5)
    $clipped=@(foreach($rec in $results){foreach($m in $rec.channels){if($m.min -le -8192 -or $m.max -ge 8191){$m}}})
    if($clipped.Count -gt 0){$candidatePass=$false}
    $leakage=@(foreach($v in $summary){
        if($v.channel -ne $winner.channel){
            $meanDb=$null; $maxDb=$null
            if($v.tone_mean -gt 0){$meanDb=20*[Math]::Log10($v.tone_mean/$winner.tone_mean)}
            if($v.tone_max -gt 0){$maxDb=20*[Math]::Log10($v.tone_max/$winner.tone_min)}
            Write-Host ('STEP66A_INPUT={0} VICTIM_CH={1} MEAN_TONE_RATIO_DB={2:F4} MAX_OVER_MIN_DB={3:F4}' -f $InputConnector,$v.channel,$meanDb,$maxDb)
            [pscustomobject]@{victim_channel=$v.channel;observed_mean_tone_ratio_db=$meanDb;observed_max_over_min_ratio_db=$maxDb}
        }
    })
    $report=[ordered]@{classification='CURRENT_SINGLE_INPUT_LEAKAGE_PILOT';leakage=$leakage;limitations=@('Fixed bin 33 projection, nominal sample rate, source and termination uncalibrated.','Observed victim tone includes noise and fixture coupling; not a calibrated ADC-only crosstalk value.','ILA captures sequential, no cross-domain phase alignment.');setup=$setup;capture_results=$results;channel_summary=$summary;candidate_channel=$winner.channel;minimum_dominance_ratio=$ratio;candidate_pass=$candidatePass;clipped_channel_records=$clipped.Count;gate='expected physical mapping, driven peak 400 to 1100 codes, >=5x largest victim peak, no rail hits';scientific_signoff=$false;publication_authorized=$false}
    $reportPath="$outDir\mapping_review.json"
    [IO.File]::WriteAllText($reportPath,($report | ConvertTo-Json -Depth 10),$utf8)
    foreach($rec in $results){Verify (Join-Path $outDir $rec.file) $rec.sha256}
    Write-Host ('STEP66A_CANDIDATE INPUT={0} CH={1} DOMINANCE_RATIO={2:F3} CANDIDATE_PASS={3} CLIPPED_RECORDS={4}' -f $InputConnector,$winner.channel,$ratio,$candidatePass,$clipped.Count)
    Write-Host 'STEP66A_20_CAPTURE_CONTENT_REVIEW_PASS'
    Write-Host "STEP66A_REVIEW_SHA256=$(Hash $reportPath)"
    if(!$candidatePass){throw 'STOP_DRIVEN_INPUT_OR_AMPLITUDE_OR_CLIPPING_CHECK'}
} finally {AuditPrior; AuditIN1; AuditCurrent}
Write-Host 'STEP66A_SINGLE_INPUT_LEAKAGE_PILOT_READY'
Write-Host 'GENERATOR_OFF_NOW_NO_PROGRAM_NO_PS_WRITE_NO_GITHUB_PUSH_NOT_SCIENTIFIC_SIGNOFF'
