"""Step64A: pinned before/after terminated noise and offset review. Standard library only."""
import cmath
import csv
import hashlib
import json
import math
from pathlib import Path
from datetime import datetime, timezone
import sys

OLD_ROOT = Path(r'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221\hw56b_20261212_155903_845')
OLD_HASH = '532B205D0DC547E3DCBAF34512997908E7A161B8C3A5F2913AD990A2A0B668A5'
N = 4096
FS = 125_000_000.0  # nominal, not independently measured here
BASE = 'u_adc_bridge/u_adc_ila/'
SPECS = {1: ((0,1),(3,7,2,6),'12','988CAB086EA150AEA790D0B6E6393671'),
         2: ((2,3),(1,5,0,4),'34','A089B1EF51C85A4EA456C16053509ABB')}
OLD_RMS = [23.5411,31.2013,11.6480,5.9873]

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

WINDOW = [0.5-0.5*math.cos(2*math.pi*i/N) for i in range(N)]
W2 = sum(w*w for w in WINDOW)

def analyze(x):
    mean = sum(x)/N
    y = [v-mean for v in x]
    rms2 = sum(v*v for v in y)/N
    weighted = [v*w for v,w in zip(y,WINDOW)]
    a = fft_real(weighted)
    # One-sided PSD, codes^2/Hz, periodic Hann. DC excluded in later fractions.
    psd = [abs(v)**2/(FS*W2)*(1 if k in (0,N//2) else 2) for k,v in enumerate(a)]
    expected = sum(v*v for v in weighted)/W2
    require(math.isclose(sum(psd)*FS/N,expected,rel_tol=1e-9,abs_tol=1e-10),'STOP_PARSEVAL')
    return mean,rms2,psd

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

def summarize(psd, rms2, means):
    df = FS/N
    total = sum(psd[1:]) * df
    require(total>0,'STOP_ZERO_AC_POWER')
    peaks = []
    candidates = sorted(range(1,len(psd)),key=lambda k:psd[k],reverse=True)
    for k in candidates:
        if any(abs(k-p['bin'])<=4 for p in peaks):
            continue
        lo,hi=max(1,k-2),min(len(psd),k+3)
        peaks.append({'bin':k,'nominal_frequency_hz':k*df,'five_bin_ac_power_fraction':sum(psd[lo:hi])*df/total})
        if len(peaks)==5:
            break
    return {'rms_codes':math.sqrt(sum(rms2)/len(rms2)), 'mean_dc_codes':sum(means)/len(means),
            'non_dc_windowed_power_codes2':total,'first_3_non_dc_bins_fraction':sum(psd[1:4])*df/total,
            'below_1mhz_fraction':sum(psd[k] for k in range(1,len(psd)) if k*df<1e6)*df/total,
            'peaks':peaks}


NEW_ROOT = OLD_ROOT.parent / 'hw56b_20261213_130025_630'
NEW_HASH = '2E98D70E20BDA3D0C8BB6CF49E68FEF35222D3351C89F636EBBC98100C496F76'
NEW_RMS = [5.9779,6.0828,6.6490,6.5171]
NEW_DC = [46.3677,10.5725,44.6924,48.9199]
NOTE = 'Step64 post-restoration low-noise session, all four inputs 50 ohm terminated, generator physically disconnected, no PL reprogramming'

def close(a,b,tol=1e-7):
    require(math.isclose(a,b,rel_tol=1e-9,abs_tol=tol),'STOP_METRIC_MISMATCH')

def check_record_metrics(x,m,ch):
    mean=sum(x)/N
    var=sum((v-mean)**2 for v in x)/N
    require(m['channel']==ch and m['mapping_errors']==0 and m['min']==min(x) and m['max']==max(x),'STOP_RECORD_METRIC_IDENTITY')
    close(mean,m['mean_codes']);close(math.sqrt(var),m['population_std_codes'])
    return mean,var

def review(root,pin,rms_expected,session):
    data=(root/'noise_review.json').read_bytes()
    require(digest(data)==pin,'STOP_REVIEW_HASH '+session)
    report=json.loads(data.decode('utf-8-sig'))
    setup=report['setup']
    require(setup['all_four_50ohm_operator_confirmed'] is True and setup['generator_disconnected_operator_confirmed'] is True and setup['release']=='corrected_202','STOP_SETUP')
    if session=='current': require(setup['operator_note']==NOTE,'STOP_CURRENT_NOTE')
    require(report['total_channel_samples']==327680,'STOP_SAMPLE_TOTAL')
    records=report['capture_results'];by_id={(r['ila'],r['record']):r for r in records}
    require(len(records)==40 and set(by_id)=={(i,k) for i in (1,2) for k in range(1,21)},'STOP_RECORD_INVENTORY')
    require({p.name for p in root.glob('noise_ila*.csv')}=={f'noise_ila{i}_{k:02d}.csv' for i,k in by_id},'STOP_CSV_INVENTORY')
    psds=[[0.0]*(N//2+1) for _ in range(4)];variances=[[] for _ in range(4)];means=[[] for _ in range(4)]
    for (i,k),r in sorted(by_id.items()):
        name=f'noise_ila{i}_{k:02d}.csv'
        require(r['file']==name and r['uuid']==SPECS[i][3] and r['samples']==N and r['counter_errors']==0 and r['status_errors']==0,'STOP_RECORD_IDENTITY')
        data=(root/name).read_bytes(); require(digest(data)==r['sha256'].upper(),'STOP_CAPTURE_HASH '+name)
        decoded=read_capture(data,i)
        rawrows=list(csv.reader(data.decode('utf-8-sig').splitlines()))
        require(int(rawrows[2][7],16)==r['first_counter'] and int(rawrows[-1][7],16)==r['last_counter'],'STOP_COUNTER_ENDPOINTS')
        metrics={m['channel']:m for m in r['channels']}
        require(len(r['channels'])==2 and set(metrics)==set(SPECS[i][0]),'STOP_METRIC_INVENTORY')
        for ch,x in zip(SPECS[i][0],decoded):
            check_record_metrics(x,metrics[ch],ch)
            mean,var,p=analyze(x);variances[ch].append(var);means[ch].append(mean)
            psds[ch]=[a+b/20 for a,b in zip(psds[ch],p)]
    stored={m['channel']:m for m in report['channel_summary']}
    require(len(report['channel_summary'])==4 and set(stored)==set(range(4)),'STOP_SUMMARY_INVENTORY')
    summaries=[]
    for ch in range(4):
        s=summarize(psds[ch],variances[ch],means[ch]); m=stored[ch]
        sd=[math.sqrt(v) for v in variances[ch]]
        require(m['records']==20 and m['samples']==81920,'STOP_SUMMARY_COUNT')
        for key,val in [('within_record_rms_codes',s['rms_codes']),('mean_dc_codes',s['mean_dc_codes']),('min_record_std_codes',min(sd)),('max_record_std_codes',max(sd)),('min_record_mean_codes',min(means[ch])),('max_record_mean_codes',max(means[ch]))]:close(m[key],val)
        require(abs(s['rms_codes']-rms_expected[ch])<0.00011,'STOP_RMS_CONSOLE_MISMATCH')
        if session=='current':require(abs(s['mean_dc_codes']-NEW_DC[ch])<0.00011,'STOP_DC_CONSOLE_MISMATCH')
        s.update(channel=ch,dc_min_codes=min(means[ch]),dc_max_codes=max(means[ch]),dc_between_record_std_codes=math.sqrt(sum((v-s['mean_dc_codes'])**2 for v in means[ch])/20),bin8_five_bin_power_codes2=sum(psds[ch][6:11])*FS/N)
        s['bin8_five_bin_fraction']=s['bin8_five_bin_power_codes2']/s['non_dc_windowed_power_codes2']
        summaries.append(s)
    print(f'STEP64A_{session.upper()}_40_CSV_80_CHANNEL_RECHECK_PASS',flush=True)
    return {'setup':setup,'review_sha256':pin,'channel_summary':summaries},psds,records

def rehash(root,pin,records):
    require(digest((root/'noise_review.json').read_bytes())==pin,'STOP_REVIEW_CHANGED')
    for r in records:require(digest((root/r['file']).read_bytes())==r['sha256'].upper(),'STOP_CAPTURE_CHANGED')

def main():
    print('STEP64A_OFFLINE_ONLY_NO_HARDWARE_ACCESS',flush=True)
    old,op,orec=review(OLD_ROOT,OLD_HASH,OLD_RMS,'previous')
    new,np,nrec=review(NEW_ROOT,NEW_HASH,NEW_RMS,'current')
    comparison=[]
    for a,b in zip(old['channel_summary'],new['channel_summary']):
        row={'channel':a['channel'],'old_rms_codes':a['rms_codes'],'new_rms_codes':b['rms_codes'],'rms_reduction_percent':100*(1-b['rms_codes']/a['rms_codes']),'old_dc_codes':a['mean_dc_codes'],'new_dc_codes':b['mean_dc_codes'],'new_dc_min_codes':b['dc_min_codes'],'new_dc_max_codes':b['dc_max_codes'],'old_bin8_band_power_codes2':a['bin8_five_bin_power_codes2'],'new_bin8_band_power_codes2':b['bin8_five_bin_power_codes2'],'old_bin8_band_fraction':a['bin8_five_bin_fraction'],'new_bin8_band_fraction':b['bin8_five_bin_fraction']}
        comparison.append(row)
        print(f"STEP64A_CH={row['channel']} OLD_RMS={a['rms_codes']:.4f} NEW_RMS={b['rms_codes']:.4f} DC={b['mean_dc_codes']:.4f} OLD_BIN8_BAND_POWER={a['bin8_five_bin_power_codes2']:.6f} NEW_BIN8_BAND_POWER={b['bin8_five_bin_power_codes2']:.6f} NEW_PEAK_HZ={b['peaks'][0]['nominal_frequency_hz']:.2f}")
    rehash(OLD_ROOT,OLD_HASH,orec);rehash(NEW_ROOT,NEW_HASH,nrec)
    out=NEW_ROOT.parent/('review64a_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f'));out.mkdir(exist_ok=False)
    payload={'classification':'TERMINATED_INPUT_ENGINEERING_COMPARISON','previous':old,'current':new,'comparison':comparison,'nominal_sample_rate_hz':FS,'fft_window':'periodic Hann','bin_spacing_hz':FS/N,'bin8_band_bins':[6,7,8,9,10],'bin8_band_note':'integrated windowed PSD; includes local broadband noise, not isolated spur amplitude','hardware_setup_independently_verified':False,'calibrated_voltage_offset_verified':False,'root_cause_established':False,'scientific_signoff':False,'publication_authorized':False}
    p=out/'review.json';p.write_text(json.dumps(payload,indent=2,allow_nan=False),encoding='utf-8')
    with (out/'noise_offset_comparison.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(comparison[0]));w.writeheader();w.writerows(comparison)
    with (out/'averaged_psd.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['nominal_frequency_hz']+[f'{session}_ch{ch}_codes2_per_hz' for session in ('previous','current') for ch in range(4)])
        for k in range(N//2+1):w.writerow([k*FS/N]+[a[ch][k] for a in (op,np) for ch in range(4)])
    print('STEP64A_REVIEW_DIRECTORY='+str(out));print('STEP64A_REVIEW_SHA256='+digest(p.read_bytes()))
    print('STEP64A_80_CSV_160_CHANNEL_RECHECK_PASS')
    print('STEP64A_TERMINATED_NOISE_OFFSET_COMPARISON_READY_NO_SCIENTIFIC_SIGNOFF')

def selftest():
    x=[12+100*math.sin(2*math.pi*8*i/N) for i in range(N)]
    mean,v,p=analyze(x);close(mean,12);close(v,5000)
    s=summarize(p,[v],[mean]);require(s['peaks'][0]['bin']==8 and s['peaks'][0]['five_bin_ac_power_fraction']>0.999999,'SELFTEST_PEAK')
    y=[int(round(t)) for t in x];m={'channel':0,'mapping_errors':0,'min':min(y),'max':max(y),'mean_codes':sum(y)/N,'population_std_codes':math.sqrt(sum((t-sum(y)/N)**2 for t in y)/N)}
    check_record_metrics(y,m,0);m['mean_codes']+=1
    try:check_record_metrics(y,m,0)
    except ValueError:pass
    else:raise ValueError('SELFTEST_TAMPER_NOT_REJECTED')
    print('STEP64A_SYNTHETIC_FFT_RMS_AND_METRIC_TAMPER_REJECTION_PASS')

if __name__=='__main__':
    try:
        selftest()
        if sys.argv[1:]==['--self-test']:sys.exit(0)
        require(not sys.argv[1:],'STOP_UNEXPECTED_ARGUMENT');main()
    except Exception as e:
        print(f'STOP_STEP64A: {e}',file=sys.stderr);sys.exit(1)
