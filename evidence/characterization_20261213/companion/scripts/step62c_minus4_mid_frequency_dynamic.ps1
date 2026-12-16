# Windows PowerShell 5.1; four-driven-channel uncalibrated system pilot only.
[CmdletBinding()]
param([Parameter(Mandatory=$true)][ValidateSet('QualifiedFourWaySplitter')][string]$Topology,
[Parameter(Mandatory=$true)][ValidateSet(5000000,10000000)][int]$FrequencyHz,
[switch]$ConfirmDisplayedFrequency,
[switch]$ConfirmMinus4dBmZeroOffset,[switch]$ConfirmAllFourDriven,[switch]$ConfirmSafeInputAndTermination,[string]$SetupNote='')
if (!$ConfirmDisplayedFrequency -or !$ConfirmMinus4dBmZeroOffset -or !$ConfirmAllFourDriven -or !$ConfirmSafeInputAndTermination -or [string]::IsNullOrWhiteSpace($SetupNote)) {throw 'STOP_CONFIRM_PHYSICAL_SETUP_FIRST'}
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
    Write-Host "STEP62C_MANIFEST_AUDIT_PASS HISTORICAL=$($hist.Count) SNAPSHOT=$($snap.Count) OUTPUTS=$($out.Count)"
}
Write-Host 'STEP62C_FOUR_CHANNEL_DYNAMIC_CAPTURE'
Write-Host "STEP62C_CONFIRMED_GENERATOR_FREQUENCY_HZ=$FrequencyHz"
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
    Write-Host 'STEP62C_BIT_LTX_MANIFEST_IDENTITY_PASS'
    Write-Host 'STEP62C_PREVIOUS_CHECKERBOARD_ARTIFACTS_PRESERVED' 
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
Write-Host 'STEP62C_STEP54_AND_SWEEP_EVIDENCE_PASS'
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
    Write-Host 'STEP62C_NORMAL_RELEASE_ORIGINAL_BACKUP_PROVENANCE_PASS'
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
    Write-Host 'STEP62C_FIX1_IN1_CAPTURE_IDENTITY_PASS'
}
$vivado='D:\2025.2\Vivado\bin\vivado.bat'
if (!(Test-Path -LiteralPath $vivado -PathType Leaf)) {throw 'STOP_VIVADO_NOT_FOUND'}
$python=(Get-Command python -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
if (@(Get-Process | Where-Object {$_.ProcessName -match '^(vivado|xsim|xelab|xvlog|hw_server|cs_server|chipscope)$'}).Count -gt 0) {throw 'STOP_CLOSE_EXISTING_VIVADO_HARDWARE_SESSIONS_FIRST'}
function AuditMappingPilot {
    AuditPrior; AuditIN1
    Verify "$pipe\review58b_20261212_171437_509\mapping_review.json" '6F554B41A9587D3540280444B62F7D34F56320174657203A89E7AF5C04F9916E'
    Verify "$pipe\review59a_20261212_114855_165612\dynamic_pilot.json" '72BE834C2990ED1FA5BC8ED9817B2552887B070A1EB04AA218602303250926C9'
    Write-Host 'STEP62C_MAPPING_AND_LOW_LEVEL_PILOT_IDENTITY_PASS'
}
$priorRuns=@(
    @{dir='hw59b_20261212_173340_225';hash='C5C7EEC05ECCB8966FA410A83B84540F1E66D8B1D30BACABBA3B9409FB0A2AF3';actual=-16;peak=715.3133},
    @{dir='hw59b_20261212_173756_931';hash='46A830562DD9E2E9262F658D625D8F15DBE511AB5D4B2EA131C913F5729D14E6';actual=-10;peak=1449.6517}
)
function AuditModerateRuns {
    foreach($prior in $priorRuns) {
        $dir=Join-Path $pipe $prior.dir
        $report=Join-Path $dir 'dynamic_review.json'
        Verify $report $prior.hash
        $m=ConvertFrom-Json -InputObject (ReadText $report)
        if ($m.setup.physical_input -ne 'IN4' -or $m.setup.generator_set_dbm -ne -10 -or @($m.records).Count -ne 10 -or [Math]::Abs($m.summary.peak_codes.mean-$prior.peak) -gt 0.001) {throw 'STOP_PRIOR_RUN_SCOPE'}
        $seen=@{}
        foreach($record in $m.records) {
            if ($record.file -notmatch '^dynamic_ila2_(0[1-9]|10)\.csv$' -or $seen.ContainsKey($record.file)) {throw 'STOP_PRIOR_RUN_FILE'}
            $seen[$record.file]=$true
            Verify (Join-Path $dir $record.file) $record.sha256
        }
    }
    Write-Host 'STEP62C_PRIOR_20_CAPTURE_IDENTITIES_PASS'
}
$highRuns=@(
    @{dir='hw59c_20261212_174440_557';hash='A629C511856517E1A6A20E8715401C3AE9F91E3B06FCC11159183A35F24AFB96';correction='E3A05DDC1F4B6FBF10C460D20DA9DB9367959EAF08431E6A7F1178C9BD8AA079';peak=2930.3016},
    @{dir='hw59c_20261212_174612_191';hash='A87F78DE04AA2C98F374E92E62AA801E5DC50C86193B3F02D08A078306F8DB41';correction='8422282F3A4DC1C8C98AFEA2F2CF99E34F3056D997AE06ACFDF9F6AFC6F5F6EF';peak=2930.3566}
)
function AuditHighRuns {
    foreach($prior in $highRuns) {
        $dir=Join-Path $pipe $prior.dir
        $report=Join-Path $dir 'dynamic_review.json'
        Verify $report $prior.hash
        Verify (Join-Path $dir 'prior_level_metadata_correction.json') $prior.correction
        $m=ConvertFrom-Json -InputObject (ReadText $report)
        if ($m.setup.physical_input -ne 'IN4' -or $m.setup.generator_set_dbm -ne -4 -or @($m.records).Count -ne 10 -or [Math]::Abs($m.summary.peak_codes.mean-$prior.peak) -gt 0.001 -or $m.prior_metadata_correction_sha256 -ne $prior.correction) {throw 'STOP_PRIOR_HIGH_RUN_SCOPE'}
        $seen=@{}
        foreach($record in $m.records) {
            if ($record.file -notmatch '^dynamic_ila2_(0[1-9]|10)\.csv$' -or $seen.ContainsKey($record.file)) {throw 'STOP_PRIOR_HIGH_RUN_FILE'}
            $seen[$record.file]=$true
            Verify (Join-Path $dir $record.file) $record.sha256
        }
    }
    Write-Host 'STEP62C_CH3_20_HIGH_LEVEL_CAPTURE_IDENTITIES_PASS'
}
function AuditOneMHz {
    $path="$pipe\review59e_20261212_125613_365191\spectral_review.json"
    Verify $path '2CE90511D44B261F07881ADD4DE1C9F8DF2E1A6EC35BC092ACE6A2911E9E7AD1'
    $m=ConvertFrom-Json -InputObject (ReadText $path)
    if ($m.classification -ne 'PRELIMINARY_UNCALIBRATED_SYSTEM_SPECTRAL_PILOT' -or @($m.records).Count -ne 50 -or @($m.sources).Count -ne 55) {throw 'STOP_1MHZ_REVIEW_SCOPE'}
    foreach($entry in $m.sources) {if (!$entry.path.StartsWith($pipe+'\',[StringComparison]::OrdinalIgnoreCase)) {throw 'STOP_1MHZ_SOURCE_PATH'}; Verify $entry.path $entry.sha256}
    Write-Host 'STEP62C_1MHZ_50_CAPTURE_IDENTITIES_PASS'
}
AuditMappingPilot
AuditModerateRuns
AuditHighRuns
AuditOneMHz
$priorDiag="$pipe\review60a_fix1_20261212_130515_523228\diagnostic_review.json"
function AuditPriorDiagnostic {
    Verify $priorDiag '49DA273F8B1B5505792916741DF55A91BC911835CC43339352AA04C39CFADC16'
    $m=ConvertFrom-Json -InputObject (ReadText $priorDiag)
    if (@($m.records).Count -ne 10 -or $m.classification -ne 'DIAGNOSTIC_ONLY_PHYSICAL_SETUP_CONFIRMATION_REQUIRED') {throw 'STOP_PRIOR_DIAGNOSTIC_SCOPE'}
    $d="$pipe\hw60a_20261212_183112_590"
    foreach($rec in $m.records){if($rec.file -notmatch '^dynamic_ila1_(0[1-9]|10)\.csv$'){throw 'STOP_PRIOR_DIAGNOSTIC_FILE'};Verify (Join-Path $d $rec.file) $rec.sha256}
    Write-Host 'STEP62C_PRIOR_5MHZ_DIAGNOSTIC_PRESERVED'
}
AuditPriorDiagnostic

function AuditSplitterBaseline {
    $runs=@(
        @{dir='hw60b_20261212_185625_999';sha='E016282F7203724AD38C8E920E611D80EA03117A009B7E7E601A572484315C5B';freq=1000000},
        @{dir='hw60b_20261212_184120_251';sha='E1BB20EEE4642B4E658E49B98E82C560E7BC47EDF26961C5512994F3DA428B08';freq=5000000},
        @{dir='hw60b_20261212_184451_563';sha='A963DCEB68761E6BF974229434360E306047F7D55971A908757DF60595C3BE06';freq=1000000},
        @{dir='hw60b_20261212_184821_515';sha='40F10CAB15A0668D34E619132EB99DE05A7BD10EDDDBBDFB190A2D528DF9D21A';freq=1000000}
    )
    foreach($run in $runs){
        $d=Join-Path $pipe $run.dir; $p=Join-Path $d 'dynamic_review.json'
        Verify $p $run.sha
        $m=ConvertFrom-Json -InputObject (ReadText $p)
        if(@($m.captures).Count -ne 20 -or $m.setup.generator_set_frequency_hz -ne $run.freq){throw 'STOP_SPLITTER_BASELINE_SCOPE'}
        $seen=@{}
        foreach($c in $m.captures){
            if($c.file -notmatch '^dynamic_ila[12]_(0[1-9]|10)\.csv$' -or $seen.ContainsKey($c.file)){throw 'STOP_SPLITTER_BASELINE_NAME'}
            $seen[$c.file]=$true; Verify (Join-Path $d $c.file) $c.sha256
        }
    }
    $p="$pipe\review60c_20261212_132237_333285\review.json"
    Verify $p 'B91679692C41ECB656E97193B0F139EDE8AD5868F8B898D79C09A60403B7EC91'
    $m=ConvertFrom-Json -InputObject (ReadText $p)
    $good=@($m.results | Where-Object {$_.target_frequency_hz -eq 10000000 -and $_.complete -eq $true})
    if($good.Count -ne 1 -or @($good[0].records).Count -ne 40){throw 'STOP_10MHZ_RECOVERY_SCOPE'}
    Write-Host 'STEP62C_SPLITTER_BASELINE_80_CSV_IDENTITIES_AND_10MHZ_RECOVERY_PASS'
}
AuditSplitterBaseline
function AuditCombinedSweep {
    $review="$pipe\review61a_20261212_134232_365683\review.json"
    Verify $review '7594258CACCD531765ACBABC919A1B5362B5580BCB5A3F2B4E7DA636D93B9702'
    $m=ConvertFrom-Json -InputObject (ReadText $review)
    if($m.classification -ne 'PRELIMINARY_UNCALIBRATED_SYSTEM_FREQUENCY_SWEEP' -or @($m.sources).Count -ne 6 -or @($m.records).Count -ne 240 -or $m.scientific_signoff -ne $false){throw 'STOP_COMBINED_SWEEP_SCOPE'}
    $expected=@('hw60b_20261212_185625_999','hw60b_20261212_184120_251','hw60b_20261212_184451_563','hw60d_20261212_190101_516','hw60d_20261212_190335_907','hw60d_20261212_190613_747')
    $seenRuns=@{}
    foreach($src in $m.sources){
        if($src.folder -notin $expected -or $seenRuns.ContainsKey($src.folder) -or @($src.captures).Count -ne 20){throw 'STOP_COMBINED_SOURCE_SCOPE'}
        $seenRuns[$src.folder]=$true
        $d=Join-Path $pipe $src.folder
        Verify (Join-Path $d 'dynamic_review.json') $src.review_sha256
        $seen=@{}
        foreach($c in $src.captures){
            if($c.file -notmatch '^dynamic_ila[12]_(0[1-9]|10)\.csv$' -or $seen.ContainsKey($c.file)){throw 'STOP_COMBINED_CAPTURE_NAME'}
            $seen[$c.file]=$true; Verify (Join-Path $d $c.file) $c.sha256
        }
    }
    Write-Host 'STEP62C_PRIOR_120_CSV_240_RECORD_SWEEP_IDENTITIES_PASS'
}
AuditCombinedSweep

$outDir="$pipe\hw62c_$(Get-Date -Format 'yyyyMMdd_HHmmss_fff')"
if(Test-Path -LiteralPath $outDir){throw 'STOP_OUTPUT_EXISTS'}
$null=New-Item -ItemType Directory -Path $outDir
$setup=[ordered]@{physical_inputs=@('IN1','IN2','IN3','IN4');topology=$Topology;generator_set_dbm=-4;generator_set_offset_v=0;generator_set_frequency_hz=$FrequencyHz;scope_connected=$false;measured_vpp=$null;measured_offset_v=$null;measured_frequency_hz=$null;safe_input_and_termination_operator_confirmed=$true;operator_note=$SetupNote;utc=[DateTime]::UtcNow.ToString('o');release='corrected_202';classification='UNCALIBRATED_FOUR_CHANNEL_SYSTEM_POST_RESTORE_MINUS4_PILOT'}
[IO.File]::WriteAllText("$outDir\setup.json",($setup | ConvertTo-Json),$utf8)
# Preserve the previously recorded correction byte-for-byte, not a new claim.
$correctionSource=Join-Path (Join-Path $pipe $highRuns[0].dir) 'prior_level_metadata_correction.json'
Copy-Item -LiteralPath $correctionSource -Destination "$outDir\prior_level_metadata_correction.json"
$correctionHash=$highRuns[0].correction
Verify "$outDir\prior_level_metadata_correction.json" $correctionHash
Write-Host "STEP62C_PRIOR_LEVEL_CORRECTION_PRESERVED SHA256=$correctionHash"
$frequencyCorrection=[ordered]@{source='hw60b_20261212_184821_515';original_recorded_hz=1000000;operator_reported_actual_hz=1000000000;classification='OUT_OF_PLAN_DIAGNOSTIC_ONLY';note='Operator subsequently clarified generator was set to 1000 MHz; no calibrated RF measurement or alias inference. Original data and review retained.'}
[IO.File]::WriteAllText("$outDir\prior_frequency_metadata_correction.json",($frequencyCorrection | ConvertTo-Json),$utf8)
$frequencyCorrectionHash=Hash "$outDir\prior_frequency_metadata_correction.json"
Write-Host "STEP62C_PRIOR_1GHZ_METADATA_CORRECTION_SHA256=$frequencyCorrectionHash"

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
    puts "STEP62C_DEVICES=$devs"
    if {[llength $devs] != 2 || [llength [get_hw_devices -quiet arm_dap_0]] != 1 || [llength [get_hw_devices -quiet xc7z020_1]] != 1} {error STOP_CHAIN}
    set d [get_hw_devices xc7z020_1]
    current_hw_device $d
    if {[get_property IDCODE_HEX $d] ne "23727093"} {error STOP_IDCODE}
    puts STEP62C_EXPECTED_JTAG_CHAIN_250KHZ_PASS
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
    puts STEP62C_NORMAL_DEBUG_IDENTITY_PASS
    for {set k 1} {$k <= 10} {incr k} {
        foreach n {1 2} {
            set i $cores($n)
            run_hw_ila -trigger_now $i
            wait_on_hw_ila -timeout 2 $i
            set data [upload_hw_ila_data $i]
            set dest [format "dynamic_ila%d_%02d.csv" $n $k]
            if {[file exists $dest]} {error STOP_CAPTURE_EXISTS}
            write_hw_ila_data -csv_file $dest $data
            if {![file isfile $dest] || [file size $dest] == 0} {error STOP_CAPTURE_EMPTY}
            puts "STEP62C_CAPTURE_EXPORTED ILA=$n RECORD=$k FILE=$dest"
        }
    }
    close_hw_target
    disconnect_hw_server
    close_hw_manager
}
if {[catch {main} msg opts]} {puts stderr "STOP_STEP62C: $msg"; puts stderr [dict get $opts -errorinfo]; exit 1}
puts STEP62C_20_CAPTURES_EXPORTED
exit 0

'@
$analysis=@'
"""Step62A: high-frequency system pilot, with explicit sampled harmonic aliases."""
import cmath, csv, hashlib, json, math, statistics, sys
from pathlib import Path
from datetime import datetime, timezone
N=4096
FS=125_000_000.0
BASE='u_adc_bridge/u_adc_ila/'
SPECS={1:((0,1),(3,7,2,6),'12','988CAB086EA150AEA790D0B6E6393671'),2:((2,3),(1,5,0,4),'34','A089B1EF51C85A4EA456C16053509ABB')}
def require(ok, message):
    if not ok:
        raise ValueError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest().upper()

def fft_real(x):
    n = len(x)
    require(n > 0 and n & (n-1) == 0, 'STOP_FFT_LENGTH')
    a = list(map(complex,x))
    j = 0
    for i in range(1,n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i],a[j] = a[j],a[i]
    m = 2
    while m <= n:
        tw = [cmath.exp(-2j*math.pi*k/m) for k in range(m//2)]
        for start in range(0,n,m):
            for k,w in enumerate(tw):
                p = start+k
                q = p+m//2
                u,v = a[p],a[q]*w
                a[p],a[q] = u+v,u-v
        m *= 2
    return a[:n//2+1]

def read_capture(data, ila):
    channels,suffix,pair,_ = SPECS[ila]
    expected = ['Sample in Buffer','Sample in Window','TRIGGER']
    for j,ch in enumerate(channels):
        expected.extend([BASE+f'adc_raw[{ch}]_{suffix[2*j]}[13:0]', BASE+f'adc_signed[{ch}]_{suffix[2*j+1]}[13:0]'])
    expected.extend([BASE+f'counter{pair}[15:0]',BASE+f'status{pair}_sync[3:0]'])
    rows = list(csv.reader(data.decode('utf-8-sig').splitlines()))
    require(len(rows)==N+2 and rows[0]==expected and rows[1]==['Radix - UNSIGNED','UNSIGNED','UNSIGNED']+['HEX']*6,'STOP_CSV_SCHEMA')
    x = [[],[]]
    prev = None
    for k,row in enumerate(rows[2:]):
        require(len(row)==9 and row[:3]==[str(k),str(k),str(int(k==0))],f'STOP_INDEX {k}')
        require(all(1<=len(v)<=4 and all(c in '0123456789abcdefABCDEF' for c in v) for v in row[3:]),f'STOP_HEX {k}')
        raw0,s0,raw1,s1,cnt,status = (int(v,16) for v in row[3:])
        require(max(raw0,s0,raw1,s1)<16384 and status==15 and (prev is None or cnt==(prev+1)%65536),f'STOP_STATUS_COUNTER_WIDTH {k}')
        prev = cnt
        for j,(r,s) in enumerate(((raw0,s0),(raw1,s1))):
            require((r^0x1fff)==s,f'STOP_MAPPING {k}')
            x[j].append(s if s<8192 else s-16384)
    return x


def fit_at(x, b):
    # DC + sine + cosine least squares; b is cycles per record.
    c=[math.cos(2*math.pi*b*i/N) for i in range(N)]
    s=[math.sin(2*math.pi*b*i/N) for i in range(N)]
    mx=sum(x)/N; mc=sum(c)/N; ms=sum(s)/N
    cc=sum((v-mc)**2 for v in c); ss=sum((v-ms)**2 for v in s)
    cs=sum((u-mc)*(v-ms) for u,v in zip(c,s))
    xc=sum((u-mx)*(v-mc) for u,v in zip(x,c)); xs=sum((u-mx)*(v-ms) for u,v in zip(x,s))
    det=cc*ss-cs*cs
    require(det>0,'STOP_FIT_SINGULAR')
    a=(xc*ss-xs*cs)/det; d=(xs*cc-xc*cs)/det
    dc=mx-a*mc-d*ms
    residual=[v-dc-a*u-d*w for v,u,w in zip(x,c,s)]
    return sum(v*v for v in residual)/N, math.hypot(a,d), dc, residual

def pilot(x, target_hz=163*FS/N):
    # Frequency search around the confirmed nominal stimulus.
    # Grid first, then bounded golden-section refinement.
    center=target_hz*N/FS
    grid=[center-.5+i/20 for i in range(21)]
    costs=[fit_at(x,b)[0] for b in grid]; j=min(range(len(grid)),key=costs.__getitem__)
    require(0<j<len(grid)-1,'STOP_FIT_OUTSIDE_SEARCH')
    lo,hi=grid[j-1],grid[j+1]; g=(math.sqrt(5)-1)/2
    l=hi-g*(hi-lo); r=lo+g*(hi-lo)
    fl=fit_at(x,l)[0]; fr=fit_at(x,r)[0]
    for _ in range(27):
        if fl<fr:
            hi,r,fr=r,l,fl; l=hi-g*(hi-lo); fl=fit_at(x,l)[0]
        else:
            lo,l,fl=l,r,fr; r=lo+g*(hi-lo); fr=fit_at(x,r)[0]
    b=(lo+hi)/2; mse,amp,dc,res=fit_at(x,b)
    require(mse>0 and amp>100,'STOP_PILOT_SIGNAL')
    sinad=10*math.log10(amp*amp/(2*mse))
    w=[0.5-0.5*math.cos(2*math.pi*i/N) for i in range(N)]
    spectrum=fft_real([v*z for v,z in zip(res,w)])
    k=max(range(1,len(spectrum)),key=lambda k:abs(spectrum[k]))
    spur=abs(spectrum[k])*(1 if k==N//2 else 2)/sum(w)
    return dict(fitted_frequency_nominal_hz=b*FS/N,peak_codes=amp,dc_codes=dc,residual_rms_codes=math.sqrt(mse),fit_sinad_db=sinad,uncorrected_enob_indicator_bits=(sinad-1.76)/6.02,peak_dbfs=20*math.log10(amp/8192),largest_residual_fft_bin_hz=k*FS/N,largest_residual_bin_peak_codes=spur)

def selftest():
    # Independent synthetic sinusoid plus exactly known second harmonic.
    x=[25+700*math.cos(2*math.pi*163*i/N+.3)+7*math.sin(2*math.pi*326*i/N) for i in range(N)]
    m=pilot(x)
    require(abs(m['peak_codes']-700)<.1 and abs(m['fit_sinad_db']-40)<.05 and abs(m['fitted_frequency_nominal_hz']-163*FS/N)<100,'STOP_SYNTHETIC_FIT')
    require(abs(m['largest_residual_fft_bin_hz']-326*FS/N)<1,'STOP_SYNTHETIC_FFT')
    print('STEP62C_SYNTHETIC_SINE_FIT_PASS')

def verified(path, sha):
    data=path.read_bytes(); require(digest(data)==sha.upper(),f'STOP_HASH {path}'); return data



def alias_hz(f):
    return abs((f+FS/2)%FS-FS/2)

def spectral(y, m):
    # Fit fundamental at already estimated frequency; partition residual with
    # orthonormalized harmonic basis (orders 2..10, after DC and fundamental).
    b=m['fitted_frequency_nominal_hz']*N/FS
    mse, amp, dc, residual=fit_at(y,b)
    aliases=[alias_hz(h*b*FS/N) for h in range(1,11)]
    # Do not assign independent harmonic powers to unresolved aliases or DC/Nyquist.
    guard=2*FS/N
    require(all(guard<a<FS/2-guard for a in aliases) and all(abs(a-z)>guard for i,a in enumerate(aliases) for z in aliases[i+1:]),'STOP_HARMONIC_ALIAS_COLLISION')
    basis=[]
    def add(v):
        for _ in range(2):
            for q in basis:
                a=math.fsum(x*z for x,z in zip(v,q))
                v=[x-a*z for x,z in zip(v,q)]
        norm=math.sqrt(math.fsum(x*x for x in v))
        require(norm>1e-6,'STOP_HARMONIC_BASIS')
        q=[x/norm for x in v]; basis.append(q); return q
    add([1.0]*N)
    for h in range(1,11):
        for fn in (math.cos,math.sin):
            add([fn(2*math.pi*h*b*i/N) for i in range(N)])
    # Signal power is amplitude squared / 2, same convention as prior pilot.
    harmonics=[]; noise=residual[:]
    for h in range(2,11):
        energy=0.
        for q in basis[2*h-1:2*h+1]:
            a=math.fsum(x*z for x,z in zip(residual,q)); energy+=a*a
            noise=[x-a*z for x,z in zip(noise,q)]
        harmonics.append(dict(order=h,nominal_hz=h*b*FS/N,sampled_alias_hz=aliases[h-1],projected_power_codes2=energy/N))
    hp=sum(h['projected_power_codes2'] for h in harmonics)
    np=math.fsum(v*v for v in noise)/N
    require(abs(mse-hp-np)<max(1e-8,mse*1e-8),'STOP_POWER_PARTITION')
    require(min(hp,np,mse)>0,'STOP_ZERO_POWER')
    signal=amp*amp/2
    # Hann FFT of fundamental-removed residual; strongest BIN amplitude,
    # not a calibrated integrated off-bin spur measurement.
    w=[0.5-0.5*math.cos(2*math.pi*i/N) for i in range(N)]
    spec=fft_real([v*z for v,z in zip(residual,w)])
    peaks=[abs(z)*(1 if k in (0,N//2) else 2)/sum(w) for k,z in enumerate(spec)]
    k=max(range(1,len(peaks)),key=peaks.__getitem__)
    local=[j for j in range(1,len(peaks)-1) if peaks[j]>=peaks[j-1] and peaks[j]>=peaks[j+1]]
    local=sorted(set(local+[k]),key=peaks.__getitem__,reverse=True)[:5]
    return dict(peak_codes=amp,fit_sinad_db=10*math.log10(signal/mse),
        snr_excluding_h2_h10_db=10*math.log10(signal/np),
        thd_h2_h10_projected_dbc=10*math.log10(hp/signal),
        sfdr_hann_bin_estimate_db=20*math.log10(amp/peaks[k]),
        residual_rms_codes=math.sqrt(mse),nonharmonic_residual_rms_codes=math.sqrt(np),
        largest_residual_bin_hz=k*FS/N,largest_residual_bin_peak_codes=peaks[k],
        bin8_244khz_peak_codes=peaks[8],harmonics=harmonics,
        top_residual_bins=[dict(hz=j*FS/N,peak_codes=peaks[j]) for j in local],
        uncorrected_enob_indicator_bits=(10*math.log10(signal/mse)-1.76)/6.02)

def spectral_test():
    selftest()
    x=[31+3000*math.cos(2*math.pi*163*i/N+.2)+30*math.sin(2*math.pi*326*i/N)+10*math.cos(2*math.pi*8*i/N) for i in range(N)]
    # Exact frequency tests spectral partition independently of search bias.
    m=spectral(x,{'fitted_frequency_nominal_hz':163*FS/N})
    for key,target in [('thd_h2_h10_projected_dbc',-40),('snr_excluding_h2_h10_db',20*math.log10(300)),('sfdr_hann_bin_estimate_db',40),('fit_sinad_db',10*math.log10(3000**2/1000))]:
        require(abs(m[key]-target)<.001,'STOP_SPECTRAL_SYNTHETIC '+key)
    require(abs(m['bin8_244khz_peak_codes']-10)<.001,'STOP_SPECTRAL_BIN8')
    print('STEP62C_SYNTHETIC_HARMONIC_NOISE_SPUR_PARTITION_PASS')

def offbin_test():
    f=5_000_000.0
    y=[round(1200*math.cos(2*math.pi*f*i/FS+.2)+10*math.sin(2*math.pi*8*i/N)+5*math.sin(4*math.pi*f*i/FS)) for i in range(N)]
    m=pilot(y,f); sp=spectral(y,m)
    require(abs(m['fitted_frequency_nominal_hz']-f)<100 and abs(m['peak_codes']-1200)<1 and abs(sp['thd_h2_h10_projected_dbc']-20*math.log10(5/1200))<.5,'STOP_OFFBIN_TEST')
    print('STEP62C_SYNTHETIC_EXACT5MHZ_OFFBIN_PASS')

def high_frequency_test():
    for f in (20e6,30e6,60e6):
        # The fourth harmonic folds into the first Nyquist zone at every tested frequency.
        y=[round(1200*math.cos(2*math.pi*f*i/FS+.2)+12*math.cos(2*math.pi*4*f*i/FS+.4)+8*math.sin(2*math.pi*8*i/N)) for i in range(N)]
        m=pilot(y,f); sp=spectral(y,m)
        require(abs(m['fitted_frequency_nominal_hz']-f)<250 and abs(sp['peak_codes']-1200)<1 and abs(sp['thd_h2_h10_projected_dbc']+40)<.5,'STOP_HIGH_FREQ_TEST')
        h=sp['harmonics'][2]
        require(h['order']==4 and abs(h['sampled_alias_hz']-alias_hz(4*f))<1000 and abs(h['projected_power_codes2']-72)<4,'STOP_ALIAS_TEST')
        print(f'STEP62C_SYNTHETIC_{int(f/1e6)}MHZ_ALIAS_PASS')

def low_level_test():
    for f in (1e6,5e6,10e6,20e6,30e6,60e6):
        y=[round(400*math.cos(2*math.pi*f*i/FS+.2)+4*math.cos(2*math.pi*2*f*i/FS+.4)+20*math.sin(2*math.pi*8*i/N)) for i in range(N)]
        m=pilot(y,f); sp=spectral(y,m)
        require(abs(m['fitted_frequency_nominal_hz']-f)<250 and abs(m['peak_codes']-400)<1 and abs(sp['thd_h2_h10_projected_dbc']+40)<1,'STOP_LOW_LEVEL_SYNTHETIC')
    print('STEP62C_SYNTHETIC_LOW_LEVEL_ALL_SIX_FREQ_PASS')

def repeat_level_test():
    for f in (5e6,10e6):
        y=[round(1050*math.cos(2*math.pi*f*i/FS+.2)+10.5*math.cos(2*math.pi*2*f*i/FS+.4)+1*math.sin(2*math.pi*8*i/N)) for i in range(N)]
        m=pilot(y,f); sp=spectral(y,m)
        require(abs(m['fitted_frequency_nominal_hz']-f)<250 and abs(m['peak_codes']-1050)<1 and abs(sp['thd_h2_h10_projected_dbc']+40)<.5,'STOP_REPEAT_LEVEL_SYNTHETIC')
    print('STEP62C_SYNTHETIC_MINUS4_5_AND_10MHZ_PASS')

def main():
    spectral_test(); offbin_test(); high_frequency_test(); low_level_test(); repeat_level_test()
    if '--self-test' in sys.argv: return
    out=Path(sys.argv[1]); setup=json.loads((out/'setup.json').read_text(encoding='utf-8-sig'))
    f=float(setup['generator_set_frequency_hz'])
    require(setup['physical_inputs']==['IN1','IN2','IN3','IN4'] and setup['topology']=='QualifiedFourWaySplitter' and setup['generator_set_dbm']==-4 and setup['generator_set_offset_v']==0 and f in (5e6,10e6) and setup['scope_connected'] is False and setup['safe_input_and_termination_operator_confirmed'] is True,'STOP_SETUP')
    rows=[]; captures=[]
    names=[(ila,f'dynamic_ila{ila}_{k:02}.csv') for k in range(1,11) for ila in (1,2)]
    require(set(out.glob('dynamic_ila*.csv'))=={out/n for ila,n in names},'STOP_CAPTURE_SET')
    errors=[]
    for ila,name in names:
        data=(out/name).read_bytes(); x=read_capture(data,ila); sha=digest(data)
        captures.append(dict(file=name,sha256=sha,ila=ila))
        for j,y in enumerate(x):
            ch=2*(ila-1)+j
            try:
                require(min(y)>-8192 and max(y)<8191,'STOP_RAIL_HIT')
                m=pilot(y,f)
                require(100<m['peak_codes']<4500,'STOP_LEVEL_CHECK')
                rows.append(dict(channel=ch,file=name,sha256=sha,minimum=min(y),maximum=max(y),fitted_frequency_nominal_hz=m['fitted_frequency_nominal_hz'],peak_dbfs=m['peak_dbfs'],**spectral(y,m)))
            except ValueError as e:
                errors.append(dict(channel=ch,file=name,error=str(e),nominal_tone_peak_codes=fit_at(y,f*N/FS)[1],minimum=min(y),maximum=max(y)))
                print(f'STEP62C_CHANNEL_DIAGNOSTIC CH={ch} FILE={name} ERROR={e} NOMINAL_PEAK={errors[-1]["nominal_tone_peak_codes"]:.3f}')
    for r in captures: verified(out/r['file'],r['sha256'])
    keys=['peak_codes','peak_dbfs','fit_sinad_db','snr_excluding_h2_h10_db','thd_h2_h10_projected_dbc','sfdr_hann_bin_estimate_db','residual_rms_codes','bin8_244khz_peak_codes','fitted_frequency_nominal_hz']
    summaries=[]
    for ch in range(4):
        rr=[r for r in rows if r['channel']==ch]
        summary={key:dict(mean=statistics.mean(r[key] for r in rr),min=min(r[key] for r in rr),max=max(r[key] for r in rr)) for key in keys} if rr else {}
        summaries.append(dict(channel=ch,valid_records=len(rr),metrics=summary))
        print(f'STEP62C_CH={ch} RECORDS={len(rr)}/10 '+ ' '.join(f'{k.upper()}={summary[k]["mean"]:.4f}' for k in summary))
    report=dict(classification='PRELIMINARY_UNCALIBRATED_FOUR_CHANNEL_SYSTEM_POST_RESTORE_MINUS4_PILOT',setup=setup,sample_rate_nominal_hz=FS,captures=captures,records=rows,summary=summaries,errors=errors,scientific_signoff=False,publication_authorized=False,limitations=['Generator settings only; voltage, clock and source purity not independently measured.','Same operator-reported cascaded splitter topology as Step61A; nominal -4 dBm post-restoration repeat. No calibrated gain/bandwidth or crosstalk claim.','SNR excludes sampled aliases of H2-H10; SFDR is Hann FFT bin estimate; ENOB not full-scale. Analog harmonic orders cannot be uniquely attributed to physical sources.','Both pairs captured sequentially, not synchronized across pairs.','Per-channel peak acceptance is a pilot guard, not hardware electrical protection.'])
    payload=json.dumps(report,indent=2,allow_nan=False).encode(); (out/'dynamic_review.json').write_bytes(payload)
    print('STEP62C_20_CSV_HASH_CONTENT_PASS')
    print('STEP62C_REVIEW_SHA256='+digest(payload))
    require(not errors and len(rows)==40,'STOP_PARTIAL_SPECTRAL_REVIEW_TURN_GENERATOR_OFF')
    print('STEP62C_40_CHANNEL_RECORD_SPECTRAL_PASS')
if __name__=='__main__': main()

'@

[IO.File]::WriteAllText("$outDir\dynamic_capture.tcl",$tcl,$utf8)
[IO.File]::WriteAllText("$outDir\dynamic_analyze.py",$analysis,$utf8)
Write-Host "STEP62C_WORK_DIRECTORY=$outDir"
try {
    & $python "$outDir\dynamic_analyze.py" --self-test
    if($LASTEXITCODE -ne 0){throw 'STOP_ANALYZER_SELFTEST'}
    $cmd='/d /s /c ""'+$vivado+'" -mode batch -source dynamic_capture.tcl -log vivado.log -journal vivado.jou"'
    $proc=Start-Process -FilePath $env:ComSpec -ArgumentList $cmd -WorkingDirectory $outDir -RedirectStandardOutput "$outDir\stdout.txt" -RedirectStandardError "$outDir\stderr.txt" -NoNewWindow -PassThru -Wait
    $newlog=(ReadText "$outDir\stdout.txt")+"`n"+(ReadText "$outDir\stderr.txt")
    Write-Host "STEP62C_NATIVE_EXIT=$($proc.ExitCode)"
    if($proc.ExitCode -ne 0 -or $newlog -match '(?im)^\s*(ERROR:|FATAL:)'){Write-Host $newlog;throw 'STOP_CAPTURE_EXECUTION'}
    foreach($marker in @('STEP62C_EXPECTED_JTAG_CHAIN_250KHZ_PASS','STEP62C_NORMAL_DEBUG_IDENTITY_PASS','STEP62C_20_CAPTURES_EXPORTED')){RequireMarker $newlog $marker}
    foreach($ila in 1..2){foreach($k in 1..10){$name='dynamic_ila{0}_{1:D2}.csv' -f $ila,$k;RequireMarker $newlog "STEP62C_CAPTURE_EXPORTED ILA=$ila RECORD=$k FILE=$name"}}
    & $python "$outDir\dynamic_analyze.py" $outDir
    if($LASTEXITCODE -ne 0){throw 'STOP_DYNAMIC_ANALYSIS_TURN_GENERATOR_OFF'}
} finally {AuditCombinedSweep; AuditSplitterBaseline; AuditPriorDiagnostic; AuditOneMHz; AuditMappingPilot; AuditModerateRuns; AuditHighRuns; Verify "$outDir\prior_level_metadata_correction.json" $correctionHash; Verify "$outDir\prior_frequency_metadata_correction.json" $frequencyCorrectionHash}
Write-Host 'STEP62C_FOUR_CHANNEL_SPECTRAL_PILOT_READY'
Write-Host 'GENERATOR_OFF_NOW_NO_PROGRAM_NO_GITHUB_PUSH_NOT_SCIENTIFIC_SIGNOFF'
