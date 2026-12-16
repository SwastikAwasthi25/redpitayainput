"""Read-only offline crosstalk verification and engineering milestone consolidation."""
import csv, hashlib, json, math, statistics, sys, tempfile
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
        require(max(raw0,s0,raw1,s1)<16384 and cnt<65536 and status==15 and (prev is None or cnt==(prev+1)%65536),f'STOP_STATUS_COUNTER_WIDTH {k}')
        prev = cnt
        for j,(r,s) in enumerate(((raw0,s0),(raw1,s1))):
            require((r^0x1fff)==s,f'STOP_MAPPING {k}')
            x[j].append(s if s<8192 else s-16384)
    return x



ROOT=Path(r'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221')
RUNS=[
 ('IN1','hw66a_20261213_132231_581','6144BAE63CC7A3D017D2699832812489E26B5C9E6963C6C77EFCA3D9F5F6CBA6'),
 ('IN2','hw66a_20261213_132843_453','C89D02E421B4CE1EC66838144A45C8C913225AA6F9B1B40BCB53759477593C46'),
 ('IN3','hw66a_20261213_133233_106','67A23CBBB005801ACF1C644E99C1496915AE292CC217A9AC2989372C87AA899D'),
 ('IN4','hw66a_20261213_133540_248','81838BF20D5BF9C72714510545B0095A12EEC9D1F3CFD732216E2DD516E202DA')]
PINS={
 'dynamic':('review63a_fix1_20261213_072214_230506/review.json','05E41A8149DC24F5F7E4645FCC1CB094177E303FC19ED2BF44F9730B6F36B9FA'),
 'noise':('review64a_20261213_073634_119830/review.json','2618DAC8362F6ACA702BBA27637A1AA8A8F97E4D49322748AF7E4C74E4ECE777'),
 'matching':('review65a_20261213_073834_631469/review.json','DE54B65B8247177C262A92A3D1D9D1238E2B0A7169785E9557DD190F032374D5')}
C=[math.cos(2*math.pi*33*i/N) for i in range(N)]
S=[math.sin(2*math.pi*33*i/N) for i in range(N)]
def pinned(p,h):
    b=p.read_bytes(); require(digest(b)==h.upper(),f'STOP_HASH {p}'); return b

def load(p,h): return json.loads(pinned(p,h).decode('utf-8-sig'))
def close(a,b,where):
    require(math.isclose(a,b,rel_tol=1e-7,abs_tol=1e-6),f'STOP_METRIC {where}: {a} != {b}')
def metric(x,ch):
    m=sum(x)/N
    return dict(channel=ch,mean_codes=m,population_std_codes=math.sqrt(max(0,sum(v*v for v in x)/N-m*m)),tone_peak_codes=2*math.hypot(sum(v*c for v,c in zip(x,C)),sum(v*s for v,s in zip(x,S)))/N,min=min(x),max=max(x),mapping_errors=0)
def summarize(rows):
    result=[]
    for c in range(4):
        a=[r['tone_peak_codes'] for r in rows if r['channel']==c]
        require(len(a)==10,'STOP_CHANNEL_COUNT')
        result.append(dict(channel=c,records=10,tone_mean=statistics.mean(a),tone_min=min(a),tone_max=max(a)))
    return result

def ratios(summary,c):
    d=summary[c]; require(d['tone_min']>0,'STOP_ZERO_DRIVEN')
    out=[]
    for v in summary:
        j=v['channel']
        if j==c: continue
        def db(a,b): return 20*math.log10(a/b) if a>0 else None
        out.append(dict(driven_input=f'IN{c+1}',driven_channel=c,victim_channel=j,observed_mean_tone_ratio_db=db(v['tone_mean'],d['tone_mean']),observed_max_over_min_ratio_db=db(v['tone_max'],d['tone_min'])))
    return out

def review(root,port,sha):
    c=int(port[-1])-1; p=root/'mapping_review.json'; d=load(p,sha); setup=d['setup']
    require(d['classification']=='CURRENT_SINGLE_INPUT_LEAKAGE_PILOT' and d['candidate_pass'] is True and d['candidate_channel']==c and d['clipped_channel_records']==0 and d['scientific_signoff'] is False and d['publication_authorized'] is False,'STOP_REPORT_SCOPE')
    require(setup['physical_input']==port and setup['generator_set_frequency_hz']==1007080 and setup['generator_set_dbm']==-16 and setup['generator_set_offset_v']==0 and setup['nominal_sample_rate_hz']==125000000 and setup['tone_bin']==33 and setup['release']=='corrected_202','STOP_SETUP')
    require(all(setup[k] is True for k in ('direct_connection_no_splitter_operator_confirmed','other_three_50ohm_operator_confirmed','safe_input_range_operator_confirmed','generator_settings_operator_confirmed')) and setup['scope_connected'] is False and all(setup[k] is None for k in ('measured_vpp','measured_offset_v','measured_frequency_hz')) and setup['hardware_setup_independently_verified'] is False,'STOP_SETUP_CONFIRMATIONS')
    expected={f'map_ila{i}_{k:02d}.csv' for i in (1,2) for k in range(1,11)}
    records=d['capture_results']; require(len(records)==20 and {r['file'] for r in records}==expected and {x.name for x in root.glob('map_ila*.csv')}==expected,'STOP_CAPTURE_SET')
    allrows=[]
    for r in records:
        i=r['ila']; k=r['record']; require(i in SPECS and 1<=k<=10 and r['file']==f'map_ila{i}_{k:02d}.csv' and r['uuid']==SPECS[i][3] and r['samples']==N and r['counter_errors']==r['status_errors']==0,'STOP_CAPTURE_SCOPE')
        b=pinned(root/r['file'],r['sha256']); xx=read_capture(b,i)
        data=list(csv.reader(b.decode('utf-8-sig').splitlines())); require(int(data[2][7],16)==r['first_counter'] and int(data[-1][7],16)==r['last_counter'],'STOP_COUNTER_ENDPOINT')
        saved={v['channel']:v for v in r['channels']}; require(len(r['channels'])==2 and set(saved)==set(SPECS[i][0]),'STOP_METRIC_SET')
        for ch,x in zip(SPECS[i][0],xx):
            m=metric(x,ch); require(m['min']>-8192 and m['max']<8191,'STOP_CLIPPING')
            for key,val in m.items(): close(val,saved[ch][key],f'{r["file"]} CH{ch} {key}')
            allrows.append(dict(file=r['file'],sha256=r['sha256'],**m))
    summary=summarize(allrows); saved={r['channel']:r for r in d['channel_summary']};require(len(d['channel_summary'])==4 and set(saved)==set(range(4)),'STOP_SUMMARY_SET')
    for row in summary:
        for key,val in row.items():close(val,saved[row['channel']][key],f'SUMMARY {key}')
    driven=summary[c]; other=max(r['tone_max'] for r in summary if r['channel']!=c); dom=driven['tone_min']/max(.001,other)
    require(driven['tone_min']>=400 and driven['tone_max']<=1100 and dom>=5 and driven['tone_mean']==max(r['tone_mean'] for r in summary),'STOP_DRIVEN_GATE');close(dom,d['minimum_dominance_ratio'],'DOMINANCE')
    rr=ratios(summary,c); saved={r['victim_channel']:r for r in d['leakage']};require(len(d['leakage'])==3 and set(saved)=={j for j in range(4) if j!=c},'STOP_LEAKAGE_SET')
    for row in rr:
        for key in ('observed_mean_tone_ratio_db','observed_max_over_min_ratio_db'):
            val=row[key]; old=saved[row['victim_channel']][key]
            if val is None: require(old is None,'STOP_NULL_RATIO')
            else: close(val,old,key)
    for r in records: pinned(root/r['file'],r['sha256'])
    pinned(p,sha)
    return dict(port=port,folder=root.name,review_sha256=sha,setup=setup,summary=summary,dominance=dom,leakage=rr,records=allrows)

def selftest():
    # Generate a complete synthetic 20-file fixture with identical schema.
    with tempfile.TemporaryDirectory() as td:
        root=Path(td); records=[]; rows=[]
        for i,(channels,suffix,pair,uuid) in SPECS.items():
            header=['Sample in Buffer','Sample in Window','TRIGGER']
            for j,ch in enumerate(channels):header += [BASE+f'adc_raw[{ch}]_{suffix[2*j]}[13:0]',BASE+f'adc_signed[{ch}]_{suffix[2*j+1]}[13:0]']
            header += [BASE+f'counter{pair}[15:0]',BASE+f'status{pair}_sync[3:0]']
            for k in range(1,11):
                xs=[[round(30+(730 if ch==0 else 1)*math.sin(2*math.pi*33*t/N+.1*k)) for t in range(N)] for ch in channels]
                lines=[','.join(header),'Radix - UNSIGNED,UNSIGNED,UNSIGNED,HEX,HEX,HEX,HEX,HEX,HEX']
                for t in range(N):
                    s0,s1=(x[t]&16383 for x in xs);lines.append(f'{t},{t},{int(t==0)},{s0^8191:x},{s0:x},{s1^8191:x},{s1:x},{(65000+t)%65536:x},f')
                b=('\n'.join(lines)+'\n').encode(); f=f'map_ila{i}_{k:02d}.csv';(root/f).write_bytes(b)
                mm=[metric(x,ch) for ch,x in zip(channels,xs)];rows.extend(mm);records.append(dict(ila=i,record=k,file=f,uuid=uuid,samples=N,counter_errors=0,status_errors=0,first_counter=65000,last_counter=(65000+4095)%65536,sha256=digest(b),channels=mm))
        su=summarize(rows); dom=su[0]['tone_min']/max(.001,max(r['tone_max'] for r in su[1:])); setup=dict(physical_input='IN1',generator_set_frequency_hz=1007080,generator_set_dbm=-16,generator_set_offset_v=0,nominal_sample_rate_hz=125000000,tone_bin=33,release='corrected_202',direct_connection_no_splitter_operator_confirmed=True,other_three_50ohm_operator_confirmed=True,safe_input_range_operator_confirmed=True,generator_settings_operator_confirmed=True,scope_connected=False,measured_vpp=None,measured_offset_v=None,measured_frequency_hz=None,hardware_setup_independently_verified=False)
        d=dict(classification='CURRENT_SINGLE_INPUT_LEAKAGE_PILOT',candidate_pass=True,candidate_channel=0,clipped_channel_records=0,scientific_signoff=False,publication_authorized=False,setup=setup,capture_results=records,channel_summary=su,minimum_dominance_ratio=dom,leakage=ratios(su,0));p=root/'mapping_review.json';p.write_text(json.dumps(d));h=digest(p.read_bytes())
        require(len(review(root,'IN1',h)['records'])==40,'SELFTEST_REVIEW')
        f=root/records[0]['file'];b=f.read_bytes();f.write_bytes(b+b' ')
        try: review(root,'IN1',h)
        except ValueError as e:require('STOP_HASH' in str(e),'SELFTEST_WRONG_FAILURE')
        else:raise ValueError('SELFTEST_HASH_NOT_REJECTED')
        f.write_bytes(b);d['capture_results'][0]['channels'][0]['tone_peak_codes']+=1;p.write_text(json.dumps(d))
        try:review(root,'IN1',digest(p.read_bytes()))
        except ValueError as e:require('STOP_METRIC' in str(e),'SELFTEST_WRONG_FAILURE')
        else:raise ValueError('SELFTEST_METRIC_NOT_REJECTED')
    print('STEP67_SYNTHETIC_FULL_RUN_AND_TAMPER_REJECTION_PASS')

def write_csv(p,rows):
    with p.open('x',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    docs={k:load(ROOT/p,h) for k,(p,h) in PINS.items()}
    require(all(d['scientific_signoff'] is False and d['publication_authorized'] is False for d in docs.values()),'STOP_PRIOR_FLAGS')
    dy,no,ma=(docs[k] for k in ('dynamic','noise','matching'))
    require(dy['classification']=='PRELIMINARY_UNCALIBRATED_TWO_LEVEL_SYSTEM_DYNAMIC_CHARACTERIZATION' and len(dy['records'])==480 and len(dy['sources'])==12 and len(dy['summary'])==48 and len(dy['comparisons'])==24,'STOP_DYNAMIC_SCOPE')
    require(no['classification']=='TERMINATED_INPUT_ENGINEERING_COMPARISON' and len(no['comparison'])==4,'STOP_NOISE_SCOPE')
    require(ma['classification']=='DERIVED_UNCALIBRATED_SYSTEM_MATCHING_AND_HISTORICAL_LEAKAGE' and len(ma['relative_gain'])==48 and len(ma['historical_leakage'])==12,'STOP_MATCHING_SCOPE')
    print('STEP67_PRIOR_THREE_REPORT_HASHES_AND_SCOPE_PASS',flush=True)
    accepted=[]
    for port,folder,sha in RUNS:
        accepted.append(review(ROOT/folder,port,sha));print(f'STEP67_{port}_20_CSV_40_CHANNEL_RECHECK_PASS',flush=True)
    require(sum(len(a['records']) for a in accepted)==160,'STOP_TOTAL')
    old={(r['driven_input'],r['victim_channel']):r for r in ma['historical_leakage']}; require(len(old)==12,'STOP_OLD_MATRIX')
    comparison=[]
    for a in accepted:
        for r in a['leakage']:
            prev=old[r['driven_input'],r['victim_channel']]['observed_mean_tone_ratio_db'];cur=r['observed_mean_tone_ratio_db'];comparison.append(dict(**r,historical_mean_ratio_db=prev,numeric_reduction_db=prev-cur if prev is not None and cur is not None else None))
            print(f'STEP67_{r["driven_input"]}_CH{r["victim_channel"]}_RATIO_DB={cur} HISTORICAL_DB={prev}')
    # Consolidate references and derived metrics; do not repeat previous raw rechecks.
    ledger=[('Frequency plan','measurement-level complete','Nominal 125 MS/s plan; not clock calibration'),('Digital patterns','measurement-level complete','Previously verified digital patterns'),('Timing margin','measurement-level complete','Common tap window; no absolute eye/BER claim'),('Physical channel mapping','measurement-level complete','Four direct inputs'),('Terminated noise','measurement-level complete','Two sessions; RMS in codes'),('Dynamic metrics','pilot complete','Two low input levels; near-full-scale/source purity pending'),('Gain and offset','partial','Digital DC and relative gain; measured input voltage required'),('DNL/INL/missing codes','pending','Calibrated ramp or sine histogram, full intended range, adequate sample count'),('Bandwidth','partial','Six-point combined path response; fixture de-embedding and finer sweep pending'),('Jitter','pending','Suitable high-frequency low-jitter source, reference and method needed'),('Crosstalk','pilot complete','One frequency/level, observed ratios; floor/fixture qualification and frequency dependence pending'),('Channel matching','pilot complete','Relative path amplitude, no calibrated gain/phase'),('Source purity','pending','Independent source spectral and level verification'),('Repeatability','partial','Within-session records and two sessions; controlled restart/temperature/fixture protocol pending')]
    status=[dict(task=a,status=b,limitation=c) for a,b,c in ledger]
    for p,h in PINS.values():pinned(ROOT/p,h)
    out=ROOT/('review67_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f'));out.mkdir(exist_ok=False)
    data=dict(classification='UNCALIBRATED_ENGINEERING_CAMPAIGN_CLOSURE',scientific_signoff=False,publication_authorized=False,prior_report_pins=PINS,accepted_current_leakage=accepted,leakage_comparison=comparison,dynamic_summary=dy['summary'],dynamic_comparisons=dy['comparisons'],noise_offset_comparison=no['comparison'],relative_gain=ma['relative_gain'],measurement_status=status,limitations=['Only four hash-pinned accepted leakage runs rechecked here; all failed runs excluded and untouched.','Prior dynamic/noise/matching results reused by report SHA256, not raw reanalyzed here.','Fixed bin33 tone magnitudes; low-level victim results may be noise-floor limited; no calibrated ADC-only isolation.','Operator-confirmed setup, no scope, source purity or calibrated voltage; no simultaneous phase claims.','Prior digital milestone status inherited from project history, not independently reverified in this script.','No hardware, programming or GitHub actions.'])
    p=out/'review.json';p.write_text(json.dumps(data,indent=2,allow_nan=False),encoding='utf-8')
    write_csv(out/'crosstalk_comparison.csv',comparison);write_csv(out/'measurement_status.csv',status)
    print('STEP67_REVIEW_DIRECTORY='+str(out));print('STEP67_REVIEW_SHA256='+digest(p.read_bytes()))
    print('STEP67_80_CSV_160_CHANNEL_RECHECK_PASS')
    print('STEP67_ENGINEERING_CAMPAIGN_CLOSURE_READY_NO_SCIENTIFIC_SIGNOFF')

if __name__=='__main__':
    selftest()
    if sys.argv[1:]!=['--self-test']:
        require(len(sys.argv)==1,'STOP_UNKNOWN_ARGUMENT');main()
