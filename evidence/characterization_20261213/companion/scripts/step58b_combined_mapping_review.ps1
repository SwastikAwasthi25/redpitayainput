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
    Write-Host "STEP58B_MANIFEST_AUDIT_PASS HISTORICAL=$($hist.Count) SNAPSHOT=$($snap.Count) OUTPUTS=$($out.Count)"
}
Write-Host 'STEP58B_OFFLINE_COMBINED_MAPPING_REVIEW'
Write-Host 'NO_HARDWARE_ACCESS_NO_PROGRAM_NO_PS_WRITE_NO_GITHUB_PUSH'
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
    Write-Host 'STEP58B_BIT_LTX_MANIFEST_IDENTITY_PASS'
    Write-Host 'STEP58B_PREVIOUS_CHECKERBOARD_ARTIFACTS_PRESERVED' 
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
Write-Host 'STEP58B_STEP54_AND_SWEEP_EVIDENCE_PASS'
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
    Write-Host 'STEP58B_NORMAL_RELEASE_ORIGINAL_BACKUP_PROVENANCE_PASS'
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

$runs=@(
    @{input='IN1';ch=0;dir='hw58a_20261212_165613_157';sha='EC29CFA56776D0D3C77D654F888485F3BCC2FA685B847163D58D140F7CA6E6CB'},
    @{input='IN2';ch=1;dir='hw58a_fix1_20261212_170256_831';sha='24A927427E33558C9CA0E0D9A5D8C1D9218A958E7E4A1DC058D1D70650C897F8'},
    @{input='IN3';ch=2;dir='hw58a_fix1_20261212_170605_953';sha='5B1106117837FD1667A3177ADD4B9C37FB5E0F02D4EBCEF4D729D0872BAEFD78'},
    @{input='IN4';ch=3;dir='hw58a_fix1_20261212_170944_639';sha='B30B1B807AE40A78F649C36CA8841877DA9ACCB84B44C524B8ABD5A5C0C5852B'}
)
function Near([double]$a,[double]$b) {if ([double]::IsNaN($a) -or [double]::IsNaN($b) -or [double]::IsInfinity($a) -or [double]::IsInfinity($b) -or [Math]::Abs($a-$b) -gt 0.000001) {throw "STOP_METRIC_MISMATCH $a $b"}}
AuditPrior
$all=@(foreach($run in $runs){
    $dir=Join-Path $pipe $run.dir
    $p=Join-Path $dir 'mapping_review.json'
    Verify $p $run.sha
    $m=ConvertFrom-Json -InputObject (ReadText $p)
    if($m.setup.physical_input -ne $run.input -or $m.candidate_channel -ne $run.ch -or $m.candidate_pass -ne $true -or $m.clipped_channel_records -ne 0 -or @($m.capture_results).Count -ne 6 -or @($m.channel_summary).Count -ne 4 -or $m.scientific_signoff -ne $false) {throw 'STOP_REPORT_SCOPE'}
    $correctionHash=$null
    if($run.ch -ne 0){
        if($m.setup.scope_connected -ne $false -or $null -ne $m.setup.measured_vpp -or $null -ne $m.setup.measured_frequency_hz -or $null -ne $m.setup.measured_offset_v -or $m.setup.generator_set_dbm -ne -16 -or $m.setup.generator_set_frequency_hz -ne 1007080 -or $m.setup.generator_set_offset_v -ne 0) {throw 'STOP_GENERATOR_METADATA'}
        $cp=Join-Path $dir 'IN1_metadata_correction.json'
        $c=ConvertFrom-Json -InputObject (ReadText $cp)
        if($c.prior_input -ne 'IN1' -or $c.prior_review_sha256 -ne $runs[0].sha -or $c.prior_candidate_channel -ne 0 -or $c.classification -ne 'PRELIMINARY_MAPPING_ONLY' -or $c.operator_clarification -notmatch 'no oscilloscope') {throw 'STOP_IN1_CORRECTION'}
        $correctionHash=Hash $cp
    }
    $log=(ReadText "$dir\stdout.txt")+"`n"+(ReadText "$dir\stderr.txt")
    if($log -match '(?im)^\s*(ERROR:|FATAL:)'){throw 'STOP_CAPTURE_LOG_ERRORS'}
    # Original runtime markers retain their original step prefix.
    foreach($marker in @('STEP58A_EXPECTED_JTAG_CHAIN_250KHZ_PASS','STEP58A_NORMAL_DEBUG_IDENTITY_PASS','STEP58A_6_CAPTURES_EXPORTED')){RequireMarker $log $marker}
    $records=@(foreach($k in 1..3){foreach($spec in $specs){
        $name='map_ila{0}_{1:D2}.csv' -f $spec.n,$k
        $oldRec=@($m.capture_results | Where-Object {$_.file -eq $name})
        if($oldRec.Count -ne 1){throw 'STOP_CAPTURE_IDENTITY'}
        $oldRec=$oldRec[0]
        $file=Join-Path $dir $name
        Verify $file $oldRec.sha256
        $new=ReviewCapture $spec $file $k
        foreach($field in @('ila','uuid','record','file','sha256','samples','counter_errors','status_errors','first_counter','last_counter')){if($new.$field -ne $oldRec.$field){throw "STOP_RECORD_FIELD $field"}}
        if(@($oldRec.channels).Count -ne 2){throw 'STOP_CHANNEL_COUNT'}
        foreach($v in $new.channels){
            $o=@($oldRec.channels | Where-Object {$_.channel -eq $v.channel})
            if($o.Count -ne 1 -or $v.min -le -8192 -or $v.max -ge 8191){throw 'STOP_CHANNEL_OR_CLIPPING'}
            foreach($field in @('tone_peak_codes','mean_codes','population_std_codes','min','max','mapping_errors')){Near $v.$field $o[0].$field}
        }
        $new
    }})
    $summary=@(foreach($ch in 0..3){
        $values=@(foreach($rec in $records){foreach($v in $rec.channels){if($v.channel -eq $ch){$v}}})
        if($values.Count -ne 3){throw 'STOP_CHANNEL_RECORDS'}
        $stats=$values | Measure-Object tone_peak_codes -Average -Minimum -Maximum
        $o=@($m.channel_summary | Where-Object {$_.channel -eq $ch})
        if($o.Count -ne 1 -or $o[0].records -ne 3){throw 'STOP_SUMMARY_SCOPE'}
        Near $stats.Average $o[0].tone_mean; Near $stats.Minimum $o[0].tone_min; Near $stats.Maximum $o[0].tone_max
        [pscustomobject]@{channel=$ch;tone_mean=$stats.Average;tone_min=$stats.Minimum;tone_max=$stats.Maximum}
    })
    $rank=@($summary | Sort-Object tone_mean -Descending)
    $ratio=$rank[0].tone_min/[Math]::Max(0.001,($rank[1..3] | Measure-Object tone_max -Maximum).Maximum)
    Near $ratio $m.minimum_dominance_ratio
    if($rank[0].channel -ne $run.ch -or $rank[0].tone_min -lt 100 -or $ratio -lt 5){throw 'STOP_MAPPING_GATE'}
    Write-Host ('STEP58B_INPUT={0} CH={1} DOMINANCE={2:F3} CAPTURES=6 PASS' -f $run.input,$run.ch,$ratio)
    [pscustomobject]@{physical_input=$run.input;logical_channel=$run.ch;review_path=$p;review_sha256=$run.sha;metadata_correction_sha256=$correctionHash;dominance_ratio=$ratio;channel_summary=$summary;captures=$records}
})
if($all.Count -ne 4 -or (@($all.logical_channel | Sort-Object -Unique) -join ',') -ne '0,1,2,3'){throw 'STOP_NOT_BIJECTIVE'}
AuditPrior
foreach($run in $all){Verify $run.review_path $run.review_sha256;foreach($rec in $run.captures){Verify (Join-Path (Split-Path $run.review_path -Parent) $rec.file) $rec.sha256}}
$outDir="$pipe\review58b_$(Get-Date -Format 'yyyyMMdd_HHmmss_fff')"
if(Test-Path -LiteralPath $outDir){throw 'STOP_OUTPUT_EXISTS'}
$null=New-Item -ItemType Directory -Path $outDir
$report=[ordered]@{classification='PHYSICAL_MAPPING_UNCALIBRATED_GENERATOR_STIMULUS';utc=[DateTime]::UtcNow.ToString('o');release='corrected_202';nominal_sample_rate_hz=125000000;nominal_generator_frequency_hz=1007080;generator_set_dbm=-16;scope_connected=$false;measured_input_voltage=$null;measured_frequency=$null;in1_metadata_note='Original scope-confirmed values superseded by operator clarification; no oscilloscope used.';capture_count=24;channel_samples=196608;mapping=$all;scientific_signoff=$false;publication_authorized=$false}
$outPath=Join-Path $outDir 'mapping_review.json'
[IO.File]::WriteAllText($outPath,($report | ConvertTo-Json -Depth 12),$utf8)
Write-Host 'STEP58B_24_RAW_CAPTURES_REANALYSIS_PASS'
Write-Host 'STEP58B_ONE_TO_ONE_MAPPING_PASS IN1=CH0 IN2=CH1 IN3=CH2 IN4=CH3'
Write-Host "STEP58B_REVIEW_DIRECTORY=$outDir"
Write-Host "STEP58B_REVIEW_SHA256=$(Hash $outPath)"
Write-Host 'STEP58B_MAPPING_COMPLETE_UNCALIBRATED_STIMULUS_DYNAMIC_TESTS_PENDING'
Write-Host 'NO_HARDWARE_CHANGE_NO_PROGRAM_NO_GITHUB_PUSH_NOT_SCIENTIFIC_SIGNOFF'
