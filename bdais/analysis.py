"""Counts, normalized shares, collaborations, networks and longitudinal indicators."""
from collections import Counter,defaultdict
from itertools import combinations
from statistics import mean
import math

def counts(records,field):
    out=Counter()
    for r in records:
        v=getattr(r,field)
        for item in v if isinstance(v,tuple) else (v,):
            out[item]+=1
    n=len(records)
    return [{"category":k,"articles":v,"percent_of_all":round(100*v/n,6)}
            for k,v in sorted(out.items(),key=lambda p:(-p[1],p[0]))] if n else []

def annual(records,start,end):
    by=defaultdict(list)
    for r in records: by[r.year].append(r)
    return [{"year":y,"articles":len(by[y]),"mean_authors_known":mean([len(r.authors) for r in by[y] if r.authors])
             if any(r.authors for r in by[y]) else None,
             "known_author_records":sum(bool(r.authors) for r in by[y])} for y in range(start,end+1)]

def cagr(first,last,years):
    if first<=0 or last<0 or years<=0: return None
    return (last/first)**(1/years)-1

def collaboration(records):
    out={}
    for field in ("authors","institutions","countries"):
        known=[getattr(r,field) for r in records if getattr(r,field)]
        out[field]={"known_records":len(known),"total_records":len(records),
                    "multi_known":sum(len(x)>1 for x in known),
                    "multi_pct_known":100*sum(len(x)>1 for x in known)/len(known) if known else None}
    return out

def journal_impact(records):
    groups=defaultdict(list)
    for r in records: groups[r.journal].append(r)
    rows=[]
    for name,group in groups.items():
        c=[r.citations for r in group if r.citations is not None]
        rows.append({"journal":name,"articles":len(group),"known_citation_records":len(c),
                     "total_known_citations":sum(c),"mean_known_citations":mean(c) if c else None})
    return sorted(rows,key=lambda r:(-r["articles"],r["journal"]))

def graph(records,field,min_count=2):
    """Unordered within-document co-occurrence, one vote per paper per pair.
    cosine = w_ij/sqrt(f_i*f_j); association strength = w_ij/(f_i*f_j).
    No claim of VOSviewer clustering equivalence.
    """
    if min_count<1: raise ValueError("min_count >=1")
    nodes=Counter(); edges=Counter()
    for r in records:
        values=sorted(set(getattr(r,field)))
        nodes.update(values); edges.update(combinations(values,2))
    ed=[]
    for (a,b),w in sorted(edges.items(),key=lambda t:(-t[1],t[0])):
        if w>=min_count:
            ed.append(dict(source=a,target=b,weight=w,
                cosine=w/math.sqrt(nodes[a]*nodes[b]),association_strength=w/(nodes[a]*nodes[b])))
    nd=[dict(node=k,articles=v) for k,v in sorted(nodes.items(),key=lambda t:(-t[1],t[0]))]
    return nd,ed

def components(nodes,edges):
    """Connected groups above documented link threshold, not latent topic labels."""
    adj={r["node"]:set() for r in nodes}
    for e in edges:
        a,b=e["source"],e["target"]; adj[a].add(b); adj[b].add(a)
    groups=[]; seen=set()
    for a in sorted(adj):
        if a in seen: continue
        stack=[a]; seen.add(a); group=[]
        while stack:
            u=stack.pop(); group.append(u)
            for v in sorted(adj[u]-seen):
                seen.add(v); stack.append(v)
        groups.append(sorted(group))
    groups.sort(key=lambda x:(-len(x),x))
    return [{"component":i+1,"node":v,"size":len(g)} for i,g in enumerate(groups) for v in g]

def keyword_trends(records,start,end,limit=30):
    vocab=[r["category"] for r in counts(records,"keywords")[:limit]]
    yearly=Counter((r.year,k) for r in records for k in r.keywords)
    den=Counter(r.year for r in records)
    return [{"year":y,"keyword":k,"articles":yearly[y,k],
             "share_pct":100*yearly[y,k]/den[y] if den[y] else None}
            for y in range(start,end+1) for k in vocab]

def crosstab(records,a,b):
    n=Counter((getattr(r,a),getattr(r,b)) for r in records)
    return [{"row":x,"column":y,"articles":v} for (x,y),v in sorted(n.items())]
