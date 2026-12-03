from pathlib import Path
import re, shutil, zipfile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path('/mnt/data'); OUT=ROOT/'Lunar_Stage5_Three_SG25_Final'; OUT.mkdir(exist_ok=True)
# SG25.23 Fe wt% has two published entries that cannot uniquely be mapped to the RELAB spectrum.
SAMPLES=[('SG25.0R','SN-CMP-054','c2sn54.tab',0.00550,'0.00550'),('SG25.2R','SN-CMP-039','c2sn39.tab',0.2024,'0.2024'),('SG25.23R','SN-CMP-069','c2sn69.tab',None,'0.3359 or 0.348')]
records=[]; tables=[]
for name,sid,fn,fe,felabel in SAMPLES:
    p=ROOT/fn; lines=p.read_text(encoding='latin1').splitlines(); n=int(lines[0].strip()); values=[]
    for line in lines[1:]:
        s=line.split()
        if len(s)!=3: break
        try: values.append([float(v) for v in s])
        except ValueError: break
    x=pd.DataFrame(values,columns=['wavelength_nm','reflectance','third_column_uninterpreted'])
    assert len(x)==n==461
    assert np.allclose(x.wavelength_nm.to_numpy(),np.arange(300,2601,5))
    tail='\n'.join(lines[n+1:]); assert sid in tail and name in tail and 'Scrambler: Out' in tail and 'Depolarizer: Out' in tail
    assert 'Source Ang: 30.00   Detect Ang:  0.00' in tail
    assert 'Run Mode: All Samples at Each Wavelength' in tail
    r700=float(x.loc[x.wavelength_nm==700,'reflectance'].iloc[0]); r1550=float(x.loc[x.wavelength_nm==1550,'reflectance'].iloc[0])
    x['normalized_R700']=x.reflectance/r700; x['sample']=name; x['relab_id']=sid
    tables.append(x)
    records.append({'sample':name,'relab_id':sid,'raw_file':fn,'total_Fe_wt_pct_published':felabel,'R700':r700,'R1550':r1550,'color_ratio_R1550_R700':r1550/r700,'Scrambler':'Out','Depolarizer':'Out','incidence_deg':30,'emergence_deg':0,'aperture_mm':11})
    shutil.copy2(p,OUT/fn)
metrics=pd.DataFrame(records)
long=pd.concat(tables,ignore_index=True)
metrics.to_csv(OUT/'SG25_Three_Samples_Metrics.csv',index=False)
long.to_csv(OUT/'SG25_Three_Samples_Spectra.csv',index=False)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.titlesize':14,'axes.labelsize':11,'legend.fontsize':10,'figure.facecolor':'white'})
labels={'SG25.0R':'SG25.0R  |  0.00550 wt% Fe','SG25.2R':'SG25.2R  |  0.2024 wt% Fe','SG25.23R':'SG25.23R  |  0.3359 / 0.348 wt% Fe*'}

fig,ax=plt.subplots(figsize=(10.2,5.7))
for name,*_ in SAMPLES:
    d=long[(long['sample']==name)&(long.wavelength_nm<=1800)]
    ax.plot(d.wavelength_nm,d.reflectance,lw=2.3,label=labels[name])
ax.set(xlim=(300,1800),ylim=(0,None),xlabel='Wavelength (nm)',ylabel='Bidirectional reflectance',title='B1  |  Original reflectance spectra')
ax.grid(alpha=.18); ax.legend(loc='upper right',frameon=False);fig.text(.11,.015,'Source: NASA PDS / RELAB  |  Noble et al. (2007)  |  *SG25.23 has two Fe measurements in Table 2.',fontsize=8,color='dimgray')
fig.tight_layout(rect=(0,.035,1,1)); fig.savefig(OUT/'Figure_B1_Original_Reflectance.png',dpi=240);fig.savefig(OUT/'Figure_B1_Original_Reflectance.svg');plt.close(fig)

fig,ax=plt.subplots(figsize=(10.2,5.7))
for name,*_ in SAMPLES:
    d=long[(long['sample']==name)&(long.wavelength_nm<=1800)]
    ax.plot(d.wavelength_nm,d.normalized_R700,lw=2.3,label=labels[name])
ax.axhline(1,ls='--',lw=1,c='gray',alpha=.6)
ax.set(xlim=(300,1800),xlabel='Wavelength (nm)',ylabel=r'Normalized reflectance  $R(\lambda)/R(700\,nm)$',title='B2  |  Spectral shape after 700 nm normalization')
ax.grid(alpha=.18);ax.legend(loc='upper left',frameon=False)
fig.text(.11,.015,'Normalization removes brightness differences at 700 nm; relative slopes are preserved.',fontsize=8,color='dimgray')
fig.tight_layout(rect=(0,.035,1,1));fig.savefig(OUT/'Figure_B2_Normalized_Reflectance.png',dpi=240);fig.savefig(OUT/'Figure_B2_Normalized_Reflectance.svg');plt.close(fig)

fig,(ax1,ax2)=plt.subplots(2,1,figsize=(10.2,8.1),sharex=True,gridspec_kw={'hspace':.21})
x=np.arange(len(SAMPLES))
ax1.plot(x,metrics.R700.values,marker='o',lw=2.1,ms=8)
ax2.plot(x,metrics.color_ratio_R1550_R700.values,marker='s',lw=2.1,ms=7)
ax1.set(ylabel='Reflectance at 700 nm',title='B3  |  Brightness and color ratio across the SG25 samples')
ax2.set(ylabel=r'Color ratio  $R(1550)/R(700)$',xlabel='Sample  |  total Fe (wt%) reported in Noble et al. (2007)')
ax2.axhline(1,c='gray',ls='--',lw=1,alpha=.5)
ax2.set_xticks(x,[f'{sample}\nFe: {felabel} wt%' for sample,_,_,_,felabel in SAMPLES])
for ax,col in [(ax1,'R700'),(ax2,'color_ratio_R1550_R700')]:
    ax.set_xlim(-.25,len(SAMPLES)-.75);ax.grid(alpha=.18)
    for idx,value in enumerate(metrics[col]):
        ax.annotate(f'{value:.3f}',(idx,value),textcoords='offset points',xytext=(0,9),ha='center',fontsize=10)
    ax.margins(y=.22)
fig.text(.10,.016,'Fe values are published total Fe, not directly measured npFe0. SG25.23 has two possible entries (0.3359 / 0.348 wt%).',fontsize=8,color='dimgray')
fig.tight_layout(rect=(0,.035,1,1));fig.savefig(OUT/'Figure_B3_Brightness_and_Color_Ratio.png',dpi=240);fig.savefig(OUT/'Figure_B3_Brightness_and_Color_Ratio.svg');plt.close(fig)

readme='''# Stage 5 — final selected 3-sample SG25 optical analysis (figures only)

Samples / original NASA PDS–RELAB records:
- SG25.0R — SN-CMP-054 — c2sn54.tab — near-zero-Fe reduced-treatment control.
- SG25.2R — SN-CMP-039 — c2sn39.tab.
- SG25.23R — SN-CMP-069 — c2sn69.tab.

Published **total Fe wt%**, based on Noble et al. (2007), Table 2: SG25.0 = 0.00550, SG25.2 = 0.2024, SG25.23 = **0.3359 and 0.348** (two published entries without unambiguous mapping to SN-CMP-069). Both values are shown as alternative entries, not as an error bar or averaged into one fabricated measurement. These are not direct measurements of the mass fraction of npFe0 alone.

All three `.tab` spectra have 461 points (300–2600 nm, 5-nm spacing), scrambler Out, depolarizer Out, 30° incidence, 0° emergence, 11 mm aperture, and the same recorded Run Mode. The second numeric column is reflectance; the third column has not been interpreted and is retained separately.

Plot range: 300–1800 nm. B1: original reflectance. B2: reflectance normalized at 700 nm. B3: two vertically stacked indicators, R(700 nm) and R(1550 nm)/R(700 nm), against **ordered sample categories** to avoid assuming an exact mapping of SG25.23's two Fe measurements. The chart connects the three points as a visual guide only; it is not a fitted function or statistical trend.

The sample subset is selected to examine darkening and reddening; it does not prove causal dependence solely on total Fe, rule out size/distribution confounding, or imply that all other SG25 samples are monotonic.

Citation: Noble, S. K., Pieters, C. M., & Keller, L. P. (2007). An experimental approach to understanding the optical effects of space weathering. *Icarus*, 192, 629–642. DOI: https://doi.org/10.1016/j.icarus.2007.07.021

Figures and processed CSV are recalculated from the provided three original RELAB `.tab` files using `analyze_three_sg25.py`. The report and PPT have NOT been modified.
'''
(OUT/'README.md').write_text(readme,encoding='utf-8')
shutil.copy2(Path(__file__),OUT/'analyze_three_sg25.py')
zip_path=ROOT/'Lunar_Stage5_Three_SG25_Figures.zip'
with zipfile.ZipFile(zip_path,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.iterdir()):z.write(p,arcname=p.name)
print(metrics.to_string(index=False));print('created',zip_path,zip_path.stat().st_size)
