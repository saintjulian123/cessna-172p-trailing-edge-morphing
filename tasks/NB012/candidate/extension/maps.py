"""NB012 B17–21 figure supplement. Run from the extension directory."""
from pathlib import Path
import os,sys
os.environ['MPLCONFIGDIR']=str(Path('.runtime').resolve())
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd

ink='#162c40'
blue='#2258a0'
green='#c4ead5'
red='#f8d1cc'
amber='#ffdf91'
mpl.rcParams.update({'font.size':11,'axes.spines.right':False,'axes.spines.top':False,
    'text.color':ink,'axes.labelcolor':ink,'axes.edgecolor':ink,'pdf.fonttype':42})
def read(name):
    return pd.read_csv(name+'.csv',float_precision='round_trip')
ledger=read('stages').query("group=='anchors' and ap<=4").set_index(['ap','design'],verify_integrity=True)
caps=read('inverse_limits').query('target_fraction==0').set_index(['ap','design'],verify_integrity=True)
stress=read('paired_stress').query("group=='anchors' and ap<=4 and stress_W==1").set_index(['ap','design'],verify_integrity=True)
def check(x,y):
    np.testing.assert_allclose(x,y,rtol=1e-10,atol=1e-9)
def band(r,d):
    # Gross power is the vertical coordinate. A ±1 W net discrepancy shifts only the threshold.
    base=r.N*d+r.surface
    return np.array([base+r.Pbus*.60/.70-1,base+r.electric,base+r.Pbus*.90/.40+1])*100/r.PF_W
def ideal(r,d):
    u=d/r.baseline_kg
    return 100*(r.lam*(2*u+u*u)+r.Phi)
def panel(ax,i,z,xmax,ymax):
    r=ledger.loc[i,z]
    cap=caps.loc[i,z]
    assert r.load_ok and cap.loading_cap>=xmax and r.state==cap.state
    check(r.G,ledger.loc[i,'C4'].G)
    check(r.PF_W,ledger.loc[i,'C4'].PF_W)
    check(r.electric,r.Pbus*.75/.55)
    check(r.G-r.N*r.dm-r.surface-r.electric,r.B)
    check((r.G-r.surface-r.electric)/r.N,cap.signed_N)
    check(r.G-band(r,r.dm)[[2,0]]*r.PF_W/100,stress.loc[i,z][['low','high']].to_numpy(dtype=float))
    d=np.linspace(0,xmax,201)
    lo,mid,hi=band(r,d)
    ax.fill_between(d,hi,ymax,color=green)
    ax.fill_between(d,0,lo,color=red)
    ax.fill_between(d,lo,hi,color=amber)
    ax.plot(d,mid,color=ink,lw=2)
    ax.plot(d,ideal(r,d),color='#7c419c',ls='--',lw=1.5)
    if xmax>2.65:
        ax.axvspan(2.65,xmax,facecolor='none',edgecolor='#677381',hatch='///',lw=0,alpha=.45)
    y=r.G*100/r.PF_W
    ax.scatter(r.dm,y,color=blue,edgecolors='white',lw=1.4,s=95,zorder=6)
    ax.set(xlim=(0,xmax),ylim=(0,ymax))
    ax.grid(color='white',alpha=.52,lw=.8)
    return r,cap.signed_N,y
def legend(f):
    f.legend(handles=[Patch(color=green,label='Saving'),Patch(color=red,label='Penalty'),
        Patch(color=amber,label='Unresolved'),Line2D([],[],color=ink,label='Nominal break-even'),
        Line2D([],[],ls='--',color='#7c419c',label='Ideal polar'),
        Line2D([],[],color=blue,marker='o',ls='',label='Design estimate')],
        ncol=6,loc='lower center',bbox_to_anchor=(.5,.065),frameon=False,fontsize=10,columnspacing=1.25)
    f.text(.5,.035,'Colours cover the conversion grid plus ±1 W paired stress. Physical uncertainty remains open.',ha='center',fontsize=10)
def export(pdf,f,name):
    f.savefig(name+'.png',dpi=200)
    pdf.savefig(f)
    plt.close(f)
with PdfPages('break_even_maps.pdf') as pdf:
    f,ax=plt.subplots(figsize=(11,7))
    f.subplots_adjust(left=.115,right=.95,bottom=.245,top=.835)
    r,cap,y=panel(ax,1,'C1',1.4,.055)
    req=band(r,r.dm)[1]
    check(band(r,cap)[1],y)
    f.text(.075,.924,'How much added mass can the aerodynamic gain support?',size=19,weight='bold')
    f.text(.075,.876,'AP1   /   4,000 ft ISA · 2,500 RPM     |     C1 surface and electrical loads held constant     |     Cessna 172P',size=11)
    ax.set(xlabel='Additional structural and mechanical mass (kg)',ylabel='Gross aerodynamic improvement (% of fixed useful power)')
    ax.plot([0,r.dm],[y,y],ls=':',color=blue,lw=1.7)
    ax.vlines(cap,0,y,ls=':',color=ink)
    ax.scatter(cap,y,s=70,facecolor='white',edgecolor=ink,zorder=5)
    ax.scatter(r.dm,req,s=42,marker='D',color=ink,zorder=5)
    ax.annotate(f'Break-even at {cap:.4f} kg',xy=(cap,y),xytext=(.24,.034),arrowprops=dict(arrowstyle='->',color=ink),weight='bold')
    ax.annotate(f'Required  {req:.5f}%',xy=(r.dm,req),xytext=(.56,.043),arrowprops=dict(arrowstyle='->',color=ink))
    ax.annotate(f'C1   {r.dm:.2f} kg · {y:.5f}%\nNominal deficit  {abs(r.B):.3f} W',xy=(r.dm,y),xytext=(.89,.016),arrowprops=dict(arrowstyle='->',color=blue),color=blue,weight='bold')
    ax.text(.07,.048,'NET SAVING',weight='bold',color='#136041')
    ax.text(1.06,.005,'NET PENALTY',weight='bold',color='#932e28')
    ax.text(.04,.0277,'Available from C4 equilibrium',color=blue,fontsize=10)
    legend(f)
    export(pdf,f,'break_even')
    f,axes=plt.subplots(4,3,figsize=(14,13))
    f.subplots_adjust(left=.092,right=.975,top=.875,bottom=.17,hspace=.45,wspace=.25)
    f.text(.05,.95,'Design thresholds across four cruise conditions',size=21,weight='bold')
    f.text(.05,.916,'Each column holds its own surface and bus charges fixed. Scales differ by column. Hatching marks extrapolation past 2.65 kg.')
    for i,row in enumerate(axes,1):
        for ax,z,top in zip(row,['C1','C2','C3'],[.21,.25,.68]):
            r,cap,y=panel(ax,i,z,3.25,top)
            ax.set_ylim(-top*.045,top)
            ax.axhline(0,color=ink,lw=.55)
            ax.set_title(f'AP{i}   /   {z}    ·    {r.dm:g} kg    ·    {r.B:+.2f} W',loc='left',weight='bold',fontsize=11)
            ax.text(.04,.85,f'Gross {y:.5f}%   /   needs {band(r,r.dm)[1]:.5f}%',transform=ax.transAxes,fontsize=9)
    f.text(.025,.53,'Gross aerodynamic improvement (% of fixed useful power)',rotation=90,ha='center',va='center',size=13)
    f.text(.5,.125,'Additional structural and mechanical mass (kg)',ha='center',size=13)
    legend(f)
    export(pdf,f,'design_map')
    f,ax=plt.subplots(figsize=(11,6))
    f.subplots_adjust(bottom=.23,top=.79,left=.13,right=.95)
    f.text(.07,.91,'Achieved model response at 2.65 kg',size=20,weight='bold')
    f.text(.07,.85,'C5   /   sampled fixed wing · stock rest · matched loaded trim · surface and electricity still unknown')
    v=ledger.xs('C5',level='design').sort_index()
    check(v.G-v.M-v.tracking,v.B)
    check(v.dm,2.65)
    x=np.arange(1,5)
    for i,p in v.iterrows():
        ax.vlines(i,100*p.B/p.PF_W,100*p.G/p.PF_W,color='#95a4af',lw=2)
    ax.scatter(x,100*v.G/v.PF_W,marker='D',color='#7c419c',s=75,label='Matched gross before mass and tracking')
    ax.scatter(x,100*v.B/v.PF_W,s=90,color=blue,label='Achieved after mass and tracking')
    for i,p in v.iterrows():
        ax.annotate(f'{p.B:+.2f} W',(i,100*p.B/p.PF_W),xytext=(9,0),textcoords='offset points')
    ax.axhline(0,color=ink,lw=1)
    ax.set(xticks=x,xticklabels=['AP1','AP2','AP3','AP4'],xlim=(.65,4.55),ylabel='Saving (% of sampled fixed useful power)')
    ax.legend(loc='upper center',bbox_to_anchor=(.5,-.12),ncol=2,frameon=False)
    f.text(.5,.04,'Partial balances only. No full break-even boundary is identifiable for C5. AP5 and AP6 lack supported loaded results.',ha='center',fontsize=10)
    export(pdf,f,'achieved_map')
print('Verified 12 conditional thresholds, AP1 crossing and 4 achieved partial balances.')

