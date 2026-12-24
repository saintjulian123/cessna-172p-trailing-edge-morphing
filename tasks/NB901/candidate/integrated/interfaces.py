from pathlib import Path
import sys,hashlib,os,json
HERE=Path(__file__).resolve().parent
N=HERE.parent
tasks=N.parents[1]
one,two,three,four=[tasks/f'NB{i:03d}'/'candidate' for i in range(7,11)]
sys.path.insert(0,str(tasks.parent/'src'))
import pandas as pd,numpy as np
R=N/'reconcile04'
contract='C70-analytic-v1'
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(folder,name):
 return pd.read_csv(folder/(name+'.csv'))
def display_table(folder,name,n=6):
 from IPython.display import display
 display(read(folder,name).head(n))
def send(folder,name,z):
 z=z.copy()
 z['contract']=contract
 z['release']=False
 path=folder/(name+'.csv')
 tmp=path.with_suffix('.new')
 z.to_csv(tmp,index=False,lineterminator="\r\n")
 tmp.replace(path)
 print(path.name,len(z),'rows',digest(path)[:12])
def receive(folder,name,keys):
 z=read(folder,name)
 assert len(z)>0 and z.contract.eq(contract).all() and (~z.release).all()
 assert not z.duplicated(keys).any() and not z[keys].isna().any().any()
 assert set(z.ap)==set(range(1,7))
 return z
def check_close(x,y,tol=1e-7):np.testing.assert_allclose(x,y,atol=tol,rtol=0)
def minimax(p):
 assert p.index.tolist()==list(range(1,7)) and p.shape==(6,10) and np.isfinite(p).all().all()
 return p.sub(p.min(axis=1),axis=0).loc[1:5].max().idxmin()


def downstream(z,result,K):
 from itertools import product
 # Preserve legacy column names but never equate a rigid request and a loaded state.
 request=z[['state','ap','e','fixed','adaptive','useful_W','width','shape_hash','modal_checked']].rename(columns={'e':'requested','useful_W':'requested_W'})
 request['strategy']='discrete'
 request['rest']=0.
 request['pressure_accepted']=False
 request['status']='requested only'
 for k in 'achieved residual_J scale_J tangent Qair Qact requested_J stored_J air_J work_J closure_J positive_J installed_W remaining_before_electric_W'.split():
  request[k]=np.nan
 budgets=[]
 for i,r in result.iterrows():
  ix=(request.ap==i)&request.adaptive
  assert ix.sum()==1
  request.loc[ix,'status']=r.status
  if r.status=='conditional':
   for k in 'achieved residual_J scale_J Qair Qact stored_J installed_W remaining_before_electric_W'.split():
    request.loc[ix,k]=r[k]
  slope=r.mass_cost_W/2.65
  assert slope>0
  cap=max(0,min(r.gross_W/slope,r.headroom_kg+2.65))
  stock=z[(z.ap==i)&(z.e==0)].useful_W.item()
  for conv,dm,power,moves in product([.5,1],[0,.5,1,2,3,5,7.5,10],[0,1,2.5,5,10,20,50],[1,2,6,12]):
   rem=r.gross_W-dm*slope-conv*power
   budgets.append(dict(ap=i,state=r.state,fixed=r.fixed,adaptive=r.adaptive,stock_W=stock,stock_model='rigid',fixed_W=r.fixed_W,gross_W=r.gross_W,V=r.TAS_ms,marginal_W_kg=slope,ideal_drag_N=max(0,r.gross_W)/r.TAS_ms,max_mass_kg=cap,max_continuous_W=max(0,r.gross_W)/conv,conversion=conv,kg=dm,continuous_W=power,moves_h=moves,joint_remaining_W=rem,joint_drag_N=max(0,rem)/r.TAS_ms,joint_move_J=3600*max(0,rem)/conv/moves,mass_headroom_ok=dm<=r.headroom_kg+2.65+1e-8,extrapolated=dm>2.65,rigid_gain_W=r.rigid_gain_W,loaded_2p65_W=r.remaining_before_electric_W if r.status=='conditional' else np.nan,loaded_status=r.status))
 send(four,'handoff05',request)
 send(four,'handoff06',pd.DataFrame(budgets))

