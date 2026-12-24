from grid import *
def failures():
    rows=[]
    def record(case,test,x,limit,unit,reason):
        rows.append(dict(case=case,test=test,observed=x,threshold=limit,ratio=x/limit,unit=unit,reason=reason,release=False))
    for name in ['damping','refined_modes']:
        for r in read(name+'.csv').itertuples():
            case=f'{name}/AP{r.ap}/{r.e}/{r.model}/{r.I_factor}/{r.law}'
            if r.short<.3:record(case,'short lower',r.short,.3,'1','damping below screen')
            if r.short>2:record(case,'short upper',r.short,2,'1','damping above screen')
            if r.phugoid<.04:record(case,'phugoid lower',r.phugoid,.04,'1','damping below screen')
    for r in read('fit_error.csv').itertuples():
        record(str(r.mesh),'section fit',r.paired_CD,r.limit,'CD','fit bound exceeded')
    for r in read('installed.csv').itertuples():
        if not r.mass_eligible:record(f'AP{r.ap}','mass',r.kg+2.65,1088.621688,'kg','overweight at unchanged payload')
    for r in read('bias.csv').itertuples():
        for k in ['P10','P11','P12']:
            if getattr(r,k)>.01:record(f'AP{r.ap}',k,getattr(r,k),.01,'1','biased rest pressure grid unresolved')
    for r in read('pooled.csv').itertuples():
        if r.coarse_W<0:record(r.state,'paired mesh',abs(r.mesh_W),r.gain_W,'W','pair reverses at 75 mm')
    save(pd.DataFrame(rows),'failures')
    print(len(rows),'screen exceptions retained. Lower-bound ratios below unity fail.')
