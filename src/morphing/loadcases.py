"""D019 longitudinal screen. SI throughout except explicitly named display units."""
from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.optimize import linprog

from .loading import change, limits, si
from .cruise import conditions, inputs
from .geometry import rows

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'tasks/NB006-loading/results'


def approved_loads(root):
    grants = rows(root, 'management/approvals.csv')
    data = rows(root, 'data/approved/parameters.csv')
    by_id = {r['parameter_id']: r for r in data}
    numbers = [*range(1, 11), 14, 15, 16, *range(22, 26), *range(27, 31), *range(33, 38)]
    ids = [f'T004-E{i:02}' for i in numbers]
    grant, = [r for r in grants if r['task']=='NB006' and r['item']=='LOADCASES']
    if (grant['decision_id'], grant['status'], sorted(grant['parameters'].split())) != ('D019','APPROVED',ids):
        raise ValueError('D019 approval mismatch')
    if sorted(r['parameter_id'] for r in data if r['decision_id']=='D019') != ids:
        raise ValueError('D019 membership mismatch')
    units = ['m']*10 + ['kg']*7 + ['kg m']*2 + ['kg/m3','m3','kg','kg','s','m3','m3']
    for key, unit in zip(ids+['T003-13','T003-14'], units+['kg','kg m'], strict=True):
        r = by_id[key]
        if key.startswith('T003'):
            expected = ('D003','T003','M02','T003-P')
        else:
            expected = ('D019','NB006','LOADCASES','T004-C' if key in ('T004-E33','T004-E34') else 'T004-P')
        if (tuple(r[k] for k in ('decision_id','task','item','source_id')) != expected
            or (r['approval'],r['verdict'],r['si_units']) != ('APPROVED','PASS',unit)
            or not 0 < float(r['si_value']) < np.inf):
            raise ValueError(f'Invalid loading input {key}')
    return pd.DataFrame([by_id[k] for k in ids]), float(by_id['T003-13']['si_value']), float(by_id['T003-14']['si_value'])


ledger, M0, J0 = approved_loads(ROOT)
p = dict(zip(ledger.name, ledger.si_value.astype(float)))
lim = limits(ROOT)
GAL = si(1,'gallon','m^3')
K = GAL*p['fuel_conversion']
FULL = p['usable']*p['fuel_conversion']
RATE = inputs(ROOT)['ISA-6000-2400-F'][1]*p['fuel_conversion']
RES = RATE*p['reserve']
GROUND, CLIMB = [p[k]*p['fuel_conversion'] for k in ('start_taxi_takeoff','climb')]

SEATS = ['P'+''.join(c) for n in range(4) for c in combinations('FLR',n)]
NAMES = list('PFLR')+['bag1','bag2','fuel']
EPS = 1e-7
BAG = np.array([0,0,0,0,1,1,0])
AFT = lim.aft

def stations(front):
    if front not in ('front','front_min','front_max'):
        raise ValueError('station')
    return np.array([p[k] for k in (front,front,'rear','rear','area1','area2','fuel')])

def bounds(seat, fuel, clothes=0):
    lo,hi = fuel
    if seat not in SEATS or not 0<=lo<=hi<=FULL+EPS or not 0<=clothes<np.inf:
        raise ValueError('seats, fuel or clothing')
    return [(p['female_P05']+clothes,p['male_P95']+clothes) if s in seat else (0,0)
            for s in 'PFLR']+[(0,p['area1_max']),(0,p['area2_max']),(lo,hi)]

def margins(m,j):
    if not np.isfinite([m,j]).all() or m<=0:
        raise ValueError('mass or first moment')
    if m <= lim.takeoff:
        return np.array(lim.margins("takeoff",m,j/m))
    f = lim.low+(lim.high-lim.low)*max(0,(m-lim.knee)/(lim.takeoff-lim.knee))
    return np.array([lim.takeoff-m,j/m-f,AFT-j/m])

def audit(x,seat,fuel,front='front',clothes=0,target=None):
    """Independent direct component sums including actual zone and occupant limits."""
    x=np.asarray(x,float)
    if x.shape!=(7,) or not np.isfinite(x).all():
        raise ValueError('manifest')
    b=np.array(bounds(seat,fuel,clothes))
    m=M0+sum(x)
    j=J0+(x[0]+x[1])*p[front]+(x[2]+x[3])*p['rear']+x[4]*p['area1']+x[5]*p['area2']+x[6]*p['fuel']
    residuals=dict(lower_kg=max(0,max(b[:,0]-x)),upper_kg=max(0,max(x-b[:,1])),
                   baggage_kg=max(0,x[4]+x[5]-p['combined_max']),
                   balance_kg=0 if target is None else abs(m-target))
    if max(residuals.values())>EPS:
        raise ValueError(residuals)
    mm,jj,_=change(M0,J0,zip(x,stations(front)))
    if abs(mm-m)>EPS or abs(jj-j)>EPS:
        raise ArithmeticError('independent sums')
    return dict(kg=m,J_kgm=j,cg_m=j/m,**dict(zip(NAMES,x)),**residuals,
                **dict(zip(['room_kg','forward_m','aft_m'],margins(m,j))))

def solve(seat,fuel,front='front',clothes=0,target=None,sign=1):
    """Mass projection endpoints or moment extrema. Check forward limit after mass projection."""
    a=stations(front)
    A=[BAG,a-AFT,np.ones(7)]
    b=[p['combined_max'],AFT*M0-J0,lim.takeoff-M0]
    eq={}
    if target is not None:
        f=-margins(target,0)[1]
        A.append(-a)
        b.append(J0-target*f)
        eq=dict(A_eq=[np.ones(7)],b_eq=[target-M0])
    r=linprog(sign*(np.ones(7) if target is None else a),A_ub=A,b_ub=b,
              bounds=bounds(seat,fuel,clothes),method='highs',**eq)
    if r.status==2:
        return None
    if not r.success:
        raise RuntimeError(r.message)
    row=audit(r.x,seat,fuel,front,clothes,target)
    if min(row[k] for k in ('room_kg','forward_m','aft_m')) < -EPS:
        raise ArithmeticError(('projection needs forward refinement',seat,row))
    return row

def union(intervals):
    result=[]
    for lo,hi in sorted(intervals):
        if lo>hi+EPS:
            raise ValueError('interval')
        if result and lo<=result[-1][1]+EPS:
            result[-1][1]=max(hi,result[-1][1])
        else:
            result.append([lo,hi])
    return result

def intersect(a,b):
    return union((max(l,u),min(h,v)) for l,h in a for u,v in b if max(l,u)<=min(h,v))

def installation(m,j,items):
    items=list(items)
    mm,jj,shift=change(m,j,items)
    return dict(net_kg=mm-m,net_kgm=jj-j,kg=mm,J_kgm=jj,cg_m=jj/mm,shift_m=shift,
                **dict(zip(['room_kg','forward_m','aft_m'],margins(mm,jj))))

def sample():
    ramp=(lim.ramp,p['ramp_index'])
    take=(lim.takeoff,p['takeoff_index'])
    x=[p['front_pair']/2]*2+[p['rear_pair']/2]*2+[p['area1_sample'],0,FULL]
    a=audit(x,'PFLR',(FULL,FULL))
    return pd.DataFrame([dict(phase=phase,kg=m,index_J=j,arm_J=q,index_cg=j/m,
                              arm_cg=q/m,delta_mm=1000*(q-j)/m)
        for phase,(m,j),q in [('ramp',ramp,a['J_kgm']),('takeoff',take,a['J_kgm']-p['ground_burn']*p['fuel'])]])

def requirement(seconds,rate=RATE):
    if not 0<seconds<np.inf or not 0<rate<np.inf:
        raise ValueError('duration or flow')
    return GROUND+CLIMB+rate*(seconds+p['reserve'])

def fuel_check(seconds,ramp,rate=RATE):
    need=requirement(seconds,rate)
    if not need-EPS<=ramp<=FULL+EPS:
        raise ValueError('reserve or capacity')
    return ramp-need


def save(name,data):
    table=pd.DataFrame(data)
    table.to_csv(OUT/(name+'.csv'),index=False)
    return table

def key(case,m,cg):
    return f'{case}/{m:.7f}/{cg:.9f}'

def generate():
    OUT.mkdir(parents=True,exist_ok=True)
    ledger.to_csv(OUT/'parameters.csv',index=False)
    save('sample',sample())
    refs=conditions(ROOT)[0]
    save('references',refs)
    ref=next(c for c in refs if c['case']=='ISA-6000-2400')
    assert abs(ref['flow_m3_s']*p['fuel_conversion']-RATE)<1e-10
    manifests=[]; rejects=[]; spans=[]; domains=[]; choices=[]; links=[]; states={}
    scenarios={'dry':(0,0),'half':(FULL/2,FULL/2),'full':(FULL,FULL),
               'free':(0,FULL),'reserve_floor':(RES,FULL),
               'forward':(FULL/2,FULL/2),'aft':(FULL/2,FULL/2),'clothed':(FULL/2,FULL/2)}
    def inputs(tag):
        return scenarios[tag],{'forward':'front_min','aft':'front_max'}.get(tag,'front'),2 if tag=='clothed' else 0
    def record(r,tag,s,kind):
        r.update(id=len(manifests),scenario=tag,seat=s,kind=kind)
        manifests.append(r)
        return r
    def ends(tag,s,m=None):
        fuel,front,d=inputs(tag)
        rs=[solve(s,fuel,front,d,m,sign) for sign in (1,-1)]
        if rs[0] is None:
            assert rs[1] is None
            low,high=bounds(s,fuel,d)[0]
            reason='CG or combined loading constraints'
            if m is not None:
                if m<M0+len(s)*low+fuel[0]-EPS: reason='below minimum payload'
                if m>M0+len(s)*high+p['combined_max']+fuel[1]+EPS: reason='above payload capacity'
            rejects.append(dict(stage='LP pair',scenario=tag,seat=s,kg=m,reason=reason))
            return
        for r,k in zip(rs,['min','max']):
            record(r,tag,s,('mass_' if m is None else 'cg_')+k)
        return rs
    projected={}
    for tag in scenarios:
        projected[tag]=[]
        for s in SEATS:
            pair=ends(tag,s)
            if pair:
                a,b=pair
                projected[tag].append((a['kg'],b['kg']))
                domains.append(dict(scenario=tag,seat=s,low=a['kg'],high=b['kg'],left=a['id'],right=b['id']))
        projected[tag]=union(projected[tag])
    save('domains',domains)
    common=intersect(intersect(projected['dry'],projected['half']),projected['full'])
    assert len(common)==1
    targets=np.linspace(*common[0],5)
    cache={}
    def section(tag,m):
        if (tag,m) not in cache:
            pairs=[r for s in SEATS if (r:=ends(tag,s,m))]
            intervals=union((a['cg_m'],b['cg_m']) for a,b in pairs)
            for l,h in intervals:
                spans.append(dict(scenario=tag,kg=m,lo=l,hi=h,target=m in targets))
            cache[tag,m]=pairs,intervals
        return cache[tag,m]
    for tag in scenarios:
        for m in targets: section(tag,m)
    for tag in ['free','half']:
        for m in np.linspace(projected[tag][0][0],lim.takeoff,65): section(tag,m)
    save('intervals',spans)
    shared=[[lim.low,AFT]]
    for m in targets:
        shared=intersect(shared,section('half',m)[1])
    if len(shared)!=1:
        raise ValueError('D019 shared CG mismatch')
    def add(r,experiment,conditions=refs):
        for c in conditions:
            ident=key(c['case'],r['kg'],r['cg_m'])
            if ident not in states:
                states[ident]=dict(state=ident,case=c['case'],kg=r['kg'],cg_m=r['cg_m'],
                    CL=c['CL_required']*r['kg']/c['kg'],research=c['research'],power=c['normal_power'])
            links.append(dict(state=ident,manifest=r['id'],experiment=experiment))
    def pick(m,cg,label):
        pairs,_=section('half',m)
        a,b=next((a,b) for a,b in pairs if a['cg_m']-EPS<=cg<=b['cg_m']+EPS)
        w=b['cg_m']-a['cg_m']
        t=np.clip((cg-a['cg_m'])/w,0,1) if w>1e-12 else 0
        x=[a[k]+t*(b[k]-a[k]) for k in NAMES]
        r=audit(x,a['seat'],scenarios['half'],target=m)
        assert abs(r['cg_m']-cg)<EPS
        r.update(left=a['id'],right=b['id'],fraction=t)
        record(r,'half',a['seat'],label)
        choices.append(r)
        return r
    for m in targets:
        for l,h in section('half',m)[1]:
            for f in [0,.1,.5,.9,1]:
                r=pick(m,l+f*(h-l),f'P{round(f*100)}')
                if f in (0,1): add(r,'boundary')
                else:
                    add(r,'nominal')
                    add(r,'fixed_mass')
    if shared:
        cg=np.mean(max(shared,key=lambda z:z[1]-z[0]))
        for m in targets: add(pick(m,cg,'shared'),'fixed_cg')
    else:
        rejects.append(dict(stage='comparison',reason='no five-way CG overlap'))
    save('selected',choices)
    traj=[]
    payload=[p['front_pair']/2]*2+[p['rear_pair']/2]*2+[p['area1_sample'],0]
    for h in [1,2,3]:
        ramp=requirement(h*3600)
        fuel_check(h*3600,ramp)
        for phase,t,used in [('ramp',None,0),('takeoff',None,GROUND)]+[
                ('cruise',i*900,GROUND+CLIMB+RATE*i*900) for i in range(4*h+1)]:
            x=payload+[ramp-used]
            r=audit(x,'PFLR',(0,FULL))
            r.update(hours=h,phase=phase,seconds=t,gal=x[-1]/K,reserve_kg=RES,
                     excess_kg=x[-1]-RES,burn_kg=used)
            if phase=='ramp':
                r.update(room_kg=lim.ramp-r['kg'],forward_m=None,aft_m=None)
            record(r,'trajectory','PFLR',phase)
            traj.append(r)
            if min(v for v in [r['room_kg'],r['forward_m'],r['aft_m'],r['excess_kg']] if v is not None)<-EPS:
                raise ArithmeticError(r)
            if phase=='cruise': add(r,f'fuel_{h}h',[ref])
    # Deliberate negative controls, kept outside the experimental denominator.
    for name,ramp in [('full sample',FULL),('reserve shortfall',requirement(3600)-K)]:
        m=M0+sum(payload)+ramp-GROUND
        if m>lim.takeoff+EPS:
            rejects.append(dict(stage='control',scenario=name,reason='takeoff overweight',kg=m))
        try: fuel_check(3600,ramp)
        except ValueError as exc: rejects.append(dict(stage='control',scenario=name,reason=str(exc)))
    save('trajectories',traj)
    base=next(r for r in choices if r['kind']=='P50' and abs(r['kg']-targets[2])<EPS)
    save('installation',[dict(base=base['id'],arm_m=s,**installation(base['kg'],base['J_kgm'],[(dm,s)]))
                         for s in [p['front'],p['fuel'],p['rear']] for dm in np.linspace(-10,10,41)])
    save('manifests',manifests)
    save('matrix',states.values())
    save('membership',links)
    save('rejections',rejects)
    return shared

