from pathlib import Path
import csv
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import os
os.chdir(Path(__file__).resolve().parent)
mpl.rcParams['svg.hashsalt']='C172P-public'
X='tasks/NB012/candidate/extension/'
D=Path('data');D.mkdir(exist_ok=True)
def read(f):
 p=D/Path(f).name
 if not p.exists():raise FileNotFoundError(p)
 return list(csv.DictReader(p.open(encoding='utf-8-sig')))
o,m,t,r=[read(X+i+'.csv') for i in ('opportunity','mass','stages','ratios')]
h=read('tasks/NB009/candidate/handoff04.csv')
for i in ['components','configurations','signed','transmission','drive']:read('tasks/NB012/candidate/'+i+'.csv')
for i in ['boundaries','inverse_limits','paired_stress','checks','peaks']:read(X+i+'.csv')
for i in ['sets','summary','withheld','comparisons','intervals']:read('tasks/NB011/candidate/'+i+'.csv')
m.sort(key=lambda i: int(i['ap']))
def col(a,k):return np.array([float(i[k] or 'nan') for i in a])
def pick(a,**kw):return [i for i in a if all(i[k]==v for k,v in kw.items())]
blue,red,green='#184975','#b04b28','#00786e'
plt.rcParams.update({'font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.prop_cycle':mpl.cycler(color=[blue,green,red]),'svg.fonttype':'path'})
manifest=[]
def pair(height=2.65):
 global fig,a,b
 fig,(a,b)=plt.subplots(1,2,figsize=(7.1,height),layout='constrained')
 for ax in [a,b]:ax.grid(alpha=.16);ax.set_axisbelow(True)
def save(title,src):
 n=len(manifest)+1;f=f'fig{n:02}.svg';fig.savefig(f,metadata={'Date':None});plt.close(fig)
 manifest.append([n,title,src,'figures.py','python figures.py',f])
pair()
w=np.linspace(0,214,1000);y=.0254*w;c=.0254*(64-19.5*np.clip((w-100.5)/107.5,0,1));x=.6604+.3*(1.6256-c)
a.fill_between(y,x,x+c,color='#ccdce5');a.fill_between(y,x+.7*c,x+c,where=(w>=26)&(w<=98),color=green)
a.set(xlabel='Right semi-span (m)',ylabel='Aft station (m)',ylim=(2.5,.45),title='Projected wing • flexible region')
for l in [12,18]:
 u=np.clip(np.minimum(w-26,98-w)/l,0,1);b.plot(y,u**3*(10-15*u+6*u**2),label=f'{l*.0254:.4f} m')
b.set(xlabel='Right semi-span (m)',ylabel='Weight W (–)',title='Spanwise transition');b.legend()
save('Planform and span weighting','Appendix A3, A7')
pair()
s=np.linspace(0,1,200)
for label,v in zip('ABC',[s**3,(3*s*s-s**3)/2,2*s**3-s**4]):a.plot(.7+.3*s,v,label=label)
a.legend();a.set(xlabel='Chord fraction (–)',ylabel='Mode amplitude (–)',title='Prescribed modes')
for e in [0,-.005,-.02]:b.plot(.48768*s,-1.6256*e*v*1000,label=f'η = {e:g}')
b.set(xlabel='Distance from onset (m)',ylabel='Upward offset (mm)',title='C70 • full weight');b.legend()
save('Spine displacement and work coordinate','M3, M7–M10, A6')
pair()
p=sorted(pick(h,ap='1'),key=lambda i:float(i['e']))
for ax,k,l in [(a,'useful_W','Trimmed power (W)'),(b,'de','Elevator (°)')]:
 ax.plot(col(p,'e'),col(p,k),'o-');ax.set(xlabel='Command η (–)',ylabel=l)
save('Trim response at AP1','tasks/NB009/candidate/handoff04.csv')
pair()
for ax,g,k,l in [(a,'mass','state_mass_kg','Mass (kg)'),(b,'cg','cg_m','CG aft (m)')]:
 z=pick(o,group=g);ax.scatter(col(z,k),col(z,'gain_W'));ax.set(xlabel=l,ylabel='Rigid gain (W)')
save('Controlled loading and CG','opportunity.csv')
pair()
ap=col(m,'ap')
for ax,k,l in [(a,'gross_W','With twist'),(a,'remaining_before_electric_W','Achieved'),(b,'mass_cost_W','Mass and retrim'),(b,'tracking_cost_W','Tracking')]:
 ax.scatter(ap[:4],col(m,k)[:4],label=l);ax.set(xticks=[1,2,3,4],xlabel='Anchor',ylabel='Useful power (W)');ax.axhline(0,color='grey',lw=.6);ax.legend(fontsize=8)
save('Stock-rest power partition','mass.csv')
z=[i for i in pick(r,scenario='conversion') if float(i['p'])==.75 and float(i['y'])==.55 and float(i['ap'])<=4 and i['design'] in ('C1','C2','C3')]
def design(k):return sorted(pick(z,design=k),key=lambda i:float(i['ap']))
u=design('C1')[0];G=float(u['G']);N=float(m[0]['N']);F=float(u['C'])-float(u['M'])
pair()
for ax,limit in [(a,1.1),(b,3.2)]:
 d=np.linspace(0,limit)
 for k in (['C1'] if ax==a else ['C1','C2','C3']):
  i=design(k)[0];cost=N*d+float(i['C'])-float(i['M']);line=ax.plot(d,cost,label=k)[0];ax.scatter(float(i['dm']),float(i['C']),color=line.get_color())
 ax.axhline(G,ls='--',color='black',label='Available');ax.set(xlabel='Added mass (kg)',ylabel='Useful power (W)');ax.legend(fontsize=7)
a.fill_between(d:=np.linspace(0,.7244),F+N*d,G,color=green,alpha=.2);a.axvline(.7244,ls=':',color=red);b.axvspan(2.65,3.2,color='grey',alpha=.15)
save('AP1 required gain and available power','ratios.csv, mass.csv, E7')
pair()
for ax,keys in [(a,['Ksec','N']),(b,['residual'])]:
 for k in keys:ax.scatter(ap,col(m,k),label=k)
 ax.axvspan(4.5,6.3,color='grey',alpha=.16);ax.set(xlabel='Anchor',ylabel='Power slope (W/kg)',xticks=ap);ax.legend()
save('Finite mass sensitivity','mass.csv')
pair()
for ax,off in [(a,0),(b,F/float(u['PF_W']))]:
 d=np.linspace(0,.02)
 for j in [-.1,0,.1]:ax.plot(100*d,100*(.2*d*d+(.4+j)*d+off),label=f'κ = {j:g}')
 ax.legend();ax.set(xlabel='Mass increase (%)',ylabel='Required gain (%)',title=f'λ = 0.2   Φ = {100*off:.4f}%')
save('Illustrative shifted polars','E7, ratios.csv AP1 C1 offset')
pair()
g=np.linspace(0,30,500)
for ax,i in zip([a,b],design('C1')[:2]):
 f=float(i['C'])-float(i['M']);n=float(i['ap']);slope=float(m[int(n)-1]['N']);scale=100/float(i['PF_W'])
 ax.plot(g[g>=f]*scale,(g[g>=f]-f)/slope);ax.axvspan(0,f*scale,color=red,alpha=.15);ax.axhline(.8,color=red,ls='--');ax.axvline(float(i['G'])*scale,color=green,ls=':');ax.set(title=f'AP{n:g} • C1',xlabel='Available gain (%)',ylabel='Net mass limit (kg)')
a.scatter(G*100/float(u['PF_W']),.7244);a.text(.003,1.16,'0.7244 kg limit\n0.8000 kg budget')
save('Inverse mass allowance','E7 linear, ratios.csv, mass.csv')
pair()
for ax,k in [(a,'gain_W'),(b,'B')]:
 v=pick(t,group='environment',design='C1');values=col(v,k);assert len(v)==14
 im=ax.scatter(col(v,'TAS_ms'),col(v,'h_m'),c=values,s=58,cmap='RdBu' if ax==b else 'viridis',norm=mpl.colors.CenteredNorm() if ax==b else None);fig.colorbar(im,ax=ax);ax.set(xlabel='TAS (m/s)',ylabel='ISA altitude (m)',title='Gross (W)' if ax==a else 'After surface and bus (W)')
save('Environmental opportunity and allowance','stages.csv')
pair()
for k in ['C1','C2','C3']:
 v=design(k)
 for ax,key in [(a,'B'),(b,'R')]:ax.scatter(col(v,'ap'),col(v,key),label=k);ax.set(xlabel='Primary anchor',xticks=range(1,5))
a.axhline(0,color='grey');b.axhline(1,color='grey');a.set_ylabel('Balance (W)');b.set_ylabel('Gain / required power (–)');a.legend()
save('Loading-admissible estimates','ratios.csv')
pair()
for ax,i in zip([a,b],design('C1')[:2]):
 d=np.linspace(0,.85);j=int(float(i['ap']));w=(float(i['G'])-float(i['surface'])-d*float(m[j-1]['N']))*.55/.75
 ax.plot(d,w);ax.fill_between(d,0,w,where=w>=0,color=green,alpha=.2);ax.scatter(.8,float(i['Pbus']),color=red);ax.set(xlabel='Added mass (kg)',ylabel='Average bus power (W)',ylim=(0,max(1,max(w)*1.05)),title=f'AP{j} • 0.02 count')
save('Unity contours at fixed surface cost','ratios.csv, mass.csv, E10')
pair()
v=[i for i in read('tasks/NB009/candidate/paired901.csv') if int(i['ap'])<=5]
a.bar(col(v,'ap'),col(v,'stock_fixed_W'),color=blue)
a.set(xlabel='Primary anchor',ylabel='Stock to fixed (W)',xticks=range(1,6))
for key,lab,off in [('adaptive_W','37.5 mm',-.09),('same_pair_75_W','75 mm',.09)]:
 b.scatter(col(v,'ap')+off,col(v,key),label=lab)
b.set(xlabel='Primary anchor',ylabel='Fixed to scheduled (W)',xticks=range(1,6));b.legend()
save('Two sources of aerodynamic gain','tasks/NB009/candidate/paired901.csv')
pair()
v=[i for i in pick(r,scenario='conversion',design='C1') if float(i['ap'])==1]
im=a.scatter(col(v,'p'),col(v,'y'),c=col(v,'B'),cmap='viridis',s=56);fig.colorbar(im,ax=a)
a.set(xlabel='Propulsive slope (–)',ylabel='Generation slope (–)',title='AP1 lightweight C1 balance (W)')
v=[i for i in pick(read(X+'paired_stress.csv'),design='C1',group='anchors') if float(i['ap'])==1 and float(i['stress_W'])<=1]
for i in v:
 x=float(i['stress_W']);b.vlines(x,float(i['low']),float(i['high']),lw=2,color=blue)
b.axhline(0,ls='--',color=red);b.set(xlabel='Assumed error magnitude (W)',ylabel='Balance (W)',title='Range including assumed error')
save('Conversion and assumed power differences','ratios.csv, paired_stress.csv')
with open('figure-manifest.csv','w',newline='',encoding='utf8') as f:
 q=csv.writer(f);q.writerow(['Figure','Title','Input in data/ or equation','Script','Command','Asset']);q.writerows(manifest)





