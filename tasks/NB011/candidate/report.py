from grid import *
from verify import interpolate
from IPython.display import display,Image
import os
os.environ['MPLCONFIGDIR']=str(here/'.runtime')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def sample():
    c=inputs()[0]
    old=c.rename(columns={'useful_W':'power'}).assign(reused=True)
    cols=read('direct.csv').columns
    combined=pd.concat([old[cols],read('direct.csv'),read('extra.csv')],ignore_index=True)
    keys=['state','e','width']
    assert combined.groupby(keys).power.agg(lambda s:s.max()-s.min()).max()<1e-5
    q=combined.drop_duplicates(keys).copy()
    assert q.res.max()<=1e-6 and q.e.between(-.02,.02).all() and q.de.between(-22.4,18.4).all()
    q['trim_ratio']=q.res/1e-6
    q['W_per_count']=q.q_Pa*16.16512896*q.TAS_ms*1e-4
    q['pressure_accepted']=q['release']=False
    save(q,'solves')
    return q
def diagnostics(q):
    load=root/'tasks/NB006-loading/results'
    states=read(load/'matrix.csv')
    links=read(load/'membership.csv')
    assert len(states)==states.state.nunique()==463 and len(links)==702 and set(states.state)==set(links.state)
    states['solved_commands']=states.state.map(q[q.width==.0375].groupby('state').size()).fillna(0)
    states['exclusion']=np.where(states.solved_commands==0,'outside controlled subsets','numerical only')
    save(states,'coverage')
    save(links,'membership')
    g=read('groups.csv')
    v=q[q.width==.0375]
    m=v.merge(g[g.group=='mass'])
    assert m.kg.nunique()==5 and m.cg_m.max()-m.cg_m.min()<1e-12
    close(m.TAS_ms,107*1852/3600)
    rows=[]
    for s in g[g.group=='anchors'].state:
        d=v[v.state==s].set_index('e').power
        for e in [-.0045,-.0065]:
            a,b=round(e-.0005,4),round(e+.0005,4)
            if not {a,b,e}<=set(d.index):continue
            pred=interpolate([a,b],[d[a],d[b]],e)
            rows.append(dict(state=s,e=e,direct=d[e],linear=pred,error_W=pred-d[e]))
    if rows:save(pd.DataFrame(rows),'withheld')
    print('Unique states with a direct solution',sum(states.solved_commands>0),'of 463. Memberships',len(links))
    print('Maximum trim residual ratio',q.trim_ratio.max())
    return g
def figure(name):
    plt.tight_layout()
    plt.savefig(name+'.pdf',bbox_inches='tight')
    plt.savefig(name+'.png',dpi=180,bbox_inches='tight')
    plt.close()
    display(Image(filename=name+'.png',width=900))
def plots(q,g):
    plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.2,'axes.axisbelow':True,'font.size':10})
    fig,(ax,bx)=plt.subplots(1,2,figsize=(10,4))
    x=read('anchors.csv')
    for i,s in enumerate(g[g.group=='anchors'].state,1):
        z=q[(q.state==s)&(q.width==.0375)&q.e.between(-.01,.0025)].sort_values('e')
        ax.plot(z.e*100,z.power-z.power.min(),'.-' if i<6 else ':',label='AP'+str(i))
    ax.set(xlabel='Requested displacement (% chord)',ylabel='Regret (W)',title='Rigid demand near the minimum')
    ax.legend(ncol=2,fontsize=8)
    d=read('installed.csv')
    for key,label,color,off in [('rigid_gain_W','Rigid','#345986',-.23),('gross_W','Elastic, no mass','#048678',0),('remaining_before_electric_W','Achieved','#ae4529',.23)]:
        bx.bar(d.ap+off,d[key],.22,label=label,color=color)
    bx.axhline(0,color='black',lw=.6)
    bx.set(xlabel='Anchor   ·   AP5 and AP6 overweight',ylabel='Fixed minus alternative (W)',title='NB901 sampled settings')
    bx.legend(fontsize=8,loc='lower right')
    figure('comparison')
def analyze():
    q=sample()
    g=diagnostics(q)
    plots(q,g)
    if Path('refined.csv').exists():
        from resolution import evaluate
        evaluate(q,g)
    else:print('Partial direct campaign. No continuous or installed ranking.')
if __name__=='__main__':analyze()
