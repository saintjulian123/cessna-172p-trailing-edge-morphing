from grid import *
def install():
    c,p,d,r,s=inputs()
    t=d.loc[:4]
    assert d.mass_eligible.tolist()==[True]*4+[False]*2
    close(d.headroom_kg,1088.621688-d.kg-2.65)
    close(t.kg_loaded,t.kg+2.65)
    close(t.cg_loaded,(t.kg*t.cg_m+5.3)/t.kg_loaded)
    close(t.Qact,1e5*(t.adaptive-t.achieved))
    chord=1.6256
    K=2*(18.6e9*.025*.002**3/12)*4.8*chord**2*4.5/(.3*chord)**3
    close(K*t.achieved-t.Qair-t.Qact,t.residual_J)
    close(t.residual_J.abs()/t[['Qair','Qact']].abs().max(axis=1).clip(lower=1),t.norm)
    close(d.gross_W-d.mass_cost_W,d.at_command_W)
    close(t.fixed_W-t.installed_W,t.remaining_before_electric_W)
    close(t.at_command_W-t.tracking_cost_W,t.remaining_before_electric_W)
    close(t.remaining_before_electric_W,[-20.31,-40.17,-42.21,-54.56],.005)
    checks=[]
    for k,limit in dict(trim_res=1e-6,norm=1e-6,dt=1e-5,P10=.01,P11=.01,P12=.01,cl_error=.002,cm_error=.001,virtual=.001).items():
        for i,v in t[k].items():
            checks.append(dict(ap=i,check=k,observed=v,limit=limit,ratio=abs(v)/limit,unit='deg' if k=='dt' else '1',passed=abs(v)<=limit))
    save(pd.DataFrame(checks),'balance')
    assert all(q['passed'] for q in checks)
    modes=read(root/'tasks/NB901/candidate/integrated/analytic_modes.csv')
    assert len(modes)==180 and modes.model.nunique()==2
    modes['screen']=(modes.largest<0)&modes.short.between(.3,2)&(modes.phugoid>=.04)
    save(modes,'damping')
    z=c.merge(r,left_on=['ap','e'],right_on=['ap','requested'],suffixes=('','_05'),validate='1:1')
    z['trim_ratio']=z.res/1e-6
    z['static_screen']=(z.SM>=.05)&(z.CLa>0)&(z.Cma<0)&(z.Cmde<0)&(z.err<=.02)&(z.up>0)&(z.down>0)&z.de.between(-22.4,18.4)&z.monotone.eq(True)
    z['reason']=z.status+' / pressure unaccepted / '+z.modal_checked.map({True:'rigid modal only',False:'missing modal and authority'})
    save(z,'rejections')
    d['tracking_eta']=d.achieved-d.adaptive
    d['moment_kgm']=d.kg*d.cg_m+5.3
    d['payload_shortfall_kg']=(-d.headroom_kg).clip(lower=0)
    d['bias_delta_Qact_J']=K*.005
    d['bias_note']='rest -0.005 at unchanged shape and air load only, requires new equilibrium and path proof'
    save(d.reset_index(),'installed')
    keys=['ap','conversion','kg','continuous_W','moves_h']
    assert not s.duplicated(keys).any()
    y=d.loc[s.ap].reset_index()
    close(s.gross_W,y.gross_W)
    close(s.stock_W,c[c.e==0].set_index('ap').loc[s.ap].useful_W)
    close(s.marginal_W_kg,y.mass_cost_W/2.65)
    rem=s.gross_W-s.kg*s.marginal_W_kg-s.conversion*s.continuous_W
    close(s.joint_remaining_W,rem)
    close(s.joint_drag_N,rem.clip(lower=0)/s.V)
    close(s.joint_move_J,3600*rem.clip(lower=0)/s.conversion/s.moves_h)
    assert (s.extrapolated==(s.kg>2.65)).all() and (s.mass_headroom_ok==(s.kg<=y.headroom_kg+2.65+1e-8)).all()
    s['source']='NB010/handoff06 + installed901'
    s['scenario']='elastic secant'
    s['hardware']='stock rest / mass sensitivity at 2 m'
    s['support']=np.select([~s.mass_headroom_ok,s.extrapolated],['overweight','extrapolated'],'scenario only')
    s['signed_W']=rem
    u=r.merge(d.reset_index()[['ap','fixed','headroom_kg','fixed_W']].rename(columns={'fixed':'comparator_eta'}),on='ap')
    u['source']='NB010/handoff05 + installed901'
    u['scenario']='request '+u.requested.astype(str)
    u['hardware']='2.65 kg at 2 m / stock rest'
    u['adaptive']=u.requested
    u['fixed']=u.comparator_eta
    u['signed_W']=u.remaining_before_electric_W
    u['support']=u.status
    u['kg']=2.65
    s['scenario']=s.scenario+' '+s[keys[1:]].astype(str).agg('/'.join,axis=1)
    h=pd.concat([s,u],ignore_index=True)
    h['pressure_accepted']=False
    h['comparator']='NB901 sampled fixed elastic'
    h['basis']='useful W fixed minus alternative'
    h['uncertainty']='combined unresolved'
    h['feasibility']='unverified'
    h.loc[h.support=='overweight','feasibility']='rejected'
    h['net_shaft_W']=np.nan
    h['electrical_W']=np.nan
    save(h,'baseline06')
    back=read('baseline06.csv')
    assert len(back)==2748 and not back.duplicated(['state','scenario']).any() and not back.release.any()
    close(back.signed_W,h.signed_W,0)
    assert (back.signed_W<0).sum()>4
    return d[['rigid_gain_W','gross_W','mass_cost_W','tracking_cost_W','remaining_before_electric_W','status']]
if __name__=='__main__': print(install())
