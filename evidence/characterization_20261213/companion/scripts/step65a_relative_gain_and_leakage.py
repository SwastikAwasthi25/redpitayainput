"""Offline derived metrics from three already independently checked reports.
No raw reanalysis, hardware access, calibration, or publication authorization.
"""
import csv, hashlib, json, math, sys
from pathlib import Path
from datetime import datetime, timezone

ROOT=Path(r'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221')
PINS={
 'dynamic':('review63a_fix1_20261213_072214_230506/review.json','05E41A8149DC24F5F7E4645FCC1CB094177E303FC19ED2BF44F9730B6F36B9FA'),
 'noise':('review64a_20261213_073634_119830/review.json','2618DAC8362F6ACA702BBA27637A1AA8A8F97E4D49322748AF7E4C74E4ECE777'),
 'mapping':('review58b_20261212_171437_509/mapping_review.json','6F554B41A9587D3540280444B62F7D34F56320174657203A89E7AF5C04F9916E')}
FREQS=(1000000,5000000,10000000,20000000,30000000,60000000)
def require(ok,msg):
    if not ok: raise ValueError(msg)
def digest(b): return hashlib.sha256(b).hexdigest().upper()
def decode(b,h):
    require(digest(b)==h,'STOP_REPORT_HASH_MISMATCH'); return json.loads(b.decode('utf-8-sig'))
def load(root,pin):
    path,h=pin; return decode((root/path).read_bytes(),h)
def db(a,b):
    require(math.isfinite(a) and math.isfinite(b) and a>0 and b>0,'STOP_INVALID_AMPLITUDE')
    return 20*math.log10(a/b)
def matching(rows):
    idx={(r['generator_dbm'],r['frequency_hz'],r['channel']):r for r in rows}
    require(len(rows)==len(idx)==48 and set(idx)=={(p,f,c) for p in (-10,-4) for f in FREQS for c in range(4)},'STOP_DYNAMIC_GRID')
    out=[]
    for p in (-10,-4):
        for f in FREQS:
            rr=[idx[p,f,c] for c in range(4)]; amps=[r['peak_codes'] for r in rr]
            require(all(r['records']==10 for r in rr),'STOP_RECORD_COUNT')
            for c,a in enumerate(amps):
                out.append(dict(generator_dbm=p,frequency_hz=f,channel=c,peak_codes=a,relative_to_ch0_db=db(a,amps[0]),peak_to_peak_channel_spread_db=db(max(amps),min(amps)),relative_to_same_channel_1mhz_db=db(a,idx[p,1000000,c]['peak_codes'])))
    return out

def leakage(mapping):
    require(len(mapping)==4 and {r['logical_channel'] for r in mapping}==set(range(4)),'STOP_MAPPING_SET')
    out=[]
    for run in sorted(mapping,key=lambda r:r['logical_channel']):
        c=run['logical_channel']; require(run['physical_input']==f'IN{c+1}' and len(run['captures'])==6,'STOP_MAPPING_SCOPE')
        rr={r['channel']:r for r in run['channel_summary']};require(len(rr)==4 and set(rr)==set(range(4)),'STOP_MAPPING_SUMMARY')
        for r in rr.values():
            require(0<=r['tone_min']<=r['tone_mean']<=r['tone_max'] and math.isfinite(r['tone_max']),'STOP_MAPPING_METRIC')
        denom=rr[c]['tone_mean']; require(denom>0 and rr[c]['tone_min']>0,'STOP_DRIVEN_AMPLITUDE')
        dominance=rr[c]['tone_min']/max(.001,max(rr[j]['tone_max'] for j in range(4) if j!=c))
        require(math.isclose(dominance,run['dominance_ratio'],rel_tol=1e-8,abs_tol=1e-7),'STOP_DOMINANCE_MISMATCH')
        for j in range(4):
            if j==c: continue
            n=rr[j]['tone_mean']; mx=rr[j]['tone_max']
            out.append(dict(driven_input=run['physical_input'],driven_channel=c,victim_channel=j,driven_mean_peak_codes=denom,victim_mean_peak_codes=n,observed_mean_tone_ratio_db=db(n,denom) if n>0 else None,observed_max_over_min_ratio_db=db(mx,rr[c]['tone_min']) if mx>0 else None,session='historical_pre_restoration',generator_dbm=-16,nominal_frequency_hz=1007080))
    return out

def write_csv(path,rows):
    with path.open('x',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def selftest():
    require(abs(db(2,1)-6.020599913)<1e-8,'SELFTEST_DB')
    rows=[dict(generator_dbm=p,frequency_hz=f,channel=c,peak_codes=(100+c)* (1 if p==-10 else 2),records=10) for p in (-10,-4) for f in FREQS for c in range(4)]
    require(len(matching(rows))==48 and matching(rows)[0]['relative_to_ch0_db']==0,'SELFTEST_MATCHING')
    runs=[]
    for c in range(4):
        runs.append(dict(logical_channel=c,physical_input=f'IN{c+1}',captures=[None]*6,dominance_ratio=100,channel_summary=[dict(channel=j,tone_mean=100 if c==j else 1,tone_min=100 if c==j else 1,tone_max=100 if c==j else 1) for j in range(4)]))
    require(len(leakage(runs))==12 and leakage(runs)[0]['observed_mean_tone_ratio_db']==-40,'SELFTEST_LEAKAGE')
    b=b'{"test":1}';require(decode(b,digest(b))['test']==1,'SELFTEST_HASH')
    try: decode(b+b' ',digest(b))
    except ValueError: pass
    else: raise ValueError('SELFTEST_TAMPER')
    print('STEP65A_SYNTHETIC_METRIC_AND_HASH_TEST_PASS')

def main():
    print('STEP65A_OFFLINE_REPORT_DERIVATION_ONLY')
    d,n,m=(load(ROOT,PINS[k]) for k in ('dynamic','noise','mapping'))
    require(d['classification']=='PRELIMINARY_UNCALIBRATED_TWO_LEVEL_SYSTEM_DYNAMIC_CHARACTERIZATION' and len(d['records'])==480 and len(d['sources'])==12,'STOP_DYNAMIC_SCOPE')
    require(n['classification']=='TERMINATED_INPUT_ENGINEERING_COMPARISON','STOP_NOISE_SCOPE')
    require(m['classification']=='PHYSICAL_MAPPING_UNCALIBRATED_GENERATOR_STIMULUS' and m['capture_count']==24 and m['channel_samples']==196608 and m['generator_set_dbm']==-16 and m['nominal_generator_frequency_hz']==1007080,'STOP_MAPPING_SCOPE')
    require(all(r['scientific_signoff'] is False and r['publication_authorized'] is False for r in (d,n,m)),'STOP_SCOPE_FLAGS')
    a=matching(d['summary']); l=leakage(m['mapping']); offsets=n['comparison']
    require(len(offsets)==4 and {r['channel'] for r in offsets}==set(range(4)),'STOP_OFFSET_SCOPE')
    for r in a:
        if r['channel']==0: print(f"STEP65A_DBM={r['generator_dbm']} FREQ_HZ={r['frequency_hz']} CHANNEL_AMPLITUDE_SPREAD_DB={r['peak_to_peak_channel_spread_db']:.4f}")
    for r in l:
        print(f"STEP65A_HISTORICAL_LEAKAGE IN={r['driven_input']} VICTIM_CH={r['victim_channel']} OBSERVED_RATIO_DB={r['observed_mean_tone_ratio_db']}")
    for pin in PINS.values(): load(ROOT,pin)
    out=ROOT/('review65a_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f'));out.mkdir()
    payload=dict(classification='DERIVED_UNCALIBRATED_SYSTEM_MATCHING_AND_HISTORICAL_LEAKAGE',sources=PINS,relative_gain=a,historical_leakage=l,offset_comparison=offsets,scientific_signoff=False,publication_authorized=False,raw_csv_recheck_performed=False,limitations=['Report hashes verified; previous raw rechecks relied upon, not repeated.','Relative gain includes splitter/cable/generator differences; no calibrated input voltage.','Historical leakage is observed tone ratio in prior session, not calibrated isolation or current-state crosstalk. No subtraction of noise floor or attribution to ADC.','Sequential ILA records do not establish inter-pair phase matching.'])
    data=json.dumps(payload,indent=2,allow_nan=False).encode();(out/'review.json').write_bytes(data)
    write_csv(out/'relative_gain_matching.csv',a);write_csv(out/'historical_leakage.csv',l);write_csv(out/'offset_comparison.csv',offsets)
    print('STEP65A_REVIEW_DIRECTORY='+str(out));print('STEP65A_REVIEW_SHA256='+digest(data))
    print('STEP65A_48_MATCHING_ROWS_12_HISTORICAL_LEAKAGE_ROWS_PASS')
    print('STEP65A_DERIVED_ENGINEERING_METRICS_READY_NO_SCIENTIFIC_SIGNOFF')
if __name__=='__main__':
    selftest()
    if sys.argv[1:]!=['--self-test']:
        require(len(sys.argv)==1,'STOP_UNKNOWN_ARGUMENT');main()
