"""Step63A: offline, hash-pinned, two-level post-restoration sweep review.
No hardware access, writes only a new review directory, no publication.
"""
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

KEYS=['peak_codes','peak_dbfs','fit_sinad_db','snr_excluding_h2_h10_db','thd_h2_h10_projected_dbc','sfdr_hann_bin_estimate_db','residual_rms_codes','bin8_244khz_peak_codes','fitted_frequency_nominal_hz']

def load(path,sha): return json.loads(verified(path,sha))

def setup_check(report,f,dbm):
    s=report['setup']
    require(s['physical_inputs']==['IN1','IN2','IN3','IN4'] and s['topology']=='QualifiedFourWaySplitter' and s['generator_set_dbm']==dbm and s['generator_set_offset_v']==0 and s['generator_set_frequency_hz']==f and s['scope_connected'] is False and s['safe_input_and_termination_operator_confirmed'] is True,'STOP_SETUP')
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


ROOT=Path(r'D:\a1c3_20261209_065018_1414321\sweep01\pipeline_20261212_111910_221')
BASELINE=('review61a_20261212_134232_365683/review.json','7594258CACCD531765ACBABC919A1B5362B5580BCB5A3F2B4E7DA636D93B9702')
RUNS=[
(-10,1000000,'hw62a_20261213_120159_936','77DB6A5C8D2A65C45A847183E775D33899ECC0398700B41485D0537AD29F37DB'),
(-10,5000000,'hw62a_20261213_120923_141','37190C8E317E52877EFCFF839DCF7E2D108359A5C56B4C5E1234082722C39598'),
(-10,10000000,'hw62a_20261213_121215_604','F2852054C742BEC95273C53DD50A6D1CE7025C295C487CB9C4FE54E374B07896'),
(-10,20000000,'hw62a_20261213_121546_833','A67B31DD90D5730EAC6A936B619F68DB2A5176BB8E413F7ED9171201EA9EA69A'),
(-10,30000000,'hw62a_20261213_121855_193','411AA96E0C416BA893556BE45FCE01D57E09EEE55886075F91F0E7FB24F43BB3'),
(-10,60000000,'hw62a_20261213_122231_975','189866AFE465673B295ACD0262E36481C8CEE7D95DDEAFFCF088FBBF70999399'),
(-4,1000000,'hw60b_20261213_120616_387','6967A37FA3C03CC1BFBA04BDBEB93E6D7CBFDA1E9BD70DC6114F7084D5D10773'),
(-4,5000000,'hw62c_20261213_124259_986','EBEF8DBAD2C6D3920CFA1DFB00EB733D9B016A0E400067969FFB5EF5E65F8C40'),
(-4,10000000,'hw62c_20261213_123810_213','33E64FB5B8808B451EF6F3CD6E99F4062C5581C9BE16C9587E32AD60A23056AB'),
(-4,20000000,'hw60d_20261213_123338_644','33D9A9E4971D57FA70ECFEC2AB5FECC7C61BE1531A87271991E54D7296BD14AF'),
(-4,30000000,'hw60d_20261213_123048_465','C571B0A523322B84AB34BA39A4C3EAB02C8F0BA21C4C56CC27525B0816ACC9A3'),
(-4,60000000,'hw60d_20261213_122611_767','CF0713722B79744D37E93D19F746713AEF82E2231FA7F3168075D027DE865829')]
FREQS=(1000000,5000000,10000000,20000000,30000000,60000000)

# The first post-restore run used the original generic setup note. Its
# session membership is based on the supplied Step55B/Step62A log chronology,
# not on an added or edited note. All original review and CSV hashes remain pinned.
FIRST_RUN=(-10,1000000,'hw62a_20261213_120159_936','77DB6A5C8D2A65C45A847183E775D33899ECC0398700B41485D0537AD29F37DB')
FIRST_NOTE='Cascaded splitters, all four inputs, 1 MHz, -10 dBm, no scope'

def check_session_note(dbm,f,folder,sha,note):
    require(isinstance(note,str),'STOP_POST_RESTORE_NOTE_TYPE')
    if (dbm,f,folder,sha)==FIRST_RUN:
        require(note==FIRST_NOTE,'STOP_FIRST_RUN_ORIGINAL_NOTE')
        return 'PINNED_FIRST_RUN_ORIGINAL_NOTE'
    require('restoration' in note.lower(),'STOP_POST_RESTORE_NOTE')
    return 'POST_RESTORATION_OPERATOR_NOTE'

def test_note_guard():
    require(FIRST_RUN in RUNS,'STOP_FIRST_RUN_PIN')
    require(check_session_note(*FIRST_RUN,FIRST_NOTE)=='PINNED_FIRST_RUN_ORIGINAL_NOTE','STOP_FIRST_NOTE_TEST')
    other=RUNS[1]
    require(check_session_note(*other,'Post-restoration low-noise session')=='POST_RESTORATION_OPERATOR_NOTE','STOP_OTHER_NOTE_TEST')
    for run,note,expected in [(FIRST_RUN,FIRST_NOTE+' changed','STOP_FIRST_RUN_ORIGINAL_NOTE'),(other,FIRST_NOTE,'STOP_POST_RESTORE_NOTE'),((*FIRST_RUN[:3],'0'*64),FIRST_NOTE,'STOP_POST_RESTORE_NOTE')]:
        try: check_session_note(*run,note)
        except ValueError as e: require(str(e)==expected,'STOP_NOTE_SELFTEST_WRONG_ERROR')
        else: raise ValueError('STOP_NOTE_SELFTEST_UNDETECTED_CHANGE')
    print('STEP63A_FIX1_SCOPED_NOTE_GUARD_SELFTEST_PASS',flush=True)

def self_test():
    test_note_guard()
    require({(d,f) for d,f,_,_ in RUNS}=={(d,f) for d in (-10,-4) for f in FREQS} and len(RUNS)==12,'STOP_MATRIX')
    require(len({folder for _,_,folder,_ in RUNS})==12 and all(len(h)==64 and all(c in '0123456789ABCDEF' for c in h) for *_,h in RUNS),'STOP_PINS')
    for f in FREQS:
        y=[round(550*math.cos(2*math.pi*f*i/FS+.2)+5*math.cos(2*math.pi*2*f*i/FS+.4)+7*math.sin(2*math.pi*8*i/N)) for i in range(N)]
        b=f*N/FS; mse,amp,dc,res=fit_at(y,b)
        m=dict(fitted_frequency_nominal_hz=f,peak_dbfs=20*math.log10(amp/8192),**spectral(y,{'fitted_frequency_nominal_hz':f}))
        compare_metrics(y,m,f)
        bad=dict(m,fit_sinad_db=m['fit_sinad_db']+1)
        try: compare_metrics(y,bad,f)
        except ValueError as e: require('STOP_METRIC_MISMATCH' in str(e),'STOP_SELFTEST_WRONG_ERROR')
        else: raise ValueError('STOP_SELFTEST_UNDETECTED_METRIC_CHANGE')
    print('STEP63A_SYNTHETIC_SIX_FREQUENCY_RECHECK_AND_TAMPER_REJECTION_PASS',flush=True)

def check_summary(report, summaries):
    original={r['channel']:r for r in report['summary']}
    require(len(report['summary'])==4 and set(original)==set(range(4)),'STOP_SUMMARY_SET')
    for row in summaries:
        r=original[row['channel']]; require(r['valid_records']==10,'STOP_SUMMARY_COUNT')
        for k in KEYS:
            require(math.isclose(r['metrics'][k]['mean'],row[k],rel_tol=1e-10,abs_tol=1e-8),'STOP_SUMMARY_MISMATCH '+k)

def write_csv(path, rows):
    with path.open('x',newline='',encoding='utf-8') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    self_test()
    if '--self-test' in sys.argv: return
    require(len(sys.argv)==1,'STOP_UNKNOWN_ARGUMENT')
    print('STEP63A_OFFLINE_ONLY_NO_HARDWARE_ACCESS',flush=True)
    old=load(ROOT/BASELINE[0],BASELINE[1]); require(old['classification']=='PRELIMINARY_UNCALIBRATED_SYSTEM_FREQUENCY_SWEEP' and old['scientific_signoff'] is False and len(old['records'])==240 and len(old['sources'])==6,'STOP_BASELINE_SCOPE')
    oldindex={(s['frequency_hz'],r['channel']):r for s in old['summary'] for r in s['channels']}
    require(len(oldindex)==24 and set(oldindex)=={(f,ch) for f in FREQS for ch in range(4)},'STOP_BASELINE_SUMMARY')
    # Baseline raw identities, including the correctly recovered 10 MHz source;
    # no new spectral reanalysis of baseline (Step61A already did that).
    for src in old['sources']:
        d=ROOT/src['folder']; r=load(d/'dynamic_review.json',src['review_sha256']); require(r['captures']==src['captures'],'STOP_BASELINE_CAPTURE_IDENTITY')
        require(len(capture_set(d,r))==40,'STOP_BASELINE_RAW')
    print('STEP63A_PRIOR_120_CSV_IDENTITIES_PASS_BASELINE_SEPARATE',flush=True)
    summaries=[]; sources=[]; allrows=[]
    for dbm,f,folder,sha in RUNS:
        src=ROOT/folder; report=load(src/'dynamic_review.json',sha); setup_check(report,f,dbm)
        require(report['publication_authorized'] is False and report['setup']['release']=='corrected_202' and not report['errors'],'STOP_RUN_SCOPE')
        note_basis=check_session_note(dbm,f,folder,sha,report['setup']['operator_note'])
        if note_basis=='PINNED_FIRST_RUN_ORIGINAL_NOTE':
            print('STEP63A_FIX1_FIRST_RUN_ORIGINAL_NOTE_PASS',flush=True)
        caps=capture_set(src,report); rr=report['records']
        require(len(rr)==40 and {(r['file'],r['channel']) for r in rr}==set(caps),'STOP_RECORD_SET')
        rows=[]
        for r in rr:
            sha0,y=caps[(r['file'],r['channel'])]; require(r['sha256']==sha0 and r['minimum']==min(y) and r['maximum']==max(y),'STOP_RECORD_IDENTITY')
            mm=compare_metrics(y,r,f)
            rows.append(dict(generator_dbm=dbm,frequency_hz=f,channel=r['channel'],file=r['file'],sha256=sha0,**mm))
        for c in report['captures']: verified(src/c['file'],c['sha256'])
        verified(src/'dynamic_review.json',sha)
        summary=summarize(rows); check_summary(report,summary)
        summaries.extend(dict(generator_dbm=dbm,frequency_hz=f,**r) for r in summary)
        sources.append(dict(generator_dbm=dbm,frequency_hz=f,folder=folder,review_sha256=sha,captures=report['captures'],setup=report['setup'],session_note_basis=note_basis))
        allrows.extend(rows)
        print(f'STEP63A_DBM={dbm} FREQ_HZ={f} 20_CSV_40_CHANNEL_SPECTRAL_RECHECK_PASS',flush=True)
    idx={(r['generator_dbm'],r['frequency_hz'],r['channel']):r for r in summaries}
    require(len(idx)==48 and len(allrows)==480 and sum(len(s['captures']) for s in sources)==240,'STOP_TOTAL')
    comparisons=[]
    for r in summaries:
        b=idx[r['generator_dbm'],1000000,r['channel']]
        r['relative_amplitude_db_vs_1mhz']=20*math.log10(r['peak_codes']/b['peak_codes'])
        r['uncorrected_enob_indicator_bits']=(r['fit_sinad_db']-1.76)/6.02
    for f in FREQS:
        for ch in range(4):
            lo=idx[-10,f,ch]; hi=idx[-4,f,ch]; o=oldindex[f,ch]
            ratio=20*math.log10(hi['peak_codes']/lo['peak_codes'])
            row=dict(frequency_hz=f,channel=ch,level_response_db=ratio,level_response_minus_nominal_6db=ratio-6,level_sinad_change_db=hi['fit_sinad_db']-lo['fit_sinad_db'],previous_minus4_sinad_db=o['fit_sinad_db'],current_minus4_sinad_db=hi['fit_sinad_db'],session_sinad_change_db=hi['fit_sinad_db']-o['fit_sinad_db'],previous_minus4_bin8_peak_codes=o['bin8_244khz_peak_codes'],current_minus4_bin8_peak_codes=hi['bin8_244khz_peak_codes'],previous_minus4_residual_rms_codes=o['residual_rms_codes'],current_minus4_residual_rms_codes=hi['residual_rms_codes'])
            comparisons.append(row)
            print(f'STEP63A_FREQ={f} CH={ch} LEVEL_RESPONSE_DB={ratio:.4f} SINAD_GAIN_DB={row["level_sinad_change_db"]:.4f} SESSION_SINAD_GAIN_DB={row["session_sinad_change_db"]:.4f}')
    verified(ROOT/BASELINE[0],BASELINE[1])
    out=ROOT/('review63a_fix1_'+datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S_%f')); out.mkdir()
    payload=dict(classification='PRELIMINARY_UNCALIBRATED_TWO_LEVEL_SYSTEM_DYNAMIC_CHARACTERIZATION',scientific_signoff=False,publication_authorized=False,baseline_review=dict(path=BASELINE[0],sha256=BASELINE[1]),sources=sources,summary=summaries,comparisons=comparisons,records=allrows,limitations=['Nominal generator settings, not independently calibrated ADC input amplitudes or source purity.','Two separated sessions; state change observed, physical cause not established.','The first current-session 1 MHz -10 dBm run retains its original generic setup note; session membership follows supplied Step55B and Step62A console chronology, not an independently verified hardware state or amended metadata.','Spectral recheck at stored fitted frequency, not a new frequency search.','H2-H10 sampled alias projection; SFDR Hann-bin estimate; ENOB indicator not full-scale.','Relative system response includes generator, splitters, cables and ADC front-end.','ILA pairs captured sequentially; not inter-pair phase alignment evidence.','No formal IEEE compliance, absolute gain, ADC-only bandwidth or calibrated repeatability claim.'])
    data=json.dumps(payload,indent=2,allow_nan=False).encode(); (out/'review.json').write_bytes(data)
    write_csv(out/'frequency_summary.csv',summaries); write_csv(out/'level_and_session_comparison.csv',comparisons)
    print('STEP63A_REVIEW_DIRECTORY='+str(out)); print('STEP63A_REVIEW_SHA256='+digest(data))
    print('STEP63A_240_CSV_480_CHANNEL_SPECTRAL_RECHECK_PASS')
    print('STEP63A_TWO_LEVEL_SYSTEM_DYNAMIC_PILOT_COMPLETE_NO_SCIENTIFIC_SIGNOFF')
if __name__=='__main__': main()
