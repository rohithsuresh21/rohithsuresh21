import json,os,sys,datetime as dt,urllib.request
def gql(q,**v):
    r=urllib.request.Request('https://api.github.com/graphql',json.dumps({'query':q,'variables':v}).encode(),{'Authorization':'bearer '+os.environ['GITHUB_TOKEN']})
    d=json.load(urllib.request.urlopen(r))
    if 'errors' in d: sys.exit(str(d['errors']))
    return d['data']['user']
def fetch(login):
    u=gql('query($l:String!){user(login:$l){createdAt}}',l=login)
    now=dt.datetime.now(dt.timezone.utc);days={}
    for y in range(int(u['createdAt'][:4]),now.year+1):
        c=gql('query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}',l=login,f=f'{y}-01-01T00:00:00Z',t=f'{y}-12-31T23:59:59Z')
        for w in c['contributionsCollection']['contributionCalendar']['weeks']:
            for d in w['contributionDays']:days[d['date']]=d['contributionCount']
    return days
def render(days,today):
    ds=sorted(d for d in days if d<=today.isoformat())
    total=sum(days[d] for d in ds);best=run=0
    for d in ds:
        run=run+1 if days[d] else 0;best=max(best,run)
    cur=0
    for i,d in enumerate(reversed(ds)):
        if days[d]:cur+=1
        elif i:break
    start=today-dt.timedelta(days=52*7+(today.weekday()+1)%7)
    year=[start+dt.timedelta(i) for i in range((today-start).days+1)]
    vals=[days.get(d.isoformat(),0) for d in year];top=sorted(v for v in vals if v) or [1]
    q=[top[int(len(top)*f)] for f in (.25,.5,.75)]
    cols=['#1c2333','#3b2a7a','#5b3fd0','#2f7df0','#22d3ee']
    s='<svg xmlns="http://www.w3.org/2000/svg" width="900" height="330" viewBox="0 0 900 330"><style>text{font-family:Segoe UI,Helvetica,Arial,sans-serif;fill:#e6edf3}.m{fill:#8b949e;font-size:13px}.n{font-size:36px;font-weight:700}.d{animation:p .6s ease-out backwards}@keyframes p{from{opacity:0}}</style><rect x="1" y="1" width="898" height="328" rx="16" fill="#0d1117" stroke="#30363d"/>'
    for i,(v,l) in enumerate([(total,'Total contributions'),(sum(vals),'In the last year'),(cur,'Current streak (days)'),(best,'Longest streak (days)')]):
        x=118+i*221;s+=f'<text class="n" x="{x}" y="62" text-anchor="middle">{v}</text><text class="m" x="{x}" y="86" text-anchor="middle">{l}</text>'
    last=None;lx=-99
    for i,d in enumerate(year):
        w,r=divmod(i,7);x=30+w*15.9;v=vals[i];lv=0 if not v else 1+sum(v>t for t in q)
        s+=f'<rect class="d" style="animation-delay:{w*.025:.2f}s" x="{x:.1f}" y="{140+r*17}" width="13" height="13" rx="3" fill="{cols[lv]}"/>'
        if r==0 and d.month!=last:
            if x-lx>30:s+=f'<text class="m" x="{x:.1f}" y="130">{d:%b}</text>';lx=x
            last=d.month
    s+=f'<text class="m" x="30" y="298">Updated {today:%d %b %Y} (IST)</text><text class="m" x="720" y="298">Less</text>'
    for i,c in enumerate(cols):s+=f'<rect x="{756+i*17}" y="287" width="13" height="13" rx="3" fill="{c}"/>'
    return s+'<text class="m" x="845" y="298">More</text></svg>'
if __name__=='__main__':
    os.makedirs('dist',exist_ok=True)
    open('dist/dashboard.svg','w').write(render(fetch(os.environ['LOGIN']),dt.datetime.now(dt.timezone(dt.timedelta(hours=5,minutes=30))).date()))
