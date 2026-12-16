"""Static local PNG outputs; data status visibly printed on each figure."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import math

def save(fig,path,label):
    fig.suptitle(label,fontsize=11)
    fig.tight_layout(rect=[0,0,1,.94]); fig.savefig(path,dpi=160); plt.close(fig)

def overview(annual,sector,methods,path,label):
    fig,ax=plt.subplots(1,3,figsize=(14,5))
    ax[0].plot([r["year"] for r in annual],[r["articles"] for r in annual],marker="o")
    ax[0].set(title="Publication counts",ylabel="Articles",xlabel="Year",ylim=(0,max(1,max(r["articles"] for r in annual)*1.12))); ax[0].tick_params(axis="x",rotation=45)
    for a,rows,title in [(ax[1],sector,"Sector coding"),(ax[2],methods,"Method coding")]:
        rows=rows[::-1]
        a.barh([r["category"].replace("_"," ") for r in rows],[r["articles"] for r in rows],color="#237c94")
        a.set(title=title,xlabel="Articles")
    save(fig,path,label)

def keyword_network(nodes,edges,path,label):
    # Limit display to top 25 nodes; exports retain all.
    nodes=nodes[:25]; n=len(nodes)
    fig,ax=plt.subplots(figsize=(9,8))
    if not n:
        ax.text(.5,.5,"No keyword metadata",ha="center"); ax.axis("off"); save(fig,path,label); return
    pos={r["node"]:(math.cos(2*math.pi*i/n),math.sin(2*math.pi*i/n)) for i,r in enumerate(nodes)}
    for e in edges:
        a,b=e["source"],e["target"]
        if a in pos and b in pos:
            ax.plot([pos[a][0],pos[b][0]],[pos[a][1],pos[b][1]],color="#97a3aa",
                    linewidth=min(3,.3+e["weight"]*.08),alpha=.5)
    for r in nodes:
        x,y=pos[r["node"]]; ax.scatter(x,y,s=30+min(300,r["articles"]*2),color="#237c94")
        ha="left" if x>.65 else "right" if x<-.65 else "center"
        ax.text(x*1.10,y*1.14,r["node"],ha=ha,va="center",fontsize=8,wrap=True)
    ax.set(xlim=(-1.9,1.9),ylim=(-1.35,1.35),title="Keyword co-occurrence (circular layout)")
    ax.axis("off"); save(fig,path,label)
