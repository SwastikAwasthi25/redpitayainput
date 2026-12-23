"""Rebuild from the exported plot tables and available source evidence in the lab workspace.
No hardware access, programming, or source level changes."""
from pathlib import Path
import json,csv,zipfile,hashlib,shutil,math
import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
R=Path(__file__).resolve().parents[2]; O=Path(__file__).parent; D=O/'data'; G=O/'graphs'
D.mkdir(exist_ok=True); G.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.22,'font.family':'DejaVu Sans','axes.titleweight':'bold','figure.facecolor':'white'})
C=['#126b99','#cc7022','#248575','#7954a2']; fs=125e6; N=4096
pdf=PdfPages(O/'ADC_Graph_Atlas_20261223.pdf'); pages=[]
def save_data(name,d):
 d=pd.DataFrame(d);d.to_csv(D/(name+'.csv'),index=False);return d
def zread(z,n):return zipfile.ZipFile(R/'upload'/z).read(n)
def zj(z,n='summary.json'):return json.loads(zread(z,n))
def zcsv(z,n):return pd.read_csv(__import__('io').BytesIO(zread(z,n)))
def local(f):return pd.read_csv(R/f)
def page(name,title,caption,shape=(1,1)):
 f,a=plt.subplots(*shape,figsize=(11.7,8.3),squeeze=False);f.subplots_adjust(left=.09,right=.96,top=.83,bottom=.16,hspace=.45,wspace=.28)
 f.text(.06,.955,'RED PITAYA 125-14 4-IN  |  ENGINEERING GRAPH ATLAS  |  23 DEC 2026',fontsize=10,color='#126b99',weight='bold')
 f.text(.06,.90,title,fontsize=20,color='#15334b',weight='bold')
 f.text(.06,.05,caption,fontsize=9,color='#334b5c',wrap=True);f.text(.96,.025,f'{len(pages)+1:02d}',ha='right',color='#126b99')
 pages.append((name,title,caption));return f,a
def finish(f,name):
 pdf.savefig(f); f.savefig(G/(name+'.png'),dpi=120);plt.close(f)
def bars(a,labels,series,ylabel):
 x=np.arange(len(labels)); w=.8/len(series)
 for i,(name,v) in enumerate(series):a.bar(x+(i-(len(series)-1)/2)*w,v,w,label=name,color=C[i%4])
 a.set_xticks(x,labels);a.set_ylabel(ylabel);a.legend(fontsize=8)
def linegroups(a,d,x,y,group='input',label='IN'):
 for i,(k,s) in enumerate(d.groupby(group)):
  s=s.sort_values(x);a.plot(s[x],s[y],'o-',lw=1.5,ms=4,label=f'{label}{k}',color=C[i%4])
 a.legend(fontsize=8,ncol=2)
def labels(a,x,y):a.set(xlabel=x,ylabel=y)
# 01 historical two levels
d=save_data('01_historical_48_conditions',local('step69b_work/results/reconciled_48_conditions.csv'));d['input']=d.channel+1;d['MHz']=d.frequency_hz/1e6
f,a=page('01_historical_dynamic','Historical dynamic characterization','Step63A / Step69B derived reconciliation. Nominal generator levels, not RP-plane power. 10 records per condition. ENOB is at measured amplitude.',(2,2))
for ax,k,lab in zip(a.flat,['fit_sinad_db','uncorrected_enob_indicator_bits','relative_amplitude_db_vs_1mhz','thd_h2_h10_projected_dbc'],['SINAD (dB)','ENOB (bits)','Relative amplitude (dB)','THD H2-H10 (dBc)']):
 for (ch,p),s in d.groupby(['input','generator_dbm']):
  ax.plot(s.MHz,s[k],marker='o',ms=3,ls='-' if p==-4 else '--',color=C[ch-1],label=f'IN{ch} {p} dBm')
 labels(ax,'Frequency (MHz)',lab)
a[0,0].legend(ncol=2,fontsize=7);finish(f,'01_historical_dynamic')
# 02 0 dBm
d=save_data('02_dynamic_sweep',local('output/pdf/ADC_Step86B_Consolidated_Metrics.csv'))
f,a=page('02_frequency_sweep','Frequency sweep: measured dynamic performance','Step86B: 28 accepted points, three records each. Hollow diamonds: Step85 -4 dBm. 60 MHz at 0 dBm stopped on reference mismatch; no fabricated point.',(3,2))
for ax,k,lab in zip(a.flat,['enob_at_test_level','fit_sinad_db','fit_snr_excluding_h2_h10_db','fit_thd_h2_h10_dbc','sfdr_hann_bin_estimate_db','peak_dbfs'],['ENOB (bits)','SINAD (dB)','SNR H2-H10 excluded (dB)','THD H2-H10 (dBc)','SFDR estimate (dB)','Amplitude (dBFS)']):
 for ch,s in d.groupby('input'):
  t=s[s.source_dbm==0];p=s[s.source_dbm==-4];ax.plot(t.nominal_mhz,t[k],'o-',ms=3,color=C[ch-1],label=f'IN{ch}');ax.scatter(p.nominal_mhz,p[k],marker='D',facecolors='none',edgecolors=C[ch-1])
 labels(ax,'Nominal MHz',lab)
a[0,0].legend(ncol=4,fontsize=7);finish(f,'02_frequency_sweep')
# 03 measurement variability and frequency offset
f,a=page('03_repeatability_frequency','Repeatability and fitted frequency scale','Same Step85/86B dataset. Frequency error uses programmed source frequency and nominal 125 MS/s; does not isolate oscillator error. No clipped samples in accepted conditions.',(2,2))
for ax,k,lab in zip(a.flat,['repeat_span_pct','scope_vpp_mv','peak_codes','fit_frequency_hz'],['Peak repeat span (%)','Scope monitor Vpp (mV)','Peak amplitude (codes)','Fitted minus programmed (Hz)']):
 q=d[d.source_dbm==0].copy()
 if k=='fit_frequency_hz':q[k]-=q.set_mhz*1e6
 linegroups(ax,q,'nominal_mhz',k);labels(ax,'Nominal MHz',lab)
finish(f,'03_repeatability_frequency')
# 04 fixture
f,a=page('04_fixture','RF fixture reference and splitter response','Step68C/70A-D oscilloscope waveform fits. Direct source and matched-load branch measurements do not establish actual RP high-Z input voltage. 70A earlier fixture is separate from corrected 70D.',(2,2))
s=save_data('04_scope_direct',local('step69_work/results/scope_68C.csv'))
for p,q in s.groupby('source_set_dbm'):a[0,0].plot(q.f_mhz,q.fixed_nominal_fit_vpp_v*1000,'o-',label=f'{p} dBm')
labels(a[0,0],'MHz','Direct fitted Vpp (mV)');a[0,0].legend()
s=save_data('04_early_splitter',local('step70a_work/results/branch_comparison.csv'));bars(a[0,1],[f'O{i}' for i in s.branch],[('1 MHz',s.vpp_1mhz_v*1000),('60 MHz',s.vpp_60mhz_v*1000)],'Vpp (mV)')
s=save_data('04_corrected_splitter',local('step70d_work/results/branch_comparison.csv'));bars(a[1,0],s.branch,[('10 MHz',s.referenced_loss_10mhz_db),('60 MHz',s.referenced_loss_60mhz_db)],'Loss vs direct (dB)');a[1,0].tick_params(axis='x',labelsize=8)
t=save_data('04_single_splitter',local('step70b_work/results/waveform_metrics.csv'));a[1,1].bar(t.role,t.fit_vpp_v*1000,color=C[:len(t)]);a[1,1].set_ylabel('60 MHz fitted Vpp (mV)')
finish(f,'04_fixture')
# 05 upper band
s=save_data('05_upper_band_monitor',{'frequency_mhz':range(51,61),'vpp_mv':[404,393,377,360,342,321,299,275,248,222],'source_dbm':[0]*10,'evidence':['operator reported']*10})
f,a=page('05_upper_band','Upper-band reference-plane discrepancy','Operator-reported 51-60 MHz scope readings; comparison at 60/60.029 MHz nominal. 50-ohm terminator substituted at RP branch gave >400 mV (not an exact value). Cause remains unproven.',(1,2))
a[0,0].plot(s.frequency_mhz,s.vpp_mv,'o-',color=C[1]);labels(a[0,0],'Frequency (MHz)','Scope Vpp (mV)');a[0,0].set_ylim(0,700)
a[0,1].bar(['Direct scope','RP attached','RP attached retry'],[635,224,222],color=[C[0],C[1],C[1]]);a[0,1].axhline(632.46,ls='--',color='gray',label='Ideal 0 dBm / 50 ohm');a[0,1].set_ylabel('Vpp (mV)');a[0,1].legend();a[0,1].tick_params(axis='x',rotation=15)
save_data('05_reference_comparison',{'condition':['Direct scope','RP attached','RP attached retry'],'vpp_mv':[635,224,222]});finish(f,'05_upper_band')
# 06 source harmonics; ADC aliases 
s=save_data('06_harmonic_diagnostic',local('step69c_review/results/channel_diagnostics.csv'));t=save_data('06_source_harmonic_screen',local('step69_work/results/harmonic_screening.csv'))
f,a=page('06_harmonics','Source screening and sampled-path harmonics','60 MHz ADC harmonics fold into the Nyquist zone: H2 at ~5 MHz. Analyzer and ADC reference planes differ; floor-limited analyzer readings are not source harmonic calibration.',(1,2))
for p,q in s.groupby('level_dbm'):
 a[0,0].plot(q.channel+1,q.mean_h2_dbc,'o-',label=f'H2 {p} dBm');a[0,0].plot(q.channel+1,q.mean_h3_dbc,'s--',label=f'H3 {p} dBm')
labels(a[0,0],'Input','Harmonic (dBc)');a[0,0].set_xticks(range(1,5));a[0,0].legend(fontsize=8)
for i,(p,q) in enumerate(t.groupby('record')):
 a[0,1].scatter(q.harmonic,q.trace_relative_dbc,marker=['o','x','s','d'][i%4],label=p)
labels(a[0,1],'Harmonic order','Analyzer trace (dBc)');a[0,1].legend(fontsize=7)
finish(f,'06_harmonics')
# 07 channel matching/crosstalk
s=save_data('07_leakage',local('step69b_work/results/leakage_reconciliation.csv'));t=save_data('07_gain_matching',local('step69b_work/results/frequency_reconciliation.csv'))
f,a=page('07_channel_matching','Channel matching and observed leakage','Step69B: observed tone leakage includes fixture / noise floor; not calibrated ADC isolation. Relative amplitude spread is fixture-inclusive. No de-embedding.',(1,2))
m=np.full((4,4),np.nan)
for _,r in s.iterrows():m[int(r.driven_channel),int(r.victim_channel)]=r.observed_mean_tone_ratio_db
im=a[0,0].imshow(m,cmap='viridis',vmin=-90,vmax=-50);a[0,0].set(xticks=range(4),yticks=range(4),xticklabels=['IN1','IN2','IN3','IN4'],yticklabels=['IN1','IN2','IN3','IN4'],xlabel='Victim',ylabel='Driven')
for i in range(4):
 for j in range(4):
  if np.isfinite(m[i,j]):a[0,0].text(j,i,f'{m[i,j]:.1f}',ha='center',va='center',color='white' if m[i,j]<-65 else 'black')
f.colorbar(im,ax=a[0,0],label='dB relative to driven tone',shrink=.8)
for p,q in t.groupby('generator_dbm'):a[0,1].plot(q.frequency_mhz,q.adc_channel_spread_db,'o-',label=f'{p} dBm')
labels(a[0,1],'MHz','Max-min channel spread (dB)');a[0,1].legend();finish(f,'07_channel_matching')
# 08 step 71/76
s=save_data('08_step71_conditions',zcsv('review71f_20261220_110325_345691_derived_only.zip','derived_condition_means.csv'))
q=save_data('08_step73_74_groups',[{k:v for k,v in x.items() if not isinstance(v,(list,dict))} for x in zj('review76_20261220_121933_561350.zip','acquisition_closure.json')['groups']])
f,a=page('08_shunt','Shunt setup acquisition and retained HOLD','Step73C/73E/74A: one failed loose-connection group retained as HOLD. No equivalent absolute voltage calibration. Step71E balanced splitter captures compared at two frequencies.',(1,2))
a[0,0].bar(q.group,q.mean_sinad_db,color=[C[0] if v else '#a7a7a7' for v in q.accepted]);a[0,0].tick_params(axis='x',rotation=25,labelsize=8);a[0,0].set_ylabel('Mean SINAD (dB)')
b=save_data('08_balanced_response',zcsv('review71f_20261220_110325_345691_derived_only.zip','balanced_system_response.csv'));bars(a[0,1],b.input,[('10 MHz',b.sinad_10MHz_db),('60 MHz',b.sinad_60MHz_db)],'SINAD (dB)');finish(f,'08_shunt')
# 09 gain + code histogram
s=save_data('09_gain_levels',[{k:v for k,v in x.items() if not isinstance(v,(list,dict))} for x in zj('step84a_derived_only.zip')['levels']]);z85='step85_derived_only.zip';d85=zj(z85)
f,a=page('09_gain_histogram','Scope-plane gain and partial code density','Step84A gain scope-plane ONLY. Step85 partial histograms: 64 records x 4096 samples per input, not full 14-bit DNL/INL. Empty unvisited codes outside stimulus are not missing codes.',(2,2))
a[0,0].plot(s.vpp_mv_scope/2,s.peak_codes_mean,'o-',color=C[0]);labels(a[0,0],'Scope sine peak (mV)','ADC fitted peak (codes)')
a[0,1].plot(s.vpp_mv_scope,s.offset_codes_mean,'o-',color=C[1]);labels(a[0,1],'Scope Vpp (mV)','Offset (codes)')
for ch in range(1,5):
 h=save_data(f'09_IN{ch}_histogram',zcsv(z85,f'IN{ch}_hist_counts.csv'));a[1,0].plot(h.code,h['count'],lw=.65,label=f'IN{ch}',color=C[ch-1])
 q=save_data(f'09_IN{ch}_grouped_screen',zcsv(z85,f'IN{ch}_grouped_screen.csv'));a[1,1].plot(q.first_transition_code,q.group_width_error_fraction,lw=.85,label=f'IN{ch}',color=C[ch-1])
labels(a[1,0],'Signed code','Count');a[1,0].legend(fontsize=8);labels(a[1,1],'First transition code','Grouped width error (fraction)');a[1,1].legend(fontsize=8);finish(f,'09_gain_histogram')
# 10 restart + A/B
ab=save_data('10_ab',zj('step83_derived_only.zip')['comparison']);r=d85['repeatability']; rr=[]
for tag in ['before_noise','after_noise']:
 for x in r[tag]:rr.append({'condition':tag,**{k:v for k,v in x.items() if k!='raw'}})
rr=save_data('10_restart_noise',rr)
f,a=page('10_restart_ab','Restart repeatability and firmware A/B','Step83: 10 MHz -4 dBm balanced splitter, original vs reset-first candidate; baseline restored. Step85: all inputs terminated before/after controlled restart. Not production signoff.',(2,2))
a[0,0].bar(ab.input,ab.candidate_minus_baseline_gain_db,color=C);a[0,0].set_ylabel('A/B amplitude delta (dB)')
a[0,1].bar(ab.input,ab.candidate_minus_baseline_sinad_db,color=C);a[0,1].set_ylabel('A/B SINAD delta (dB)')
m=rr.groupby(['condition','input']).rms_codes.mean().unstack(0);bars(a[1,0],[f'IN{i}' for i in m.index],[(k,m[k]) for k in m],'RMS noise (codes)')
tone=[]
for tag in ['before_tone','after_tone']:
 for x in r[tag]['records']:tone.append({'condition':tag,**{k:v for k,v in x['driven'].items() if not isinstance(v,(list,dict))}})
t=save_data('10_restart_tone',tone);m=t.groupby('condition').fit_sinad_db.mean();a[1,1].bar(m.index,m.values,color=C[:2]);a[1,1].set_ylabel('IN4 mean SINAD (dB)');finish(f,'10_restart_ab')
# 11 weak pilot
s=save_data('11_weak_minus40',{'input':[1,2],'frequency_hz':[10000117.3,10000117.9],'source_dbm':[-40,-40],'peak_codes':[46.1877330511,47.2204585130],'tone_to_residual_db':[16.7782999746,16.8579717376],'source':['corrected swapped labels, terminal output']*2})
f,a=page('11_weak','Weak known-tone detection at -40 dBm','Step87B corrected IN1/IN2 labels after raw hash verification on lab PC. IN3/IN4 unmeasured in this run. Not calibrated sensitivity; direct high-Z connection, 10 MHz.',(1,2))
for ax,k,lab in zip(a.flat,['peak_codes','tone_to_residual_db'],['Fitted peak (codes)','Tone / residual (dB)']):
 ax.bar(['IN1','IN2'],s[k],color=C[:2]);ax.set_ylabel(lab)
finish(f,'11_weak')
# shared fit for IN4 and historical 4ch 
def fit(x):
 x=np.asarray(x);t=np.arange(len(x))/fs
 if x.ndim==1:x=x[:,None]
 y=x-x.mean(axis=0);f0=np.fft.rfftfreq(len(t),1/fs)[np.argmax(np.sum(abs(np.fft.rfft(y,axis=0))**2,axis=1))]
 def mat(f,k=1):return np.column_stack([np.ones(len(t))]+[z for n in range(1,k+1) for z in (np.sin(2*np.pi*n*f*t),np.cos(2*np.pi*n*f*t))])
 def calc(f,k=1):
  A=mat(f,k);b=np.linalg.lstsq(A,x,rcond=None)[0];err=x-A@b;return np.mean(err**2),b,err
 fq=minimize_scalar(lambda f:calc(f)[0],bounds=(f0-fs/len(t),f0+fs/len(t)),method='bounded').x
 _,b,e=calc(fq);_,bh,eh=calc(fq,5);amp=np.hypot(b[1],b[2]);h=np.hypot(bh[1::2],bh[2::2]);sinad=10*np.log10(amp**2/2/np.mean(e**2,axis=0));return fq,t,b,amp,e,h,eh,sinad
def in4(path):
 with open(path) as file:
  reader=csv.reader(file);next(reader);next(reader);rows=list(reader)
 x=np.array([int(r[6]) for r in rows]);raw=np.array([int(r[5],16) for r in rows]);d=raw^0x1fff;d=np.where(d&8192,d-16384,d);ct=np.array([int(r[7],16) for r in rows]);assert len(x)==4096 and np.all(x==d) and np.all(np.diff(ct)%65536==1) and set(r[8] for r in rows)=={'f'}
 return x
# 12 near scale
raw_names=['IN4_minus4dBm_capture.csv','IN4_plus2dBm_1797856327229.csv']
fits=[];ms=[]
for tag,name in zip(['Minus4','Near_minus3'],raw_names):
 x=in4(R/'upload'/name);fq,t,b,amp,e,h,eh,sinad=fit(x);A=amp[0];w=np.hanning(len(x));sp=2*abs(np.fft.rfft((x-x.mean())*w,65536))/w.sum();freq=np.fft.rfftfreq(65536,1/fs);db=20*np.log10(np.maximum(sp/A,1e-12));fitx=x-e[:,0]
 ms.append(dict(condition=tag,freq_hz=fq,peak_codes=A,dbfs=20*np.log10(A/8192),sinad_db=sinad[0],enob=(sinad[0]-1.76)/6.02,snr_excluding_h2_h5_db=10*np.log10(A*A/2/np.mean(eh**2)),thd_h2_h5_dbc=20*np.log10(np.linalg.norm(h[1:])/A),h2_dbc=20*np.log10(h[1,0]/A),h3_dbc=20*np.log10(h[2,0]/A),h4_dbc=20*np.log10(h[3,0]/A),h5_dbc=20*np.log10(h[4,0]/A),rail_hits=int(np.sum((x==-8192)|(x==8191))),offset_codes=b[0,0],residual_rms_codes=np.std(e),min_code=x.min(),max_code=x.max()))
 fits.append((x,fq,t,fitx,e[:,0],freq,db))
 # export reduced spectra, without the raw sample stream
 save_data('12_'+tag+'_spectrum',{'frequency_hz':freq[::8],'dbc':db[::8]})
m=save_data('12_in4_sine_fit',ms)
p=save_data('12_amplitude_ramp',{'sequence':range(1,8),'reported_or_inferred_dbm':[-4,2,3,5,7,8,8.5],'min_code':[-1266,-2671,-2996,-3785,-4781,-5373,-5698],'max_code':[1369,2739,3063,3843,4817,5409,5714],'level_certainty':['reported','reported','inferred','inferred','reported','inferred','inferred']});p['dbfs']=20*np.log10((p.max_code-p.min_code)/2/8192);p.to_csv(D/'12_amplitude_ramp.csv',index=False)
f,a=page('12_near_scale','IN4 direct-shunt amplitude sweep','5.007 MHz nominal. Direct board-local tee + 50-ohm cap, no scope. Intermediate power labels inferred where not confirmed; raw filename +2 dBm is stale. No actual board voltage measured.',(2,2))
a[0,0].plot(p.sequence,p.dbfs,'o-',color=C[0]);a[0,0].axhline(-3,ls='--',color=C[1]);labels(a[0,0],'Capture sequence','Estimated dBFS (p-p/2)');a[0,0].set_xticks(p.sequence)
for i,k in enumerate(['sinad_db','enob']):
 ax=a[0,1] if i==0 else a[1,0];ax.bar(m.condition,m[k],color=C[:2]);ax.set_ylabel('SINAD (dB)' if i==0 else 'ENOB (bits)')
bars(a[1,1],['H2','H3','H4','H5'],[(x.condition,[x.h2_dbc,x.h3_dbc,x.h4_dbc,x.h5_dbc]) for _,x in m.iterrows()],'Harmonic level (dBc)');finish(f,'12_near_scale')
f,a=page('13_sine_fft','IN4 waveform, fit residual, and spectrum','Two actual CSVs independently decoded; 4096 samples each. Native FFT spacing 30.518 kHz; Hann zero padding interpolates, not improves resolution. H2 dominates final residual.',(2,2))
for i,(x,fq,t,y,e,fr,db) in enumerate(fits):
 ax=a[0,i];ax.plot(t[:100]*1e6,y[:100],color=C[1],label='Fit');ax.scatter(t[:100]*1e6,x[:100],s=7,color=C[0],label='Samples');labels(ax,'Time (us)','Codes');ax.set_title(m.condition.iloc[i]);ax.legend(fontsize=8)
 a[1,0].plot(t[:100]*1e6,e[:100],color=C[i],label=m.condition.iloc[i]);a[1,1].plot(fr/1e6,db,lw=.65,color=C[i],label=m.condition.iloc[i])
labels(a[1,0],'Time (us)','Residual (codes)');a[1,0].legend(fontsize=8);labels(a[1,1],'MHz','Relative amplitude (dBc)');a[1,1].set_ylim(-115,5);a[1,1].legend(fontsize=8);finish(f,'13_sine_fft')
# 14 timing historical same frame, fit phase
x=pd.read_csv(R/'upload/adc_1mhz_after_8cycle_alignment_4096(1).csv').iloc[:,3:7].to_numpy();fq,t,b,A,e,h,eh,sinad=fit(x);phi=np.arctan2(b[2],b[1]);pair=[]
for i in range(4):
 for j in range(i+1,4):
  dp=np.angle(np.exp(1j*(phi[j]-phi[i])));xc=np.correlate(x[:,i]-x[:,i].mean(),x[:,j]-x[:,j].mean(),'full');pair.append({'pair':f'{i+1}-{j+1}','frequency_hz':fq,'phase_second_minus_first_deg':np.degrees(dp),'principal_lag_ns':-dp/(2*np.pi*fq)*1e9,'integer_crosscorr_lag_samples':int(np.argmax(xc)-(len(x)-1))})
s=save_data('14_single_ila_phase',pair);save_data('14_single_ila_channel_fit',{'input':range(1,5),'frequency_hz':fq,'peak_codes':A,'offset_codes':b[0],'phase_rad':phi,'sinad_db':sinad,'enob':(sinad-1.76)/6.02})
f,a=page('14_fractional_delay','Why a 125 MHz ILA can estimate a sub-8 ns phase lag','Historical 1 MHz four-channel single-ILA capture, after 8-cycle digital alignment. The counter advances 8 ns; fitted phase estimates fractional lag, NOT an IDELAY measurement or physical aperture-skew proof.',(1,2))
ax=a[0,0];ax.bar(s.pair,s.principal_lag_ns,color=C[0]);ax.axhline(8,ls='--',color='gray',label='1 sample = 8 ns');ax.axhline(-8,ls='--',color='gray');ax.set_ylim(-9,9);labels(ax,'Channel pair (first-second)','Principal lag (ns)');ax.legend(fontsize=8)
ax=a[0,1];# crossing of reference channel from fitted model, remove offset, normalized
tc=((-phi[0])%(2*np.pi))/(2*np.pi*fq);n0=int(round(tc*fs));idx=np.arange(max(0,n0-4),min(len(t),n0+5));tt=np.linspace(t[idx[0]],t[idx[-1]],300)
for i in [0,2]:
 ax.plot((tt-tc)*1e9,np.sin(2*np.pi*fq*tt+phi[i]),color=C[i],label=f'IN{i+1} fitted curve')
 ax.scatter((t[idx]-tc)*1e9,(x[idx,i]-b[0,i])/A[i],color=C[i],s=22,label=f'IN{i+1} samples')
ax.axhline(0,color='gray',lw=.8);labels(ax,'Time relative to IN1 fitted zero (ns)','Offset-removed / peak');ax.legend(fontsize=7);finish(f,'14_fractional_delay')
# 15 phase historical paired
q=save_data('15_within_pair_phase',[{**{k:v for k,v in x.items() if k not in ['raw','pair']},'pair':'-'.join(map(str,x['pair']))} for x in d85['phase_review']['records']])
f,a=page('15_within_pair','Within-ILA phase: separate capture domains','Step85 review of Step71E raw. Only simultaneous channels within each ILA pair are valid. Both 10 MHz and 60 MHz are recorded. No independent cross-pair timing from dual ILA.',(1,2))
for pair,g in q.groupby('pair'):a[0,0].scatter(g.nominal_frequency_hz/1e6,g.phase_second_minus_first_deg,label=pair);a[0,1].scatter(g.nominal_frequency_hz/1e6,g.equivalent_principal_delay_seconds*1e9,label=pair)
for ax,lab in zip(a.flat,['Phase second-first (deg)','Principal lag (ns)']):labels(ax,'MHz',lab);ax.legend()
finish(f,'15_within_pair')
# 16 latest noise
normal=zj('step92a_derived_only.zip')['results']['normal_original'];noise=[]
for s in normal.values():
 for i,ch in enumerate(s['inputs']):noise.append(['normal 50',ch,s['rms_mean_codes'][i],s['rms_max_codes'][i],50,'archive summary'])
for tag,means,mxs in [('single ILA 10',[4.725616,4.754808,4.824585,4.660106],[4.826355,4.916861,5.013732,4.965537]),('rollback 10',[4.704453,4.789803,4.817712,4.650417],[4.784173,4.906055,4.919961,4.742213])]:
 for i in range(4):noise.append([tag,i+1,means[i],mxs[i],10,'Step92B terminal output'])
n=save_data('16_noise_rms',pd.DataFrame(noise,columns=['condition','input','rms_mean_codes','rms_max_codes','records','evidence']))
f,a=page('16_noise_rms','Terminated-input noise across firmware versions','All four inputs 50-ohm terminated, RF disconnected. Step92 original 50 records per ILA, single-ILA and rollback 10 each; latest values from local analyzer terminal, not independently received raw files.',(1,2))
for ax,k,lab in zip(a.flat,['rms_mean_codes','rms_max_codes'],['Mean record RMS (codes)','Maximum record RMS (codes)']):
 m=n.pivot(index='input',columns='condition',values=k);bars(ax,[f'IN{i}' for i in m.index],[(c,m[c]) for c in m],lab);ax.set_ylim(0,6)
finish(f,'16_noise_rms')
# 17 all pair noise correlation
pairs=['1-2','1-3','1-4','2-3','2-4','3-4'];vals=[(.038645,.660629,-.001517),(.030043,.617496,-.012295),(.034900,.637395,.001788),(.036369,.688624,.004199),(.045490,.657337,.010867),(.034351,.704197,-.004413)]
rr=[['single ILA 10',k,*v,'terminal'] for k,v in zip(pairs,vals)]
for s in normal.values():
 for p in s['pairs']:rr.append(['normal 50','-'.join(map(str,p['inputs'])),p['mean_pearson'],p['low_band'],p['high_band'],'archive'])
rr.extend([['rollback 10','1-2',.028387,.571813,-.010355,'terminal'],['rollback 10','3-4',.033426,.706264,.000636,'terminal']])
s=save_data('17_noise_correlation',pd.DataFrame(rr,columns=['condition','pair','pearson','below_1mhz','above_1mhz','evidence']))
f,a=page('17_noise_correlation','Cross-channel noise correlation: all six pairs','Single-ILA common-frame 10-window engineering pilot: broadly correlated below 1 MHz, near zero above 1 MHz. Dual ILA cross-pair values unavailable, not zero. Physical sample alignment unproven.',(1,2))
q=s[s.condition=='single ILA 10'];bars(a[0,0],q.pair,[('Full band',q.pearson),('Below 1 MHz',q.below_1mhz),('Above 1 MHz',q.above_1mhz)],'Correlation coefficient');a[0,0].set_ylim(-.1,.8)
q=s[s.pair.isin(['1-2','3-4'])];m=q.pivot(index='pair',columns='condition',values='below_1mhz');bars(a[0,1],m.index,[(k,m[k]) for k in m],'Below 1 MHz band coefficient');a[0,1].set_ylim(0,1);finish(f,'17_noise_correlation')
# 18 recorded PSD and coherence
f,a=page('18_noise_spectra','Terminated-input PSD and pair coherence','Step92A original 50-window averaged PSD and coherence from received derived archive. Single-ILA full spectra retained on lab laptop; only strongest bins available from Step92B terminal.',(2,2))
for idx in [1,2]:
 q=save_data(f'18_normal_ila{idx}_spectra',zcsv('step92a_derived_only.zip',f'normal_original_ila{idx}_spectra.csv'))
 for ch in [idx*2-1,idx*2]:
  a[0,idx-1].plot(q.frequency_hz[1:]/1e6,10*np.log10(np.maximum(q[f'IN{ch}_psd_codes2_per_hz'][1:],1e-20)),color=C[ch-1],lw=.8,label=f'IN{ch}')
 a[0,idx-1].set(xlim=(0,2),xlabel='MHz',ylabel='PSD (dB re code²/Hz)');a[0,idx-1].legend()
 k=[x for x in q.columns if x.endswith('_coherence')][0];a[1,idx-1].plot(q.frequency_hz/1e6,q[k],lw=.8,color=C[idx-1]);a[1,idx-1].set(xlabel='MHz',ylabel='Magnitude-squared coherence',ylim=(0,1))
finish(f,'18_noise_spectra')
# 19 strongest current low freq
q=save_data('19_noise_peaks',{'input':range(1,5),'single_frequency_hz':[30517.578]*4,'single_psd_codes2_hz':[1.02425231e-5,1.13200412e-5,1.41980406e-5,1.02691912e-5],'rollback_frequency_hz':[61035.156,61035.156,30517.578,30517.578],'rollback_psd_codes2_hz':[3.66440826e-6,4.47720065e-6,9.79388991e-6,8.12378423e-6]})
f,a=page('19_noise_peaks','Low-frequency noise comparison','Step92B terminal strongest FFT bins. At 4096 samples, 30.518 kHz is the first non-DC bin; not proof of deterministic spur. JTAG reposition comparison failed before capture and is not inferred.',(1,2))
bars(a[0,0],[f'IN{i}' for i in q.input],[('Single',q.single_frequency_hz/1000),('Rollback',q.rollback_frequency_hz/1000)],'Strongest bin (kHz)')
bars(a[0,1],[f'IN{i}' for i in q.input],[('Single',q.single_psd_codes2_hz*1e6),('Rollback',q.rollback_psd_codes2_hz*1e6)],'PSD (10⁻⁶ code²/Hz)');finish(f,'19_noise_peaks')
# 20 digital timing/codes
q=save_data('20_timing_summary',{'image':['Original baseline','Reset-first route'],'WNS_ns':[1.139,1.139],'WHS_ns':[.035,.034],'pulse_slack_ns':[.264,.264],'missing_output_delay':[4,4]})
f,a=page('20_digital_timing','FPGA timing and IDELAY evidence (not analog skew)','Step54 common zero-error window 0-23 taps; tap 4 retained. Only tested window shown. Step78/80 STA under existing constraints; four missing SPI output delays. No physical tap-to-time calibration.',(1,2))
a[0,0].bar(np.arange(24),np.ones(24),color=[C[1] if i==4 else C[0] for i in range(24)]);a[0,0].set(yticks=[1],yticklabels=['PASS'],xlabel='IDELAY tap setting',title='Tested common window; tap 4 retained');a[0,0].set_xticks([0,4,8,12,16,20,23]);a[0,0].set_ylim(0,1.3)
bars(a[0,1],['WNS','WHS','Pulse width'],[(r.image,[r.WNS_ns,r.WHS_ns,r.pulse_slack_ns]) for _,r in q.iterrows()],'STA slack (ns)');finish(f,'20_digital_timing')
# 21 historical corrective noise
s=save_data('21_historical_noise',local('step69b_work/results/noise_reconciliation.csv'))
f,a=page('21_historical_noise','Historical noise reduction and low-frequency residual','Step69B reconciliation of old/new terminated captures; no physical change attributed uniquely. Band power at 244.141 kHz is a finite-record band indicator, not a discrete spur.',(1,2))
bars(a[0,0],[f'IN{i+1}' for i in s.channel],[('Old',s.old_rms_codes),('New',s.new_rms_codes)],'RMS (codes)')
bars(a[0,1],[f'IN{i+1}' for i in s.channel],[('Old',s.old_bin8_band_power_codes2),('New',s.new_bin8_band_power_codes2)],'Bin-8 band power (codes²)');a[0,1].set_yscale('log');finish(f,'21_historical_noise')
# 22 partial transition errors + fixture normalized response
f,a=page('22_linearity_response','Partial linearity and fixture-inclusive response','Step85 partial grouped transition error is NOT full-range INL. Apparent gain normalized by remote scope can be misleading when the scope branch transfer changes at 60 MHz.',(1,2))
for ch in range(1,5):
 q=pd.read_csv(D/f'09_IN{ch}_grouped_screen.csv');a[0,0].plot(q.first_transition_code,q.first_transition_best_fit_error_codes,lw=1,label=f'IN{ch}',color=C[ch-1])
labels(a[0,0],'First transition code','Best-fit transition error (codes)');a[0,0].legend(fontsize=8)
q=save_data('22_response_comparison',[{'input':int(ch),**x['comparison']} for ch,x in d85['channels'].items()]);bars(a[0,1],[f'IN{i}' for i in q.input],[('Code-domain',q.code_response_db),('Scope-normalized',q.scope_plane_normalized_response_db)],'60/5 MHz response (dB)');finish(f,'22_linearity_response')
# 23 apparent 8 cycle correction and uncertainty
q=save_data('23_historical_alignment',{'input':[2,3,4],'before_lag_ns_repo_report':[-.76,62.136,61.952],'after_lag_ns_recomputed': [-.763296,-2.194768,-2.027175]})
f,a=page('23_alignment','Digital frame alignment versus fractional phase','Historical before values from repository documentation only (before raw missing); after values re-fit from historical 1 MHz CSV. 8 cycles = 64 ns nominal. Not calibrated simultaneous aperture delay.',(1,2))
bars(a[0,0],[f'IN{i} vs IN1' for i in q.input],[('Before (reported)',q.before_lag_ns_repo_report),('After (fit)',q.after_lag_ns_recomputed)],'Apparent principal lag (ns)')
ax=a[0,1];ax.axis('off');ax.text(.02,.97,'125 MHz → Ts = 8 ns',transform=ax.transAxes,fontsize=16,weight='bold',va='top')
ax.text(.02,.82,'Fit: x[n] = c + a sin(2πfnTs) + b cos(2πfnTs)\nPhase = atan2(b, a)\nΔt = −Δφ / (2πf)   (principal phase)\n\nAt 1 MHz: 8 ns ↔ 2.88°\nIN3 vs IN1: +0.790° ↔ −2.195 ns\nInteger correlation lag = 0 samples.\n\nThe fit interpolates a periodic waveform.\nIt does not measure a sub-clock counter tick.\nTap delay needs IDELAYCTRL calibration and\na verified device/reference-clock specification.',transform=ax.transAxes,va='top',fontsize=12,linespacing=1.6)
finish(f,'23_alignment')
pdf.close()
pd.DataFrame(pages,columns=['figure','title','interpretation']).to_csv(O/'FIGURE_INDEX.csv',index=False)
print('PAGES',len(pages))
