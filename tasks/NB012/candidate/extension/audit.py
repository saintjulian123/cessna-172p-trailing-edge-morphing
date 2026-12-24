import os,sys,hashlib
from pathlib import Path
os.environ['MPLCONFIGDIR']=str(Path('.runtime').resolve())
import pandas as pd,numpy as np,matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from physics import *
from IPython.display import display,Image
mpl.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'axes.axisbelow':True,'font.size':10,'axes.prop_cycle':mpl.cycler(color=['#006d77','#c35325','#58469c','#927100'])})
def save(name,rows):
    df=pd.DataFrame(rows)
    df.rename(columns=dict(m='baseline_kg')).to_csv(name+'.csv',index=False)
    return df
checks=[]
def test(label,a,b=True,t=None):
    if t is None: t=1e-9+1e-10*max(abs(a),abs(b))
    ok=abs(float(a)-float(b))<=t
    checks.append(dict(test=label,actual=a,expected=b,tolerance=t,result='pass' if ok else 'stop affected outputs'))
    if not ok:
        save('checks',checks)
        raise AssertionError(checks[-1])
def fig(name):
    plt.savefig(name+'.png',dpi=200,bbox_inches='tight')
    plt.close()
    display(Image(filename=name+'.png',width=940))
def table(df,cols):
    display(df[cols.split()].round(7))
kg=[0,.8,1.6,2.65,3]
us=[0,.001,.002,.005,.01,.02,.05,.10]
def tests():
    test('quadratic',mass_increment(100,1,100),2.01)
    test('tangent',2*100/100,2)
    test('equal components',2*100/(100+100),1)
    test('scale',polar_power(200,1,1,0,1)/polar_power(100,1,1,0,1),4)
    test('C2 bus',charges(1,1,0,0,1,10,4,1,1)['electric'],1+40/3600)
    test('count W',charges(1000,50,1,0,0,0,0)['surface'],5*S)
    test('signed tracking',balance(10,2,[('T',-1)])[0],3)
    for j in [0,-.01]:
        m,q,V=900,1500,55
        P=lambda u:polar_power(u,q,V,.03,.05,j)
        Pi=polar_power(m,q,V,0,.05)
        J=j*m*g*V
        test('unequal k',polar_power(m,q,V,.03,.1,j)-P(m),Pi)
        test('central',(P(m*1.001)-P(m*.999))/(.002*m),(2*Pi+J)/m)
        for d in kg+[u*m for u in us]:
            M=mass_increment(m,d,Pi,J)
            test('direct',P(m+d)-P(m),M)
            test('inverse',inverse_cap(m,M,Pi,2*Pi+J)[1],d)
            if not j:test('unshifted',M,Pi*((1+d/m)**2-1))
    for H in [0,1e-19,.01]:
        d=inverse_cap(1,H,.2,.35)[1]
        test('forward',.35*d+.2*d*d,H)
        test('nonzero tiny',d>0,H>0)
    for l,B,H,status in [(1,2,-1,'empty'),(1,-2,-1,'interval'),(1,-2,-2,'empty'),(0,0,0,'unbounded'),(0,-1,-1,'lower only'),(0,1,0,'finite')]:
        test('branches',inverse_cap(1,H,l,B)[2]==status)
    for G in [-1,0,1,2]:
        test('ratio',safe_ratio(G,1),G)
        test('unity',balance(1,G,[('cost',1)])[0],G-1)
    test('suppression',all(x is None for x in [safe_ratio(2,0),safe_ratio(2,-1),safe_ratio(2,1,False),safe_ratio(2,1,True,0)]))
    for fn in [lambda:positive(float('nan')),lambda:balance(0,0,[]),lambda:polar_power(0,1,1,0,1),lambda:polar_power(1,0,1,0,1),lambda:polar_power(1,1,0,0,1),lambda:charges(1,1,1,1,1,1,1,0),lambda:charges(1,1,1,1,1,1,1,1,2),lambda:balance(1,0,[('M',1)],['M']),lambda:comparator('rigid','elastic'),lambda:keyed(pd.DataFrame({'k':[1,1]}),['k'])]:
        try: fn()
        except ValueError: test('reject',True)
        else: test('reject',False)
tests()
sources=[]
def read(name,key='',n=None,old=False):
    path=Path('../../../NB011/candidate' if old else '..')/(name+'.csv')
    df=pd.read_csv(path,float_precision='round_trip')
    if key:keyed(df,key.split(),n)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    for f in df:
        unit=next((u for fields,u in [('kg state_mass_kg kg_loaded dm max_kg loading_cap joint_cap power_cap room','kg'),('cg_m cg cg_loaded arm front back','m'),('moment_delta moment_kgm','kg m'),('V TAS_ms','m/s'),('q_Pa','Pa'),('rate','1/h'),('event','J'),('K marginal_W_kg','W/kg'),('B0 Buse Ruse Pbus bus hold aux continuous motion before_mass_tracking rigid mesh low0 high0 low5 high5 low20 high20','W'),('W_count W_per_count','W/count'),('counts','aircraft counts')] if f in fields.split()),'W' if f.endswith('_W') else '1 / label or original metadata')
        sources.append(dict(path=str(path),hash=digest,key=key or 'file order',field=f,unit=unit,transform='round-trip import, see notebook',**{'class':'scenario / documentary' if name in ['configurations','input_map','assumptions'] else 'candidate simulation / derived'}))
    return df
read('input_map')
read('assumptions')
C=read('configurations','design',5).set_index('design')
D=read('decision','ap design',36)
L=read('signed','ap design',36)
I=read('intersection','ap design',30)
U=read('controlled','state design',20)
A=read('comparisons','group state',30,True)
Y=read('summary','group',4,True).set_index('group')
W=read('installed','ap state',6,True).set_index('ap')
X=read('inverse','ap state',6,True).set_index('ap')
H=read('handoff06',old=True)
save('sources',sources)
test('excluded',sum(~D.load_ok),8)
test('ledger',D[L.columns].sort_values(['ap','design']).reset_index(drop=True).equals(L.sort_values(['ap','design']).reset_index(drop=True)))
for c in C.iloc[:4].itertuples():
    test('bus',c.bus,c.hold+c.aux+c.event*c.rate/3600)
def cost(c,q,V):
    return charges(q,V,c.counts,c.hold,c.aux,c.event,c.rate)
anchors=A[A.group=='anchors'].set_index('ap')
def grid(title):
    f,ax=plt.subplots(2,2,figsize=(10,6),layout='constrained')
    f.suptitle(title,fontweight='bold')
    for i,a in enumerate(ax.flat,1):a.set_title(f'AP{i}',loc='left')
    return f,ax.ravel()
print(sys.version.split()[0],pd.__version__,mpl.__version__,np.__version__)

