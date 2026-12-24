from pathlib import Path
import sys, os, hashlib, itertools, math
from itertools import product
root=Path(__file__).resolve().parents[3]
os.environ['MPLCONFIGDIR']=str(Path('.runtime').resolve())
import pandas as pd, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def read(p): return pd.read_csv(p,float_precision='round_trip')
def save(name,rows):
    df=pd.DataFrame(rows)
    df.to_csv(name+'.csv',index=False)
    return df
src=root/'tasks/NB011/candidate'
fuel=root/'tasks/NB006-loading/candidate'
spec=root/'management/notebook-06-handover.md'
h=read(src/'handoff06.csv')
i=read(src/'installed.csv').set_index('ap')
v=read(src/'inverse.csv').set_index('ap')
rig=h[h.group.notna()]
a=rig[rig.group=='anchors'].set_index('ap')
S=16.16512896
nan=np.nan
C= pd.DataFrame([
['C1',.8,1.357,2,2,0,.5,15,2,.02],
['C2',1.6,2.718,2,1,0,1,10,4,.1],
['C3',3,5.159,4,1,5,3,50,12,1],
['C4',0,0,nan,nan,0,0,0,0,0],
['C5',2.65,5.3,nan,nan,nan,nan,nan,nan,nan]],
columns='design dm moment_delta N ratio hold aux event rate counts'.split()).set_index('design')
C['rest']= ['biased']*4+['stock']
C['bus']=C.hold+C.aux+C.event*C.rate/3600
C['source']='handover §6 kg kg·m drives ratio W W J /h aircraft counts'
def B01():
    files=[src/x for x in ['report.md','handoff06.csv','installed.csv','inverse.csv']]+[spec,fuel/'parameters.csv',fuel/'trajectories.csv',root/'tasks/NB010/candidate/installed901.csv']
    hashes=save('sources',[dict(file=str(p.relative_to(root)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files])
    assert hashes.sha256[1]=='718347ebd6e035047c8631aa07b968a783a750f65d8cbcba9d591df124d384c2'
    rows=[]
    for n,line in enumerate(spec.read_text(encoding='utf8').splitlines(),1):
        if line.startswith('#'): section=line
        if line.startswith('|') and '---' not in line:
            fields=[x.strip() for x in line.strip('|').split('|')]
            rows.append(dict(line=n,section=section,input=fields[0],values_basis_scope=' | '.join(fields[1:]),authority='D030' if fields[0].startswith('06-') else 'supporting only, see §2',raw=line))
    save('assumptions',rows)
    save('input_map',[dict(input=key,unit=unit,locator=loc,classification=cls,use=use)
        for key,unit,loc,cls,use in [
        ('state kg cg_m','kg m','installed.csv / ap','U','unchanged loading'),
        ('W_per_count q_Pa TAS_ms','W/count Pa m/s','handoff06.csv / group anchors','U','all surface charges'),
        ('signed_W fixed_W Qact','W W J/eta','inverse.csv / ap','U conditional','C1-C4 and zero_ref'),
        ('remaining_before_electric_W','W','installed.csv / ap','U achieved','C5 only'),
        ('mass_cost_W / 2.65','W/kg','installed.csv / ap','D transfer X','2 m secant, biased transfer'),
        ('F and gain','W','handoff06.csv / group state','U requested','rigid comparisons'),
        ('loading limits','kg m','NB006 parameters T004-E11:13 and 17:20','P D019','airborne limits, ramp mass only'),
        ('fuel','kg m s','NB006 trajectories / id, T004-E07 E36:38','U D019','reconstructed only'),
        ('area','m2','NB011 report D002 16.16512896','U','aircraft count'),
        ('C1 C2 C3','see configurations','handover 4.2-5 and 6','P drive mass, A equipment, X surfaces','D030 D E H I with supporting assumptions'),
        ('C4','kg kg m','handover 6','R','zero mass and moment separately assumed'),
        ('C5','kg kg m','handover 6','U','D030 F'),
        ('extra tracking and other shaft','W','NB012 conditional zero','A','optimistic omission, missing physical bounds'),
        ('sweeps','see grid rows','handover 8','X','one or two factors, paired differences')]])
    return save('configurations',C.reset_index())
def B02():
    assert sorted(h.source.value_counts())==[6,30,54,60,2688]
    assert h[h.source.str.startswith('NB010/handoff05')].achieved.count()==4
    assert not h.duplicated('state scenario basis hardware fixed command_eta achieved'.split()).any()
    idx=h.copy()
    idx.insert(0,'record',np.arange(len(h))+1)
    idx['embedded']=idx.source.map(dict(zip(
        ['NB010/handoff06 + installed901','NB010/handoff05 + installed901','NB011/solves + D019','NB011/bias','NB009/handoff04 + NB011/sets'],
        ['secant and converted continuous','request or achieved per status','rigid retrim','inverse elastic retrim','sampled rigid'])))
    save('records',idx)
    assert idx.embedded.notna().all()
    assert i.state.equals(v.state) and all(i.state==a.state)
    np.testing.assert_allclose(i.fixed_W-i.installed_W,i.remaining_before_electric_W)
    np.testing.assert_allclose(v.fixed_W-v.installed_W,v.signed_W)
    assert v.signed_W.isna().tolist()==[False]*4+[True,False]
    save('opportunity',rig.assign(group=np.where(rig.ap==6,'supplement',rig.group)).groupby('group').gain_W.agg(['size','mean','max']).reset_index())
    return save('bases',pd.DataFrame(dict(state=i.state,rigid=a.gain_W,sampled=i.gross_W,mass=i.mass_cost_W,tracking=i.tracking_cost_W,C5=i.remaining_before_electric_W,C4=v.signed_W)).reset_index())

M=1088.621688
def loading(m,x,dm,moment_delta,ramp=False):
    mass=m+dm
    if mass<=0: raise ValueError('mass')
    cg=(m*x+moment_delta)/mass
    room=(1091.79683459 if ramp else M)-mass
    lo=.889+.1143*max(0,(mass-884.5051215)/(M-884.5051215))
    front,back=(nan,nan) if ramp else (cg-lo,1.20142-cg)
    return dict(kg=mass,cg=cg,room=room,front=front,back=back,load_ok=min(room,front,back)>=-1e-9)
def budget(b,k,w,m=0,d=0,continuous=0,E=0,rate=0,p=.75,g=.55,tracking=0,other=0):
    if not (0<p<=1 and 0<g<=1 and w>0 and E>=0 and rate>=0): raise ValueError('domain')
    motion=E*rate/3600
    bus=continuous+motion
    useful=b-(k*m if m else 0)-w*d-tracking
    shaft=useful/p-bus/g-other
    cap=g*(useful/p-other)
    head=cap-continuous
    dwell=(0 if head>=0 else np.inf) if E==0 else (E/head if head>0 else np.inf)
    return dict(B0=b,K=k,W_count=w,dm=m,counts=d,continuous=continuous,event=E,rate=rate,
        motion=motion,Pbus=bus,Buse=useful,Bshaft=shaft,Ruse=p*shaft,
        max_avg_bus=cap,max_continuous=cap-motion,max_motion=head,
        max_J=head*3600/rate if rate else nan,min_s=dwell if np.isfinite(head) else nan,
        max_kg=(b-tracking-w*d-p*(bus/g+other))/k if k>0 else nan,
        max_count=(useful+w*d-p*(bus/g+other))/w)
def base(j):
    return v.at[j,'signed_W'],i.at[j,'mass_cost_W']/2.65,a.at[j,'W_per_count']
def load(j,m,moment): return loading(i.at[j,'kg'],i.at[j,'cg_m'],m,moment)
def B03():
    parts=[line.split('|')[1:6] for line in spec.read_text(encoding='utf8').splitlines()[155:164]]
    ledger=[]
    for n,c in enumerate(['C1','C2','C3'],1):
        for row in parts:
            mass=float(row[n])
            ledger.append(dict(design=c,part=row[0],kg=mass,arm=float(row[4]),moment=mass*float(row[4])))
    totals=save('components',ledger).groupby('design')[['kg','moment']].sum()
    np.testing.assert_allclose(totals,C.iloc[:3][['dm','moment_delta']])
    rows=[]
    for j in i.index:
        def add(m,moment,case,shift):
            z=budget(*base(j),m=m)
            rows.append(dict(ap=j,case=case,drive_shift=shift,moment_delta=moment,changed_arm=abs(moment-2*m)>1e-9,
                transferred_rest=True,extrapolated=m>2.65,**z,**load(j,m,moment)))
        for m,x in product([0,.05,.10,.25,.5,.75,.8,1,1.6,2,2.65,3],[1.8,2,2.2]):
            add(m,m*x,str(x),0)
        for c in totals.index:
            for shift in [-.05,0,.05]:
                add(C.at[c,'dm'],C.at[c,'moment_delta']+.095*C.at[c,'N']*shift,c,shift)
    assert not any(r['load_ok'] for r in rows if r['ap']>=5 and r['dm']>0)
    return save('mass',rows)
def B04():
    rows=[dict(ap=j,**budget(*base(j),continuous=x,E=10,rate=4)) for j,x in product(i.index,[0,.1,.25,.5,1,2,3,5,10,20,50])]
    assert len(rows)==66 and rows[0]['motion']==1/90
    return save('electric',rows)
def B05():
    rows=[]
    for j,d in product(i.index,[0,.001,.005,.01,.02,.05,.1,.2,.5,1,2,5]):
        area=S*d*1e-4
        force=area*a.at[j,'q_Pa']
        W=force*a.at[j,'TAS_ms']
        assert abs(W-base(j)[2]*d)<1e-7
        rows.append(dict(ap=j,CD=d*1e-4,area_m2=area,section=area/5.94579,patch=area/1.78372,N=force,W=W,**budget(*base(j),d=d)))
    return save('drag',rows)
def B06():
    rows=[dict(ap=j,**budget(*base(j),continuous=1,E=e,rate=f)) for j,e,f in product(i.index,[0,1,5,10,25,50,100,250],[0,1,2,4,12,60])]
    save('movement',rows)
    ops=[]
    for t in read(fuel/'trajectories.csv').itertuples():
        initial=3.3+7*(t.hours+.75)
        burned={'ramp':0,'takeoff':1.1}.get(t.phase,3.3+7*t.seconds/3600)
        gal=initial-burned
        assert abs(gal-t.gal)<1e-7
        for c,r in C.iterrows():
            ops.append(dict(id=t.id,phase=t.phase,h=t.hours,seconds=t.seconds,design=c,initial_gal=initial,
                gal=gal,reserve_kg=5.25*6*.45359237,**loading(t.kg,t.cg_m,r.dm,r.moment_delta,t.phase=='ramp')))
    save('fuel',ops)
    events=[]
    for hours,c,f,ret in product([1,2,3],C.index,[0,1,4,12,60],[0,1]):
        r=C.loc[c]
        n=1+hours*f+ret
        J=(r.hold+r.aux)*hours*3600+n*r.event
        events.append(dict(hours=hours,design=c,recurring_h=f,return_event=ret,events=n,bus_J=J,
            mean_W=J/(hours*3600),interval_s=3600/f if f else nan))
    return save('operations',events)


def scenarios():
    for j in i.index:
        for c in ['C5','C4','zero_ref','C1','C2','C3']:
            r=C.loc['C2' if c=='zero_ref' else c]
            m,Mx=(0,0) if c=='zero_ref' else (r.dm,r.moment_delta)
            limits=load(j,m,Mx)
            if c=='C5':
                b=i.at[j,'remaining_before_electric_W']
                z=dict(B0=b,Buse=b,Ruse=b,dm=m,W_count=base(j)[2])
                fixed=i.at[j,'fixed_W']
            else:
                z=budget(*base(j),m,r.counts,r.hold+r.aux,r.event,r.rate)
                z['before_mass_tracking']=z['Ruse']+z['K']*m
                fixed=v.at[j,'fixed_W']
            yield dict(ap=j,design=c,state=i.at[j,'state'],role=i.at[j,'research'],fixed_W=fixed,moment_delta=Mx,
                basis='sampled achieved only' if c=='C5' else 'biased inverse equivalent useful',
                borrowed_secant=c in ['C1','C2','C3'],extrapolated=c=='C3',**limits,**z)
def contours():
    axes=['mass (kg)','mean bus (W)','aircraft counts']
    for u,t in [(0,1),(0,2),(1,2)]:
        fig,axs=plt.subplots(4,5,figsize=(16,10),layout='constrained')
        for row,c in enumerate(['C4','C1','C2','C3']):
            r=C.loc[c]
            vals=[r.dm,r.bus,r.counts]
            k=3-u-t
            for ax,j in zip(axs[row],[1,2,3,4,6]):
                b,s,w=base(j)
                xx,yy=np.meshgrid(*[np.linspace(0,max([1.25,10,.09][l],vals[l]*1.1),151) for l in [u,t]])
                xyz=vals.copy()
                xyz[u],xyz[t]=xx,yy
                m,bus,d=xyz
                Z=b-s*m-.75/.55*bus-w*d
                ax.contourf(xx,yy,Z,levels=[-1000,0,100],colors=['#f6ded4','#94d7c9'])
                if j==6 and (k!=0 or m>0):
                    ax.contourf(xx,yy,np.broadcast_to(m,Z.shape)>0,[.5,1.5],colors='none',hatches=['///'])
                for level in [-5,0,5]:
                    if Z.min()<level<Z.max():
                        ax.contour(xx,yy,Z,[level],colors='#163954',linestyles='--' if level else '-',linewidths=1.25)
                ax.scatter(vals[u],vals[t],color='#11253d',s=40,clip_on=False,zorder=5)
                if not row: ax.set_title('AP'+str(j)+(' supplement' if j==6 else ''))
                if not ax.get_subplotspec().colspan.start: ax.set_ylabel(f'{c}   |   {vals[k]:.4g} held\n'+axes[t])
                if row==3: ax.set_xlabel(axes[u])
        fig.suptitle('Biased inverse   /   held axis = '+axes[k]+'   •   green positive, clay deficit, hatch overweight\nSolid zero, dashed ±5 W where crossed   •   dot = row design   •   AP5 unresolved, C5 separate basis',fontsize=14)
        fig.savefig(f'joint{u}{t}.png',dpi=125)
        plt.close(fig)
def B07():
    df=save('signed',scenarios())
    assert df.query("design=='zero_ref'").Ruse.dropna().lt(0).all()
    contours()
    return df.pivot(index='ap',columns='design',values='Ruse')
def B08():
    rows=[]
    for j,c in product(i.index,['C1','C2','C3']):
        r=C.loc[c]
        q=abs(v.at[j,'Qact'])
        delta=abs(v.at[j,'target']-v.at[j,'rest'])
        for ratio,share,loss,extra in product([.5,1,2,4],[1,1.25,1.5],[.6,.8,.95],[0,5,20]):
            arm=ratio*1.6256
            ideal=q/(arm*r.N)
            F=ideal*share/loss+extra
            travel=arm*delta
            rows.append(dict(ap=j,design=c,N=r.N,ratio=ratio,nominal_ratio=ratio==r.ratio,
                share=share,link=loss,extra_N=extra,ideal_N=ideal,peak_N=F,lift_ok=F<=300,
                static_screen=F<=500,retention='unverified',stroke_m=travel,local_ok=travel<=.05,
                full_m=.02*arm,full_ok=.02*arm<=.05,fastest_s=travel/.0048,
                command_stroke_m=arm*abs(v.at[j,'command']-v.at[j,'rest']),
                time_150N_s=travel/.0034,time_250N_s=travel/.0025,
                duty_floor=travel/.0048*r.rate/3600,within_2s_possible=travel<=.0096,
                resolution_eta=.0003/arm,play_exceeds_change=.0003/arm>delta,diagnostic=j==5))
    df=save('drive',rows)
    assert df.lift_ok.all()
    errors=[]
    for j,ka,dr,ratio,dx in product(i.index,[1e4,1e5,1e6],[-.0005,-.0002,0,.0002,.0005],[.5,1,2,4],[0,.0001,.0003,.0005]):
        q=v.at[j,'Qact']-305.118*dr
        errors.append(dict(ap=j,ka=ka,rest_shift=dr,ratio=ratio,error_m=dx,eta_error=dx/(ratio*1.6256),
            frozen_shape_Q=q,command=v.at[j,'target']+q/ka,preload_change=-305.118*dr,
            frozen_load_gain=ka/(ka+305.118),diagnostic=j==5))
    save('command',errors)
    energy=[]
    for c,amps,dc,sec,f in product(['C1','C2','C3'],[.1,.2,.6],[.8,.9,.95],[.5,2,5,10],[1,2,4,12,60]):
        r=C.loc[c]
        W=12*r.N*amps/dc
        energy.append(dict(design=c,A=amps,dc=dc,s=sec,f=f,moving_W=W,event_J=W*sec,
            peak_screen_W=W+r.aux+r.hold,stall_only_W=12*r.N/dc,duty=f*sec/3600,duty_ok=f*sec<=720,
            min_cycle_s=sec/.2,allocated_J=r.event))
    save('current',energy)
    save('retention',[dict(design=c,ap=j,total_hold_W=hold,aux_W=aux,
        Ruse=budget(*base(j),r.dm,r.counts,hold+aux,r.event,r.rate)['Ruse'])
        for c,r in C.iloc[:3].iterrows() for j in i.index
        for hold,aux in [(x*r.N/2,r.aux) for x in [0,1,5,20]]+[(r.hold,x) for x in [.25,1,3]]])
    return df.query('nominal_ratio and share==1.25 and link==.8 and extra_N==5')
def B09():
    rows=[]
    for z in scenarios():
        if z['design']=='C5': continue
        j=z['ap']
        n=float(a.at[j,'case'].split('-')[-1])/60
        V=a.at[j,'TAS_ms']
        for p,g in product([.6,.7,.75,.8,.9],[.4,.5,.55,.6,.7]):
            shaft=z['Buse']/p-z['Pbus']/g
            rows.append(dict(ap=j,design=z['design'],p=p,g=g,J=V/n/1.905,J_repair=V/n/1.8796,
                Bshaft=shaft,Ruse=p*shaft,historical_half=z['Buse']-.5*z['Pbus'],historical_one=z['Buse']-z['Pbus']))
    out=save('efficiency',rows)
    assert len(out)==750
    return out.groupby('design').Ruse.agg(['min','max'])


def sign(lo,hi):
    if pd.isna(lo) or pd.isna(hi): return 'missing'
    if lo>0: return 'positive'
    if hi<0: return 'negative'
    return 'break-even' if lo==hi==0 else 'sign-sensitive'
def B10():
    eff=read('efficiency.csv')
    rows=[]
    for z in scenarios():
        j,c=z['ap'],z['design']
        y=eff[(eff.ap==j)&(eff.design==c)].Ruse
        if c=='C5': y=pd.Series([z['Buse']])
        for e in [0,.01,.1,.25,.5,1,2,5,10,20]:
            lo,hi=y.min()-e,y.max()+e
            rows.append(dict(ap=j,design=c,stress_W=e,low=lo,nominal=z['Ruse'],high=hi,
                outcome=sign(lo,hi),physical_bound=nan,loading=z['load_ok']))
    df=save('stress',rows)
    assert df.query('stress_W==0 and design=="C1" and ap==1').outcome.item()=='negative'
    structural=[]
    for E,t in product([15.2,18.6,20.46],[.0018,.002,.0022]):
        EI=E*1e9*.025*t**3/12
        structural.append(dict(GPa=E,t_m=t,EI=EI,k=305.118*EI/.31,kg=.53254656*t/.002))
    save('spine',structural)
    save('skin',[dict(mm=t,E_MPa=E,kg=1.94240356*t/.5,
        secant_only=2150*t/.5*E/4.56,shared_delta=0,unshared_increment=1.94240356*(t/.5-1))
        for t,E in product([.5,1,1.5],[2.28,4.56,9.12])])
    save('reinforcement',[dict(span_factor=x,chord_factor=y,added_kg=nan,status='mass and response unknown') for x,y in product([1,5],repeat=2)])
    save('response',[dict(EI=ei,GJ=gj,eccentricity=x,bending_scale=1e7/ei,lift_twist_scale=x/.1*1e6/gj)
        for ei,gj,x in product([5e6,1e7,2e7],[5e5,1e6,2e6],[.05,.1,.2])])
    fig,axs=plt.subplots(1,3,figsize=(13,4),layout='constrained')
    for ax,c in zip(axs,['C4','zero_ref','C1']):
        for e,color in [(20,'#c8dcde'),(5,'#35858a'),(0,'#15395b')]:
            sub=df[(df.design==c)&(df.stress_W==e)]
            ax.vlines(sub.ap,sub.low,sub.high,color=color,lw=12-3*[20,5,0].index(e),label=f'±{e} W')
        ax.scatter(sub.ap,sub.nominal,color='#922f17',zorder=3)
        ax.axhline(0,color='black',lw=.8)
        ax.set(xticks=range(1,7),title=c,xlabel='AP   /   5 missing, 6 supplementary')
    axs[0].set_ylabel('Equivalent useful margin (W)')
    axs[2].legend()
    fig.suptitle('Efficiency corners plus paired stress   •   C1 at AP6 overweight   •   dots nominal')
    fig.savefig('stress.png',dpi=140)
    plt.close(fig)
    return df[df.stress_W==5].pivot(index='ap',columns='design',values='outcome')
def B11():
    rows=[]
    for t in rig.itertuples():
        rows.append(dict(state=t.state,design='rigid '+t.group,margin=t.gain_W,fixed_W=t.fixed_W,mesh=t.mesh_resolution_W,
            mesh_clear=t.gain_W>t.mesh_resolution_W,ap=t.ap))
    for z in scenarios():
        rows.append(dict(state=z['state'],design=z['design'],margin=z['Ruse'],fixed_W=z['fixed_W'],ap=z['ap']))
    for r in rows:
        r.update(positive_ceiling=r['margin'],sign_ceiling=abs(r['margin']),percent=100*r['margin']/r['fixed_W'],resolved=False)
    assert len(rows)==66
    return save('resolution',rows)
def B12():
    rows=[]
    for z in read('resolution.csv').to_dict('records'):
        for tau in [0,1,2,3,5]:
            req=tau*z['fixed_W']/100
            gap=z['margin']-req
            rows.append(dict(**z,target_pct=tau,target_W=req,strict_ceiling_W=gap,
                nominal_target=sign(gap,gap),claim='unresolved'))
    df=save('targets',rows)
    assert not (df.query('target_pct>0').strict_ceiling_W>0).any()
    return df.groupby(['target_pct','nominal_target']).size().unstack()

def B13():
    from verify import run
    return run()

def B14():
    stress=read('stress.csv')
    matrix=[]
    for z in scenarios():
        j,c=z['ap'],z['design']
        ss=stress[(stress.ap==j)&(stress.design==c)].set_index('stress_W')
        out=dict(**z,hardware='MISSING EVIDENCE',physical='unresolved' if z['load_ok'] else 'infeasible',
            nominal=sign(z['Ruse'],z['Ruse']),evidence_complete=False,
            reason='P10/P12 unresolved' if j==5 and c!='C5' else 'overweight' if not z['load_ok'] else 'retention, pressure, path, validation open')
        for e in [0,5,20]:
            for col in ['low','high','outcome']: out[col+str(e)]=ss.at[e,col]
        for pct in [0,1,2,3,5]:
            gap=z['Ruse']-pct*z['fixed_W']/100
            out['target_'+str(pct)]=sign(gap,gap)
        matrix.append(out)
    df=save('decision',matrix)
    assert len(df)==36 and (df.physical=='infeasible').sum()==8
    fig,ax=plt.subplots(figsize=(9,4),layout='constrained')
    x=np.arange(4)
    for n,c in enumerate(['C1','C2','zero_ref']):
        d=df[(df.design==c)&(df.ap<=4)]
        ax.bar(x+(n-1)*.24,d.Ruse,width=.22,label=c,color=['#207973','#244368','#cb743c'][n])
    ax.set(xticks=x,xticklabels=['AP1','AP2','AP3','AP4'],ylabel='Equivalent useful margin (W)',title='Reference penalties alone exceed the zero-mass gain')
    ax.axhline(0,color='k',lw=.8)
    ax.legend(ncol=3,loc='lower left')
    fig.savefig('margin.png',dpi=150)
    plt.close(fig)
    return df.pivot(index='ap',columns='design',values='nominal')
def limits_and_controls():
    rows=[]
    for z in scenarios():
        c,j=z['design'],z['ap']
        if c=='C5': continue
        arm=z['moment_delta']/z['dm'] if z['dm'] else 2
        limit=min(M-i.at[j,'kg'],i.at[j,'kg']*(1.20142-i.at[j,'cg_m'])/(arm-1.20142))
        assert load(j,limit,arm*limit)['load_ok']
        rows.append(dict(ap=j,design=c,arm=arm,loading_cap=limit,power_cap=z['max_kg'],
            joint_cap=np.minimum(z['max_kg'],limit),hardware='unresolved',
            max_slope=z['before_mass_tracking']/z['dm'] if z['dm'] else nan,
            additional_tracking_ceiling=z['Ruse'],drag_only=z['B0']-z['counts']*z['W_count'],
            electricity_only=z['B0']-.75/.55*z['Pbus']))
    save('intersection',rows)
    ctrl=[]
    for t in rig[rig.group=='mass'].itertuples():
        for c,r in C.iloc[:4].iterrows():
            ctrl.append(dict(state=t.state,design=c,kg=t.state_mass_kg,rigid=t.gain_W,mesh=t.mesh_resolution_W,
                before_mass_tracking=t.gain_W-t.W_per_count*r.counts-.75/.55*r.bus,
                **{'loading':loading(t.state_mass_kg,t.cg_m,r.dm,r.moment_delta)['load_ok']}))
    return save('controlled',ctrl)
def supporting():
    save('assemblies',[dict(design=c,shared_kg=2.47495012,gross_kg=2.47495012+r.dm,
        documented_removal=0,actual_removed=nan,net_stock_if_no_removal=2.47495012+r.dm,
        adaptive_minus_fixed=r.dm,delta_moment=r.moment_delta) for c,r in C.iloc[:3].iterrows()])
    save('transmission',[dict(motor=m,screw=t,link=l,dc=d,total=m*t*l*d,bus_J_per_positive_J=1/(m*t*l*d))
        for m,t,l,d in product([.3,.5,.7],[.2,.4,.6],[.6,.8,.95],[.8,.9,.95])])
    duty=[]
    for z in read('operations.csv').itertuples():
        if z.design not in ['C1','C2','C3']: continue
        for sec in [.5,2,5,10]:
            duty.append(dict(design=z.design,hours=z.hours,events=z.events,return_event=z.return_event,
                recurring=z.recurring_h,sec=sec,total_s=sec*z.events,duty=sec*z.events/(3600*z.hours),
                periodic_ok=not z.recurring_h or 5*sec<=z.interval_s,burst_schedule='unverified'))
    save('duty',duty)
    return read('current.csv').groupby('design').moving_W.agg(['min','max'])
