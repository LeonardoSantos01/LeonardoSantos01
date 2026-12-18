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
 nodes { name stargazerCount languages(first:100,orderBy:{field:SIZE,direction:DESC}) { edges { size node { name } } } }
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
            if repo["name"].lower()==LOGIN.lower():
                continue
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
    def text(x,y,value,size=14,color="#eeeae4",weight=400,anchor="start"):
        s.append(f'<text x="{x}" y="{y}" font-family="DM Sans,Arial,Helvetica,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{esc(value)}</text>')
    labels=["Contributions","Commits","Current streak"] if en else ["Contribuições","Commits","Sequência atual"]
    titles=["Public activity · last 365 days","Project languages"] if en else ["Atividade pública · últimos 365 dias","Linguagens dos projetos"]
    rect(0,0,680,254,"#111314",4)
    text(16,25,titles[0],16,"#b4c9d8",700)
    for i,(label,value) in enumerate(zip(labels,[data["values"][0],data["values"][1],data["values"][4]])):
        x=16+(i%3)*219
        y=40+(i//3)*73
        rect(x,y,210,65,"#1a1d1e",4,"#343a3b")
        text(x+13,y+23,label,12,"#a9aead",600)
        text(x+13,y+51,value,25,"#eeeae4",700)
    text(16,133,titles[1],15,"#b4c9d8",700)
    rect(16,144,648,89,"#1a1d1e",4,"#343a3b")
    pairs=sorted(data["languages"].items(),key=lambda p:-p[1])
    total=sum(v for _,v in pairs)
    if len(pairs)>5:
        pairs=pairs[:4]+[("Other" if en else "Outras",sum(v for _,v in pairs[4:]))]
    x=30
    if total:
        for i,(name,size) in enumerate(pairs):
            color=COLORS.get(name,["#58a6ff","#d29922","#3fb950","#a371f7","#a9aead"][i%5])
            w=620*size/total
            rect(round(x,2),159,round(w,2),10,color,2)
            x+=w
            lx=30+(i%3)*205
            ly=191+(i//3)*21
            rect(lx,ly-10,9,9,color,2)
            text(lx+15,ly,f"{name} {100*size/total:.1f}%",12)
    else:
        text(30,183,("Awaiting filtered data" if en else "Aguardando dados filtrados") if data.get("snapshot") else ("No language data" if en else "Sem dados de linguagens"),12,"#a9aead")
    note=("Updated " if en else "Atualizado em ")+data["date"]+(" · public non-fork projects; profile repo excluded" if en else " · projetos públicos sem forks; perfil excluído")
    if data.get("snapshot"):
        note="Last confirmed activity · language split awaiting refresh" if en else "Última atividade confirmada · linguagens aguardando atualização"
    text(16,245,note,10,"#a9aead")
    h=254
    title=esc(titles[0])
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="680" height="{h}" viewBox="0 0 680 {h}" role="img"><title>{title}</title>'+''.join(s)+'</svg>'

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--snapshot",action="store_true")
    args=parser.parse_args()
    data={"values":[18,17,0,0,1,1],"languages":{},"date":"2026-12-13","snapshot":True} if args.snapshot else collect()
    OUT.mkdir(parents=True,exist_ok=True)
    for name,en in [("pt",False),("en",True)]:
        (OUT/(name+".svg")).write_text(render(data,en),encoding="utf-8")
