from grid import *
def optimize(groups,cache,calculate,focus,control):
    # Direct three-point bounded searches. Refine active envelope intersections by secant.
    plans={}
    for g,v in groups.groupby('group'):
        es=focus if g=='anchors' else control
        for s in v.state:
            y=[cache[s,e,.0375] for e in es]
            j=int(np.argmin(y))
            assert 0<j<len(es)-1 and sum(y[k]<=min(y[k-1],y[k+1]) for k in range(1,len(es)-1))==1
            plans[g,s]=list(es[j-1:j+2])
    def val(s,e):return cache[s,e,.0375]
    def choose(es,f):
        es=sorted(set(es))
        j=min(range(len(es)),key=lambda i:f(es[i]))
        return es[max(0,min(j-1,len(es)-3)):max(0,min(j-1,len(es)-3))+3]
    def vertex(es,f):
        a,b,c=choose(es,f)
        l=(f(b)-f(a))/(b-a)
        h=((f(c)-f(b))/(c-b)-l)/(c-a)
        assert h>0
        e=round((a+b-l/h)/2,10)
        assert a<=e<=c
        return e
    for step in range(2):
        for (g,s),es in plans.items():
            if len(set(es))==len(es):es.append(vertex(es,lambda e:val(s,e)))
        calculate((s,es[-1],.0375) for (g,s),es in plans.items())
    best={k:min(es,key=lambda e:val(k[1],e)) for k,es in plans.items()}
    shared={}
    def loss(g,s,e):return val(s,e)-val(s,best[g,s])
    for g,v in groups.groupby('group'):
        ss=list(v.state)[:5 if g=='anchors' else len(v)]
        es=focus if g=='anchors' else control
        shared[g]=choose(es,lambda e:max(loss(g,s,e) for s in ss))
    for step in range(3):
        jobs=[]
        for g,v in groups.groupby('group'):
            ss=list(v.state)[:5 if g=='anchors' else len(v)]
            es=shared[g]
            a,b,c=choose(es,lambda e:max(loss(g,s,e) for s in ss))
            def active(e):return max(ss,key=lambda s:loss(g,s,e))
            left,right=active(a),active(c)
            if left==right:e=best[g,left]
            else:
                def diff(e):return loss(g,left,e)-loss(g,right,e)
                if diff(b)>0:a=b
                else:c=b
                e=round(a+(c-a)*diff(a)/(diff(a)-diff(c)),10)
            es.append(e)
            jobs.extend((s,e,.0375) for s in v.state)
        calculate(jobs)
    rows=[]
    for g,v in groups.groupby('group'):
        ss=list(v.state)[:5 if g=='anchors' else len(v)]
        f=min(shared[g],key=lambda e:max(loss(g,s,e) for s in ss))
        for s in v.state:
            b=best[g,s]
            rows.append(dict(group=g,state=s,fixed=f,best=b,free_W=val(s,b),gain_W=loss(g,s,f),transfer_W=loss(g,s,-.005)))
    save(pd.DataFrame(rows),'fine')
    calculate((r['state'],r[k],.075) for r in rows for k in ('fixed','best'))
    for r in rows:
        s=r['state']
        r['coarse_W']=cache[s,r['fixed'],.075]-cache[s,r['best'],.075]
        r['mesh_W']=r['gain_W']-r['coarse_W']
    save(pd.DataFrame(rows),'refined')
