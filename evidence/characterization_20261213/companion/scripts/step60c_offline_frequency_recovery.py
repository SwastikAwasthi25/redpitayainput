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

def spectral_test():
    selftest()
    x=[31+3000*math.cos(2*math.pi*163*i/N+.2)+30*math.sin(2*math.pi*326*i/N)+10*math.cos(2*math.pi*8*i/N) for i in range(N)]
    # Exact frequency tests spectral partition independently of search bias.
    m=spectral(x,{'fitted_frequency_nominal_hz':163*FS/N})
    for key,target in [('thd_h2_h10_projected_dbc',-40),('snr_excluding_h2_h10_db',20*math.log10(300)),('sfdr_hann_bin_estimate_db',40),('fit_sinad_db',10*math.log10(3000**2/1000))]:
        require(abs(m[key]-target)<.001,'STOP_SPECTRAL_SYNTHETIC '+key)
    require(abs(m['bin8_244khz_peak_codes']-10)<.001,'STOP_SPECTRAL_BIN8')
    print('STEP60B_SYNTHETIC_HARMONIC_NOISE_SPUR_PARTITION_PASS')

def offbin_test():
    f=5_000_000.0
    y=[round(1200*math.cos(2*math.pi*f*i/FS+.2)+10*math.sin(2*math.pi*8*i/N)+5*math.sin(4*math.pi*f*i/FS)) for i in range(N)]
    m=pilot(y,f); sp=spectral(y,m)
    require(abs(m['fitted_frequency_nominal_hz']-f)<100 and abs(m['peak_codes']-1200)<1 and abs(sp['thd_h2_h10_projected_dbc']-20*math.log10(5/1200))<.5,'STOP_OFFBIN_TEST')
    print('STEP60B_SYNTHETIC_EXACT5MHZ_OFFBIN_PASS')


ROOT=Path(r'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221')
RUNS=[('hw60b_20261212_184451_563','A963DCEB68761E6BF974229434360E306047F7D55971A908757DF60595C3BE06',10_000_000,'Operator confirmed generator was set to 10 MHz, not recorded 1 MHz.'),('hw60b_20261212_184821_515','40F10CAB15A0668D34E619132EB99DE05A7BD10EDDDBBDFB190A2D528DF9D21A',1_000_000,'Requested 1 MHz; actual stimulus not independently confirmed.')]

def inspect_signal(y):
    dc=statistics.mean(y); w=[.5-.5*math.cos(2*math.pi*i/N) for i in range(N)]
    spec=fft_real([(v-dc)*z for v,z in zip(y,w)])
    a=[abs(z)*(1 if k in (0,N//2) else 2)/sum(w) for k,z in enumerate(spec)]
    k=max(range(1,len(a)),key=a.__getitem__)
    return dict(rms_codes=math.sqrt(statistics.mean((v-dc)**2 for v in y)), dominant_bin_hz=k*FS/N,dominant_bin_peak_codes=a[k],tone_1mhz_codes=fit_at(y,1e6*N/FS)[1],tone_5mhz_codes=fit_at(y,5e6*N/FS)[1],tone_10mhz_codes=fit_at(y,10e6*N/FS)[1])

def diagnostic_test():
    for f in (1e6,5e6,10e6):
        y=[round(1200*math.cos(2*math.pi*f*i/FS+.3)+8*math.sin(2*math.pi*8*i/N)+4*math.sin(4*math.pi*f*i/FS)) for i in range(N)]
        d=inspect_signal(y); require(abs(d['dominant_bin_hz']-f)<FS/N and d[f'tone_{int(f/1e6)}mhz_codes']>1190,'STOP_DIAGNOSTIC_TEST')
        m=pilot(y,f); sp=spectral(y,m)
        require(abs(m['fitted_frequency_nominal_hz']-f)<100 and abs(sp['peak_codes']-1200)<1,'STOP_RECOVERY_TEST')
    y=[round(20*math.cos(2*math.pi*8*i/N)) for i in range(N)]
    require(max(inspect_signal(y)[k] for k in ('tone_1mhz_codes','tone_5mhz_codes','tone_10mhz_codes'))<2,'STOP_NO_TONE_TEST')
    print('STEP60C_SYNTHETIC_1_5_10MHZ_AND_NO_TONE_PASS')

def main():
    spectral_test(); offbin_test(); diagnostic_test()
    if '--self-test' in sys.argv: return
    results=[]
    for folder,sha,target,note in RUNS:
        src=ROOT/folder; original=json.loads(verified(src/'dynamic_review.json',sha)); setup=original['setup']
        require(setup['physical_inputs']==['IN1','IN2','IN3','IN4'] and setup['topology']=='QualifiedFourWaySplitter' and setup['generator_set_dbm']==-4 and setup['generator_set_offset_v']==0 and setup['generator_set_frequency_hz']==1000000,'STOP_SETUP')
        captures=original['captures']; names={f'dynamic_ila{ila}_{k:02}.csv' for k in range(1,11) for ila in (1,2)}
        require(len(captures)==20 and {r['file'] for r in captures}==names and {p.name for p in src.glob('dynamic_ila*.csv')}==names,'STOP_CAPTURE_SET')
        rows=[]
        for c in captures:
            ila=c['ila']; require(ila in (1,2) and c['file'].startswith(f'dynamic_ila{ila}_'),'STOP_ILA')
            x=read_capture(verified(src/c['file'],c['sha256']),ila)
            for j,y in enumerate(x):
                d=inspect_signal(y); row=dict(channel=2*(ila-1)+j,file=c['file'],sha256=c['sha256'],minimum=min(y),maximum=max(y),**d)
                # Only recover the operator-reported or intended frequency, never relabel an arbitrary dominant peak.
                try:
                    require(min(y)>-8192 and max(y)<8191,'STOP_RAIL_HIT')
                    require(abs(d['dominant_bin_hz']-target)<=FS/N,'STOP_DOMINANT_NOT_TARGET')
                    m=pilot(y,target); require(100<m['peak_codes']<4500,'STOP_LEVEL_CHECK')
                    row['metrics']=dict(fitted_frequency_nominal_hz=m['fitted_frequency_nominal_hz'],peak_dbfs=m['peak_dbfs'],**spectral(y,m))
                except ValueError as e: row['error']=str(e)
                rows.append(row)
        for c in captures: verified(src/c['file'],c['sha256'])
        verified(src/'dynamic_review.json',sha)
        print('STEP60C_SOURCE='+folder+' 20_CSV_HASH_CONTENT_PASS')
        summaries=[]
        for ch in range(4):
            rr=[r for r in rows if r['channel']==ch]; good=[r['metrics'] for r in rr if 'metrics' in r]
            keys=['rms_codes','dominant_bin_peak_codes','tone_1mhz_codes','tone_5mhz_codes','tone_10mhz_codes']
            means={k:statistics.mean(r[k] for r in rr) for k in keys}
            bins={str(f):sum(r['dominant_bin_hz']==f for r in rr) for f in sorted({r['dominant_bin_hz'] for r in rr})}
            metric_keys=['peak_codes','peak_dbfs','fitted_frequency_nominal_hz','fit_sinad_db','snr_excluding_h2_h10_db','thd_h2_h10_projected_dbc','sfdr_hann_bin_estimate_db','residual_rms_codes','bin8_244khz_peak_codes']
            mm={k:statistics.mean(r[k] for r in good) for k in metric_keys} if good else {}
            print(f'STEP60C_CH={ch} TARGET={target} VALID={len(good)}/10 DOM_BINS={bins} '+' '.join(f'{k.upper()}={v:.3f}' for k,v in means.items()))
            if mm: print(f'STEP60C_METRICS CH={ch} '+' '.join(f'{k.upper()}={v:.4f}' for k,v in mm.items()))
            summaries.append(dict(channel=ch,valid_records=len(good),diagnostic_means=means,dominant_bins=bins,metric_means=mm))
        complete=all(r['valid_records']==10 for r in summaries)
        print(f'STEP60C_TARGET_{target}_'+('RECOVERED_40_RECORDS' if complete else 'DIAGNOSTIC_ONLY'))
        results.append(dict(source=folder,original_review_sha256=sha,original_setup=setup,operator_context=note,target_frequency_hz=target,complete=complete,records=rows,summary=summaries))
    out=ROOT/('review60c_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')); out.mkdir()
    payload=json.dumps(dict(results=results,classification='PRELIMINARY_OFFLINE_DIAGNOSTIC',scientific_signoff=False,limitations=['Nominal 125 MS/s; generator frequency and voltage not independently calibrated.','Cascaded splitter path loss and passband not characterized.','Harmonic projection includes sampled aliases; SFDR is Hann-bin estimate.','Original data and metadata retained; operator correction stored separately in this report.']),indent=2,allow_nan=False).encode()
    (out/'review.json').write_bytes(payload)
    print('STEP60C_REVIEW_DIRECTORY='+str(out)); print('STEP60C_REVIEW_SHA256='+digest(payload)); print('STEP60C_40_CSV_OFFLINE_DIAGNOSTIC_COMPLETE_NO_HARDWARE_ACCESS')
if __name__=='__main__': main()
