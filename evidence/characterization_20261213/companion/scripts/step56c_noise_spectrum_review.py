"""Offline review of Step56B records. Python 3 standard library only."""
import cmath
import csv
import hashlib
import json
import math
from pathlib import Path
from datetime import datetime, timezone
import sys

ROOT = Path(r'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221\hw56b_20261212_155903_845')
REVIEW_HASH = '532B205D0DC547E3DCBAF34512997908E7A161B8C3A5F2913AD990A2A0B668A5'
N = 4096
FS = 125_000_000.0  # nominal, not independently measured here
BASE = 'u_adc_bridge/u_adc_ila/'
SPECS = {1: ((0,1),(3,7,2,6),'12','988CAB086EA150AEA790D0B6E6393671'),
         2: ((2,3),(1,5,0,4),'34','A089B1EF51C85A4EA456C16053509ABB')}
RMS_EXPECTED = [23.5411,31.2013,11.6480,5.9873]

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

def main():
    data=(ROOT/'noise_review.json').read_bytes()
    require(digest(data)==REVIEW_HASH,'STOP_REVIEW_HASH')
    report=json.loads(data.decode('utf-8-sig'))
    records=report['capture_results']
    require(len(records)==40,'STOP_REVIEW_COUNT')
    by_id={(r['ila'],r['record']):r for r in records}
    require(set(by_id)=={(i,k) for i in (1,2) for k in range(1,21)},'STOP_RECORD_INVENTORY')
    require({p.name for p in ROOT.glob('noise_ila*.csv')}=={f'noise_ila{i}_{k:02d}.csv' for i,k in by_id},'STOP_CSV_INVENTORY')
    psds=[[0.0]*(N//2+1) for _ in range(4)]
    variances=[[] for _ in range(4)]
    means=[[] for _ in range(4)]
    for (i,k),r in sorted(by_id.items()):
        name=f'noise_ila{i}_{k:02d}.csv'
        require(r['file']==name and r['uuid']==SPECS[i][3] and r['samples']==N,'STOP_RECORD_IDENTITY')
        data=(ROOT/name).read_bytes()
        require(digest(data)==r['sha256'].upper(),'STOP_CAPTURE_HASH '+name)
        for ch,x in zip(SPECS[i][0],read_capture(data,i)):
            mean,rms2,p=analyze(x)
            variances[ch].append(rms2)
            means[ch].append(mean)
            psds[ch]=[a+b/20 for a,b in zip(psds[ch],p)]
    summaries=[]
    for ch in range(4):
        s=summarize(psds[ch],variances[ch],means[ch])
        require(abs(s['rms_codes']-RMS_EXPECTED[ch])<0.00011,'STOP_RMS_MISMATCH')
        s['channel']=ch
        summaries.append(s)
        print(f"STEP56C_CH={ch} RMS={s['rms_codes']:.4f} FIRST3_BINS_PCT={100*s['first_3_non_dc_bins_fraction']:.2f} BELOW_1MHZ_PCT={100*s['below_1mhz_fraction']:.2f}")
        for j,p in enumerate(s['peaks'],1):
            print(f"STEP56C_PEAK CH={ch} RANK={j} NOMINAL_HZ={p['nominal_frequency_hz']:.2f} FIVE_BIN_POWER_PCT={100*p['five_bin_ac_power_fraction']:.2f}")
    require(digest((ROOT/'noise_review.json').read_bytes())==REVIEW_HASH,'STOP_REVIEW_CHANGED')
    for r in records:
        require(digest((ROOT/r['file']).read_bytes())==r['sha256'].upper(),'STOP_CAPTURE_CHANGED')
    out=ROOT.parent/('review56c_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f'))
    out.mkdir(exist_ok=False)
    payload={'classification':'OFFLINE_ENGINEERING_SPECTRUM_ONLY','input_review_sha256':REVIEW_HASH,'setup':report['setup'],'nominal_sample_rate_hz':FS,'bin_spacing_hz':FS/N,'records_per_channel':20,'window':'periodic Hann','dc_removal':'per record mean','peak_fraction':'non-DC windowed spectral power, five bins','channel_summary':summaries,'calibrated_noise_verified':False,'scientific_signoff':False}
    p=out/'spectrum_review.json'
    p.write_text(json.dumps(payload,indent=2),encoding='utf-8')
    with (out/'averaged_psd.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['nominal_frequency_hz']+[f'ch{i}_codes2_per_hz' for i in range(4)])
        for k in range(N//2+1):w.writerow([k*FS/N]+[psds[i][k] for i in range(4)])
    print('STEP56C_40_CAPTURE_HASH_SCHEMA_CONTENT_AND_RMS_PASS')
    print(f'STEP56C_BIN_SPACING_HZ={FS/N:.6f}')
    print(f'STEP56C_REVIEW_DIRECTORY={out}')
    print(f'STEP56C_REVIEW_SHA256={digest(p.read_bytes())}')
    print('STEP56C_OFFLINE_SPECTRUM_REVIEW_READY')
    print('NO_HARDWARE_CHANGE_NO_PROGRAM_NO_GITHUB_PUSH_NOT_SCIENTIFIC_SIGNOFF')

def selftest():
    x=[12+100*math.sin(2*math.pi*137*i/N) for i in range(N)]
    mean,v,p=analyze(x)
    require(abs(mean-12)<1e-8 and abs(v-5000)<1e-7,'SELFTEST_RMS')
    s=summarize(p,[v],[mean])
    require(s['peaks'][0]['bin']==137 and s['peaks'][0]['five_bin_ac_power_fraction']>0.999999,'SELFTEST_PEAK')
    print('STEP56C_SYNTHETIC_FFT_RMS_PARSEVAL_PASS')

if __name__=='__main__':
    try:
        selftest()
        if sys.argv[1:]==['--self-test']:sys.exit(0)
        require(not sys.argv[1:],'STOP_UNEXPECTED_ARGUMENT')
        main()
    except Exception as e:
        print(f'STOP_STEP56C: {e}',file=sys.stderr)
        sys.exit(1)
