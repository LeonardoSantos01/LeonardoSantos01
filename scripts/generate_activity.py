"""Generate a bilingual SVG dashboard using only public GitHub API data."""
import argparse
import datetime as dt
import html
import json
import os
import pathlib
import urllib.request
from collections import Counter

LOGIN = "LeonardoSantos01"
OUT = pathlib.Path("assets/activity")
COLORS = {"HTML":"#e34c26","CSS":"#7952b3","Java":"#b07219","JavaScript":"#f1e05a","TypeScript":"#3178c6","Python":"#3572a5","Shell":"#89e051","PowerShell":"#4273bb","HCL":"#844fba"}
QUERY = """query($login:String!, $from:DateTime!, $to:DateTime!, $cursor:String) {
 user(login:$login) {
 contributionsCollection(from:$from,to:$to) {
 totalCommitContributions totalPullRequestContributions
 contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
 }
 repositories(first:100, after:$cursor, ownerAffiliations:OWNER, privacy:PUBLIC, isFork:false) {
 pageInfo { hasNextPage endCursor }
 nodes { stargazerCount languages(first:100,orderBy:{field:SIZE,direction:DESC}) { edges { size node { name } } } }
 }
 }
}"""
def gql(variables):
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query":QUERY,"variables":variables}).encode(),
        headers={"Authorization":"Bearer "+os.environ["GH_TOKEN"], "Content-Type":"application/json","User-Agent":"portfolio-activity"})
    with urllib.request.urlopen(req,timeout=30) as response:
        result=json.load(response)
    if result.get("errors"):
        raise RuntimeError("GitHub GraphQL query failed: "+str(result["errors"]))
    return result["data"]["user"]

def collect():
    now=dt.datetime.now(dt.timezone.utc)
    today=now.date()
    start=today-dt.timedelta(days=364)
    variables={"login":LOGIN,"from":start.isoformat()+"T00:00:00Z","to":now.isoformat(),"cursor":None}
    langs=Counter()
    stars=0
    user=gql(variables)
    calendar=user["contributionsCollection"]
    while True:
        repos=user["repositories"]
        for repo in repos["nodes"]:
            stars+=repo["stargazerCount"]
            for edge in repo["languages"]["edges"]:
                langs[edge["node"]["name"]]+=edge["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        variables["cursor"]=repos["pageInfo"]["endCursor"]
        user=gql(variables)
    weeks=calendar["contributionCalendar"]["weeks"]
    days={dt.date.fromisoformat(d["date"]):d["contributionCount"] for week in weeks for d in week["contributionDays"]}
    longest=run=0
    for offset in range(365):
        d=start+dt.timedelta(days=offset)
        run=run+1 if days.get(d,0)>0 else 0
        longest=max(longest,run)
    current=0
    d=today if days.get(today,0)>0 else today-dt.timedelta(days=1)
    while d>=start and days.get(d,0)>0:
        current+=1
        d-=dt.timedelta(days=1)
    return {"values":[calendar["contributionCalendar"]["totalContributions"],calendar["totalCommitContributions"],calendar["totalPullRequestContributions"],stars,current,longest],"languages":dict(langs),"weeks":weeks,"date":today.isoformat(),"snapshot":False}

def esc(value):
    return html.escape(str(value),quote=True)

def render(data,en):
    s=[]
    def rect(x,y,w,h,fill,rx=0,stroke=None):
        s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else '')+'/>')
    def text(x,y,value,size=14,color="#e6edf3",weight=400,anchor="start"):
        s.append(f'<text x="{x}" y="{y}" font-family="Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{esc(value)}</text>')
    labels=["Contributions","Commits","Pull requests","Stars","Current streak","Longest streak"] if en else ["Contribuições","Commits","Pull requests","Estrelas","Sequência atual","Maior sequência"]
    titles=["Public activity · last 365 days","Language distribution","Contribution calendar"] if en else ["Atividade pública · últimos 365 dias","Distribuição de linguagens","Calendário de contribuições"]
    if data["snapshot"]:
        titles[0]="Previous snapshot · awaiting sync" if en else "Captura anterior · aguardando sincronização"
    rect(0,0,680,330 if data["snapshot"] else 425,"#0d1117",12)
    text(16,25,titles[0],16,"#79c0ff",700)
    for i,(label,value) in enumerate(zip(labels,data["values"])):
        x=16+(i%3)*219
        y=40+(i//3)*73
        rect(x,y,210,65,"#161b22",8,"#30363d")
        text(x+13,y+23,label,12,"#8b949e",600)
        text(x+13,y+51,value,25,"#e6edf3",700)
    text(16,206,titles[1],15,"#79c0ff",700)
    rect(16,217,648,89,"#161b22",8,"#30363d")
    pairs=sorted(data["languages"].items(),key=lambda p:-p[1])
    total=sum(v for _,v in pairs)
    if len(pairs)>5:
        pairs=pairs[:4]+[("Other" if en else "Outras",sum(v for _,v in pairs[4:]))]
    x=30
    if total:
        for i,(name,size) in enumerate(pairs):
            color=COLORS.get(name,["#58a6ff","#d29922","#3fb950","#a371f7","#8b949e"][i%5])
            w=620*size/total
            rect(round(x,2),232,round(w,2),10,color,2)
            x+=w
            lx=30+(i%3)*205
            ly=264+(i//3)*21
            rect(lx,ly-10,9,9,color,2)
            text(lx+15,ly,f"{name} {100*size/total:.1f}%",12)
    else:
        text(30,256,"No language data" if en else "Sem dados de linguagens",12,"#8b949e")
    if not data["snapshot"]:
        text(16,331,titles[2],15,"#79c0ff",700)
        weeks=data["weeks"]
        maxday=max((d["contributionCount"] for w in weeks for d in w["contributionDays"]),default=0)
        shades=["#21262d","#0e4429","#006d32","#26a641","#39d353"]
        for wi,week in enumerate(weeks):
            for day in week["contributionDays"]:
                date=dt.date.fromisoformat(day["date"])
                n=day["contributionCount"]
                level=0 if n==0 else min(4,1+int(3*(n-1)/max(1,maxday-1)))
                rect(16+wi*12,343+((date.weekday()+1)%7)*9,9,7,shades[level],2)
        text(16,419,("Updated " if en else "Atualizado em ")+data["date"]+(" · stars/languages: public non-fork repositories" if en else " · estrelas/linguagens: repositórios públicos sem forks"),10,"#8b949e")
    else:
        text(16,321,("Screenshot values · 2026-12-13 · periods differ" if en else "Valores da captura · 13/12/2026 · métricas com períodos distintos"),10,"#8b949e")
    h=330 if data["snapshot"] else 425
    title=esc(titles[0])
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="680" height="{h}" viewBox="0 0 680 {h}" role="img"><title>{title}</title>'+''.join(s)+'</svg>'

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--snapshot",action="store_true")
    args=parser.parse_args()
    data={"values":[17,9,0,0,1,2],"languages":{"HTML":5407,"CSS":4593},"snapshot":True} if args.snapshot else collect()
    OUT.mkdir(parents=True,exist_ok=True)
    for name,en in [("pt",False),("en",True)]:
        (OUT/(name+".svg")).write_text(render(data,en),encoding="utf-8")
