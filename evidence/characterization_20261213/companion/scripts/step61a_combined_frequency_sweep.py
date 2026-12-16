"""Step60C: read-only diagnosis and conditional recovery of two saved four-channel runs."""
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
    # Frequency search around the known 163-cycle nominal stimulus.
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
    print('STEP60B_SYNTHETIC_SINE_FIT_PASS')

def verified(path, sha):
    data=path.read_bytes(); require(digest(data)==sha.upper(),f'STOP_HASH {path}'); return data



def spectral(y, m):
    # Fit fundamental at already estimated frequency; partition residual with
    # orthonormalized harmonic basis (orders 2..10, after DC and fundamental).
    b=m['fitted_frequency_nominal_hz']*N/FS
    mse, amp, dc, residual=fit_at(y,b)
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
        harmonics.append(dict(order=h,nominal_hz=h*b*FS/N,projected_power_codes2=energy/N))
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

ROOT=Path(r'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221')
RUNS=[
(1000000,'hw60b_20261212_185625_999','E016282F7203724AD38C8E920E611D80EA03117A009B7E7E601A572484315C5B'),
(5000000,'hw60b_20261212_184120_251','E1BB20EEE4642B4E658E49B98E82C560E7BC47EDF26961C5512994F3DA428B08'),
(10000000,'hw60b_20261212_184451_563','A963DCEB68761E6BF974229434360E306047F7D55971A908757DF60595C3BE06'),
(20000000,'hw60d_20261212_190101_516','40628794A64BD95AE82F90B5F5C89F1013F55065EF543760E1123E2965EC58C0'),
(30000000,'hw60d_20261212_190335_907','15E1589B4FC9A27C398842C2BAC1D66EAA66C05411035BB93D0D962FF2CB5D00'),
(60000000,'hw60d_20261212_190613_747','B8145D8DB739E5CE75D0410D4EC5C8FADE806A60673588A3BA43CAE868581E84')]
RECOVERY=('review60c_20261212_132237_333285/review.json','B91679692C41ECB656E97193B0F139EDE8AD5868F8B898D79C09A60403B7EC91')
EXCLUDED=('hw60b_20261212_184821_515','40F10CAB15A0668D34E619132EB99DE05A7BD10EDDDBBDFB190A2D528DF9D21A')
CORRECTION=('hw60d_20261212_190613_747/prior_frequency_metadata_correction.json','4EB8BEBD5976840D45B66E95D737935FAB2EBCFC5BC6CE65E9F160392366B360')
KEYS=['peak_codes','peak_dbfs','fit_sinad_db','snr_excluding_h2_h10_db','thd_h2_h10_projected_dbc','sfdr_hann_bin_estimate_db','residual_rms_codes','bin8_244khz_peak_codes','fitted_frequency_nominal_hz']

def load(path,sha): return json.loads(verified(path,sha))

def setup_check(report,f):
    s=report['setup']
    require(s['physical_inputs']==['IN1','IN2','IN3','IN4'] and s['topology']=='QualifiedFourWaySplitter' and s['generator_set_dbm']==-4 and s['generator_set_offset_v']==0 and s['generator_set_frequency_hz']==f and s['scope_connected'] is False and s['safe_input_and_termination_operator_confirmed'] is True,'STOP_SETUP')
    require(report['sample_rate_nominal_hz']==FS and report['scientific_signoff'] is False,'STOP_CLASSIFICATION')

def capture_set(src,report):
    names={f'dynamic_ila{i}_{k:02}.csv' for i in (1,2) for k in range(1,11)}
    caps=report['captures']; require(len(caps)==20 and {r['file'] for r in caps}==names and {p.name for p in src.glob('dynamic_ila*.csv')}==names,'STOP_CAPTURE_SET')
    result={}
    for c in caps:
        name=c['file']; ila=c['ila']; require(ila in (1,2) and name.startswith(f'dynamic_ila{ila}_'),'STOP_ILA')
        data=verified(src/name,c['sha256']); x=read_capture(data,ila)
        for j,y in enumerate(x): result[(name,2*(ila-1)+j)]=(c['sha256'],y)
    return result

def compare_metrics(y,m,f):
    require(all(math.isfinite(m[k]) for k in KEYS),'STOP_NONFINITE')
    require(min(y)>-8192 and max(y)<8191 and abs(m['fitted_frequency_nominal_hz']-f)<FS/N/2,'STOP_SIGNAL_GUARD')
    b=m['fitted_frequency_nominal_hz']*N/FS
    mse,amp,_,_=fit_at(y,b)
    require(100<amp<4500 and mse>0,'STOP_SIGNAL_LEVEL')
    # Independently recompute spectral partition at the stored fit frequency,
    # not an independent frequency search. Raw data identity is separately pinned.
    actual=spectral(y,{'fitted_frequency_nominal_hz':m['fitted_frequency_nominal_hz']})
    actual['peak_dbfs']=20*math.log10(amp/8192)
    for k in KEYS:
        if k=='fitted_frequency_nominal_hz': continue
        require(math.isclose(actual[k],m[k],rel_tol=1e-8,abs_tol=1e-6),'STOP_METRIC_MISMATCH '+k)
    return {k:m[k] for k in KEYS}

def summarize(rows):
    out=[]
    for ch in range(4):
        rr=[r for r in rows if r['channel']==ch]; require(len(rr)==10,'STOP_CHANNEL_RECORD_COUNT')
        out.append(dict(channel=ch,records=10,**{k:statistics.mean(r[k] for r in rr) for k in KEYS},peak_codes_min=min(r['peak_codes'] for r in rr),peak_codes_max=max(r['peak_codes'] for r in rr)))
    return out

def self_test61():
    f=20e6
    y=[round(1200*math.cos(2*math.pi*f*i/FS+.2)+12*math.cos(2*math.pi*4*f*i/FS+.4)+8*math.sin(2*math.pi*8*i/N)) for i in range(N)]
    m=pilot(y,f); r=dict(fitted_frequency_nominal_hz=m['fitted_frequency_nominal_hz'],peak_dbfs=m['peak_dbfs'],**spectral(y,m))
    compare_metrics(y,r,f)
    bad=dict(r,fit_sinad_db=r['fit_sinad_db']+1)
    try: compare_metrics(y,bad,f)
    except ValueError as e: require('STOP_METRIC_MISMATCH' in str(e),'STOP_SELFTEST_WRONG_ERROR')
    else: raise ValueError('STOP_SELFTEST_UNDETECTED_METRIC_CHANGE')
    require(all(len(h)==64 and all(c in '0123456789ABCDEF' for c in h) for _,_,h in RUNS),'STOP_PIN_FORMAT')
    print('STEP61A_SYNTHETIC_SPECTRAL_RECHECK_AND_TAMPER_REJECTION_PASS')

def main():
    self_test61()
    if '--self-test' in sys.argv: return
    print('STEP61A_OFFLINE_COMBINED_SWEEP_REVIEW NO_HARDWARE_ACCESS')
    recovery=load(ROOT/RECOVERY[0],RECOVERY[1]); verified(ROOT/CORRECTION[0],CORRECTION[1])
    good=[r for r in recovery['results'] if r['target_frequency_hz']==10000000 and r['complete'] is True]
    require(len(good)==1,'STOP_RECOVERY_SCOPE'); good=good[0]
    exc=load(ROOT/EXCLUDED[0]/'dynamic_review.json',EXCLUDED[1]); setup_check(exc,1000000)
    excluded=capture_set(ROOT/EXCLUDED[0],exc); require(len(excluded)==40,'STOP_EXCLUDED_SCOPE')
    del excluded
    print('STEP61A_1GHZ_DIAGNOSTIC_20_CSV_IDENTITIES_PASS_EXCLUDED_FROM_SWEEP')
    summaries=[]; sources=[]; allrows=[]
    for f,folder,sha in RUNS:
        src=ROOT/folder; report=load(src/'dynamic_review.json',sha); setup_check(report,1000000 if f==10000000 else f)
        caps=capture_set(src,report)
        if f==10000000:
            require(good['source']==folder and good['original_review_sha256']==sha and good['original_setup']==report['setup'],'STOP_RECOVERY_IDENTITY')
            rr=good['records']; require(all('metrics' in r and 'error' not in r for r in rr),'STOP_RECOVERY_INCOMPLETE')
        else:
            require(not report['errors'],'STOP_PRIOR_ERRORS'); rr=report['records']
        require(len(rr)==40 and {(r['file'],r['channel']) for r in rr}==set(caps),'STOP_RECORD_SET')
        rows=[]
        for r in rr:
            sha0,y=caps[(r['file'],r['channel'])]; require(r['sha256']==sha0 and r['minimum']==min(y) and r['maximum']==max(y),'STOP_RECORD_IDENTITY')
            mm=compare_metrics(y,r['metrics'] if f==10000000 else r,f)
            rows.append(dict(frequency_hz=f,channel=r['channel'],file=r['file'],sha256=sha0,**mm))
        for c in report['captures']: verified(src/c['file'],c['sha256'])
        verified(src/'dynamic_review.json',sha)
        summaries.append(dict(frequency_hz=f,channels=summarize(rows)))
        sources.append(dict(folder=folder,review_sha256=sha,captures=report['captures'],recovered=f==10000000))
        allrows.extend(rows); print(f'STEP61A_FREQ_HZ={f} 20_CSV_40_CHANNEL_SPECTRAL_RECHECK_PASS',flush=True)
    base=summaries[0]['channels']
    for s in summaries:
        for r in s['channels']:
            b=base[r['channel']]; r['relative_amplitude_db_vs_1mhz']=20*math.log10(r['peak_codes']/b['peak_codes'])
            r['uncorrected_enob_indicator_bits']=(r['fit_sinad_db']-1.76)/6.02
            print(f'STEP61A_FREQ={s["frequency_hz"]} CH={r["channel"]} RESPONSE_DB={r["relative_amplitude_db_vs_1mhz"]:.4f} SINAD_DB={r["fit_sinad_db"]:.4f} THD_DBC={r["thd_h2_h10_projected_dbc"]:.4f}')
    verified(ROOT/RECOVERY[0],RECOVERY[1]); verified(ROOT/CORRECTION[0],CORRECTION[1])
    require(len(allrows)==240,'STOP_TOTAL')
    out=ROOT/('review61a_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')); out.mkdir()
    payload=dict(classification='PRELIMINARY_UNCALIBRATED_SYSTEM_FREQUENCY_SWEEP',scientific_signoff=False,publication_authorized=False,source_topology='operator reported three cascaded two-way splitters; per-port response not calibrated',sources=sources,recovery=RECOVERY,excluded_1ghz_run=EXCLUDED,metadata_correction=CORRECTION,summary=summaries,records=allrows,limitations=['Single nominal generator power; source voltage, purity and splitter/cable loss not calibrated.','System amplitude response is not ADC-only bandwidth.','Spectral recheck at stored fitted frequency; no independent frequency search.','SNR excludes H2-H10 sampled aliases; SFDR is Hann bin estimate; ENOB not full-scale.','ILA pairs not simultaneous across pairs.'])
    data=json.dumps(payload,indent=2,allow_nan=False).encode(); (out/'review.json').write_bytes(data)
    with (out/'frequency_summary.csv').open('w',newline='',encoding='utf-8') as h:
        flat=[dict(frequency_hz=s['frequency_hz'],**r) for s in summaries for r in s['channels']]; w=csv.DictWriter(h,fieldnames=list(flat[0]));w.writeheader();w.writerows(flat)
    print('STEP61A_REVIEW_DIRECTORY='+str(out)); print('STEP61A_REVIEW_SHA256='+digest(data))
    print('STEP61A_120_CSV_240_CHANNEL_SPECTRAL_RECHECK_PASS')
    print('STEP61A_PRELIMINARY_FREQUENCY_SWEEP_COMPLETE_NO_SCIENTIFIC_SIGNOFF')
if __name__=='__main__': main()
