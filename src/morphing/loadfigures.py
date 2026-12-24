from .loadcases import OUT, lim, AFT, SEATS
import pandas as pd

import matplotlib.pyplot as plt
from PIL import Image
from matplotlib.lines import Line2D

def read(name):
    return pd.read_csv(OUT/(name+'.csv'))

@plt.rc_context()
def render():
    blue,green,orange,ink='#245891','#007868','#bf5026','#182f43'
    colors=[blue,green,orange]
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
        'axes.edgecolor':'#9aaabb','axes.labelcolor':ink,'text.color':ink,
        'axes.grid':True,'grid.alpha':.17,'axes.axisbelow':True,'legend.frameon':False})
    def start(n,title,x,y):
        fig,ax=plt.subplots(figsize=(8,4.6))
        fig.subplots_adjust(left=.13,right=.96,bottom=.16,top=.79)
        fig.text(.055,.93,f'NB006    /    {n:02}      •      D019     /     STOCK 172P',color=green,fontsize=9,weight='bold')
        fig.text(.055,.845,title,fontsize=15,weight='bold')
        ax.set(xlabel=x,ylabel=y)
        return fig,ax
    def finish(i):
        fig.savefig(OUT/f'figure{i}.png',dpi=200)
        fig.savefig(OUT/f'figure{i}.pdf')
        plt.close(fig)
    t=read('intervals'); d=read('manifests'); s=read('selected')
    x='CG aft of firewall (m)'; y='Aircraft mass (kg)'
    fig,ax=start(1,'Handbook limits and attainable loads',x,y)
    l=t.kg.min()
    ax.plot([lim.low,lim.low,lim.high,AFT,AFT],[l,lim.knee,lim.takeoff,lim.takeoff,l],color=ink,lw=2,label='Normal category')
    for name,c,label in [('free',blue,'0–40 gal'),('half',orange,'20 gal')]:
        r=t[t.scenario==name]
        ax.hlines(r.kg,r.lo,r.hi,color=c,lw=1.6,label=label)
    ax.legend(loc='lower right',bbox_to_anchor=(.99,.03),fontsize=8,frameon=True,framealpha=1)
    finish(1)
    fig,ax=start(2,'Attainable CG by occupancy  /  0–40 gal',x,y)
    ax.remove()
    for i,seat in enumerate(SEATS):
        a=fig.add_subplot(2,4,i+1)
        r=d[(d.scenario=='free')&(d.seat==seat)&d.kind.isin(['cg_min','cg_max'])]
        z=r.groupby(r.kg.round(6)).cg_m.agg(['min','max'])
        a.hlines(z.index,z['min'],z['max'],color=blue,lw=1.5)
        a.set(xlim=(.94,1.22),ylim=(700,1110),xticks=[1,1.1,1.2],yticks=[750,900,1050])
        a.text(.03,.86,seat,transform=a.transAxes,weight='bold')
        if i%4: a.tick_params(labelleft=False)
        if i<4: a.tick_params(labelbottom=False)
    fig.supxlabel(x,fontsize=10,y=.035);fig.supylabel(y,fontsize=10,x=.035)
    finish(2)
    fig,ax=start(3,'Five mass targets at 20 gal usable fuel',x,y)
    r=t[(t.scenario=='half')&t.target]
    ax.hlines(r.kg,r.lo,r.hi,color='#97aabc',lw=3)
    for label,c in zip(['P10','P50','P90','shared'],colors+[ink]):
        z=s[s.kind==label]
        ax.plot(z.cg_m,z.kg,'x--' if label=='shared' else 'o',color=c,label=label,ms=7)
    ax.set_ylim(750,1110);ax.legend(ncol=4,loc='lower center')
    finish(3)
    m=read('matrix'); links=read('membership')
    n=m[m.state.isin(links[links.experiment=='nominal'].state)]
    refs=read('references')
    fig,ax=start(4,'Total lift demand across 15 ISA references',y,'Required total $C_L$')
    for case,z in n.groupby('case'):
        a=z.groupby('kg').CL.mean()
        ax.plot(a.index,a,color=colors[int(case[-4:-2])-23],alpha=.8)
    ax.legend(handles=[Line2D([],[],color=c,label=str(j)+' RPM') for j,c in zip([2300,2400,2500],colors)],ncol=3,loc='upper left')
    finish(4)
    tr=read('trajectories').query("phase=='cruise'")
    for i,title,xlab,ylab in [(5,'Stock flow at 6,000 ft and 2,400 RPM','Cruise time (h)','Usable fuel (US gal)'),
                              (6,'Forward CG travel during cruise','Fuel consumed since entry (US gal)','CG change from entry (mm)')]:
        fig,ax=start(i,title,xlab,ylab)
        for h,z in tr.groupby('hours'):
            a,b=(z.seconds/3600,z.gal) if i==5 else (z.gal.iloc[0]-z.gal,1000*(z.cg_m-z.cg_m.iloc[0]))
            ax.plot(a,b,'o-',color=colors[h-1],label=f'{h} h',lw=2,ms=9-h*2,zorder=5-h)
        if i==5: ax.axhline(5.25,color=ink,ls='--',label='45 min reserve')
        ax.legend()
        finish(i)
    fig,ax=start(7,'Synthetic point loads at the middle mass','Signed mass change (kg)','CG change (mm)')
    for (arm,z),c in zip(read('installation').groupby('arm_m'),colors):
        ax.plot(z.net_kg,z.shift_m*1000,color=c,lw=2,label=f'{arm:.3f} m  •  ±{arm*10:.1f} kg m')
    ax.legend()
    finish(7)
    fig,ax=start(8,'Nominal coverage  /  15 loads per condition','ISA pressure altitude (ft)','Engine speed (RPM)')
    ax.grid(False)
    for r in refs.itertuples():
        c={'normal':blue,'below':green,'above':orange}[r.normal_power]
        ax.add_patch(plt.Rectangle((r.pressure_ft-960,r.rpm-47),1920,94,color=c))
        ax.text(r.pressure_ft,r.rpm,f'{r.percent_BHP:g}% BHP\n{r.research}',ha='center',va='center',color='white')
    ax.set(xticks=refs.pressure_ft.unique(),yticks=[2300,2400,2500],xlim=(1000,11000),ylim=(2250,2550))
    finish(8)
    contact=Image.new('RGB',(1000,1152),'white')
    for i in range(8):
        contact.paste(Image.open(OUT/f'figure{i+1}.png').resize((500,288)),(500*(i%2),288*(i//2)))
    contact.save(OUT/'overview.png')

if __name__=='__main__':
    render()

