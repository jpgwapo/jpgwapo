"""Render jpgwapo's GitHub profile. Run with Python 3.12 and authenticated gh."""
import json, subprocess, sys, textwrap
from collections import Counter
from datetime import date
from pathlib import Path
from html import escape
from xml.etree import ElementTree

out=Path('assets')
out.mkdir(exist_ok=True)
raw=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else subprocess.check_output(['gh','api','graphql','-F','query=@activity.graphql'])
data=json.loads(raw)
assert not data.get('errors')
user=data['data']['user']
repos=user['repositories']
counts=Counter()
history=[]
for repo in repos['nodes']:
    if not repo['isFork']:
        for edge in repo['languages']['edges']:
            counts[edge['node']['name']]+=edge['size']
    if repo['name']!='jpgwapo' and repo['defaultBranchRef']:
        for c in repo['defaultBranchRef']['target']['history']['nodes']:
            history.append((c['committedDate'],repo['name'],c['abbreviatedOid'],c['messageHeadline']))
white='#f1effa'
soft='#b1acc8'
violet='#aa8aff'
line='#302942'
def box(x,y,w,h,color='#100e18',radius=16,stroke='none'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" rx="{radius}" stroke="{stroke}"/>'
def t(x,y,s,size=18,c=white,font='mono',weight=400,anchor='start'):
    face='Menlo,Consolas,monospace' if font=='mono' else 'Arial,sans-serif'
    return f'<text x="{x}" y="{y}" font-family="{face}" font-size="{size}" fill="{c}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'
def title(x,y,s,n=26,c=white):
    return t(x,y,s,n,c,'sans',600)
def save(name,w,h,b,base=True):
    bg=box(1,1,w-2,h-2,stroke=line) if base else ''
    if base:
        bg+=f'<rect x="1" y="1" width="{w-2}" height="{h-2}" fill="none" rx="16" pathLength="100" stroke="#ae8bfa" stroke-dasharray="7 93" class="beam"/>'
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
    <defs><radialGradient id="a" cx="50%" cy="100%" r="80%"><stop stop-color="#ad8aff"/><stop offset=".35" stop-color="#502bad"/><stop offset="1" stop-color="#080610"/></radialGradient></defs>
    <style>@keyframes orbit{{to{{stroke-dashoffset:-100}}}}@keyframes show{{0%,8%{{opacity:0}}17%,95%{{opacity:1}}100%{{opacity:0}}}}@keyframes flash{{50%{{opacity:0}}}}@media(prefers-reduced-motion:no-preference){{.beam{{animation:orbit 10s linear infinite}}.cursor{{animation:flash 1s infinite}}.reveal{{animation:show 16s infinite backwards}}}}</style>
    {bg}{b}</svg>'''
    ElementTree.fromstring(svg)
    (out/(name+'.svg')).write_text(svg)
def sky(h):
    return box(0,0,1200,h,'url(#a)',20)+f'<ellipse cx="600" cy="{h+344}" rx="950" ry="400" fill="#0b0814" stroke="#c7b6ff" stroke-width="2"/>'
def cmd(x,y,s):
    return t(x,y,'>',17,violet)+''.join(f'<g class="reveal" style="animation-delay:{i*.065}s">'+t(x+22+i*10.3,y,a,17)+'</g>' for i,a in enumerate(s))
cursor='<g class="cursor">'+box(0,-15,10,19,violet,0)+'</g>'
import random
rng=random.Random(42)
b="""<defs>
<radialGradient id="halo" cx=".5" cy="1.03" r=".63" gradientTransform="translate(0 .67) scale(1 .35)">
<stop stop-color="#e5dcff"/><stop offset=".27" stop-color="#8067cd"/><stop offset=".6" stop-color="#23194e"/><stop offset="1" stop-color="#08070d"/></radialGradient>
<radialGradient id="light"><stop stop-color="#2a2539"/><stop offset="1" stop-color="#08070d" stop-opacity="0"/></radialGradient>
<radialGradient id="planet" cx=".5" cy="0" r=".5"><stop stop-color="#ac96ed"/><stop offset=".6" stop-color="#382965"/><stop offset="1" stop-color="#161031"/></radialGradient>
<clipPath id="frame"><rect width="1200" height="652" rx="24"/></clipPath></defs>
<g clip-path="url(#frame)"><rect width="1200" height="652" fill="url(#halo)"/>
<circle cx="600" cy="48" r="184" fill="url(#light)"/>"""
for _ in range(190):
    b+=f'<circle cx="{rng.randrange(1200)}" cy="{rng.randrange(510)}" r="{rng.uniform(.35,1):.2f}" fill="#b5a8d9" opacity=".65"/>'
b+='<ellipse cx="600" cy="1012" rx="970" ry="400" fill="url(#planet)" stroke="#cec4f2"/></g>'
b+=box(1,1,1198,650,'none',24,'#252331')+box(110,64,980,482,'#0e0e17',16,'#393747')+box(111,107,978,1,'#262433')+box(629,108,1,438,'#262433')
for i,col in enumerate(['#ef5350','#e7aa32','#2ab756']):
    b+=box(128+i*20,79,12,12,col,6)
b+=t(600,91,'jpgwapo — zsh',14,soft,anchor='middle')+cmd(154,156,'whoami')+title(151,224,'jpgwapo',59)+t(154,260,'Senior Backend Engineer | Java, AWS & Applied AI',19,soft,'sans')
b+=cmd(154,316,'cat now.txt')+t(154,348,'Building event-driven APIs on AWS',17)+cmd(154,400,'status')+box(154,422,10,10,'#4bc490',5)+t(174,432,'open to senior and lead roles',17)
b+='<path transform="translate(151 452)" d="M4 0H14V5Q14 10 9 10Q4 10 4 5ZM4 2H0Q0 8 5 7M14 2H18Q18 8 13 7M9 10V14M4 14H14" fill="none" stroke="#f2c46d" stroke-width="1.5"/>'
b+=t(174,465,'8+ years building REST APIs',17,'#f2c46d')+cmd(154,510,'')+'<g transform="translate(175 510)">'+cursor+'</g>'+cmd(666,156,'git log --oneline')
seen=set()
for stamp,repo,sha,msg in sorted(history,reverse=True):
    if msg in seen: continue
    y=208+56*len(seen)
    b+=t(666,y,sha[:7],15,violet)+t(739,y,msg if len(msg)<=30 else msg[:29]+'…',16)+t(739,y+21,repo[:36],13,'#9893b1')
    seen.add(msg)
    if len(seen)==5: break
save('header',1200,652,b,False)
save('footer',1200,160,sky(160)+cmd(48,74,'exit')+'<g transform="translate(115 74)">'+cursor+'</g>'+t(940,74,'github.com/jpgwapo',17,soft),False)
for key,label in [('about','about'),('selected-work','work'),('toolkit','toolkit'),('activity','activity')]:
    for theme,fg,accent in [('dark',white,violet),('light','#242033','#6437c2')]:
        save('section-'+key+'-'+theme,1200,72,t(0,44,'~/',22,accent)+t(28,44,label,22,fg)+box(160,36,1040,1,'#716989'),False)
b=t(45,54,'const jpgwapo = {',23,violet)
for i,(k,v) in enumerate([('role','Senior Backend Engineer | Java, AWS & Applied AI'),('focus','Event-driven APIs and AI automation'),('experience','Java & Spring Boot 5+ years, AWS 4+ years'),('openTo','Senior engineering and technical lead roles'),('data','9+ years working with SQL'),('messaging',['Kafka','IBM MQ','Avro']),('stack',['Java','Spring Boot','AWS','PostgreSQL'])]):
    y=96+i*41
    b+=t(75,y,k+':',21,soft)+t(250,y,json.dumps(v)+',',21,'#cbb8ff')
save('about',1200,418,b+t(45,385,'};',23,violet))
projects=[
('WaterSortPuzzle','Water Sort Puzzle','iOS app','Sort colored water across glass tubes. A built-in solver suggests the next pour when you get stuck.','SwiftUI · iOS · Puzzle solver'),
('fullstack-ecommerce-platform','E-commerce Platform','Full stack','React storefront with a Laravel API and Python sales analytics.','React · Laravel · MySQL'),
('mcp-knowledge-server','MCP Knowledge Server','AI tools','Give an AI assistant read-only access to a local knowledge base.','Python · MCP · stdio'),
('bdo-inquiry-autofill','Vehicle Inquiry Helper','Browser extension','Filter Hilux and Fortuner listings and autofill vehicle inquiries.','Chrome · Edge'),
('xurpass','Food Ordering API','REST API','Register, sign in and place orders through a tested Laravel API.','PHP · Laravel'),
('vamo','Wallet & Transactions','Backend','Explore wallet and transaction workflows in a Docker environment.','Laravel · Docker'),
('castle_tech','Task Manager','Web app','Manage tasks and subtasks through their lifecycle after signing in.','Laravel · Vue')]
for i,(slug,name,kind,desc,tags) in enumerate(projects):
    w,h,x=(392,240,28) if i else (1200,280,44)
    b=t(x,50,kind,14,violet)+title(x,92,name,23 if i else 34)+t(w-53,49,'↗',21,soft)+t(x,h-28,tags,14,soft)
    for j,s in enumerate(textwrap.wrap(desc,36 if i else 52)):
        b+=t(x,129+j*24,s,17 if i else 20,soft,'sans')
    if not i: b+=box(765,40,1,200,line)+title(890,155,'25',94,violet)+t(909,195,'levels',18,soft)
    save('project-'+slug,w,h,b)
groups={'Backend':'Java 8/17/21|Spring Boot|Spring Security|JPA|Hibernate|REST APIs','Messaging':'Kafka|Confluent Cloud|IBM MQ|Apache Avro|Schema Registry','Cloud':'AWS|EKS|RDS|S3|Docker|Kubernetes|Helm|Jenkins|GitHub Actions','Data':'PostgreSQL|Aurora|MySQL|SQL|Flyway','Testing':'JUnit 5|Mockito|SonarQube|Grafana|Splunk|Jaeger'}
b=''
for i,(group,tools) in enumerate(groups.items()):
    y=56+87*i
    b+=title(36,y,group,21,violet if not i else white)+t(36,y+22,str(tools.count('|')+1)+' tools',13,soft)
    x=215
    for tool in tools.split('|'):
        w=24+len(tool)*9.5
        b+=box(x,y-23,w,38,'#241b3c' if not i else '#1a1726',10,line)+t(x+12,y+2,tool,15)
        x+=w+9
    assert x<1200,x
save('stack',1200,451,b)
cc=user['contributionsCollection']
cal=cc['contributionCalendar']
weeks=cal['weeks']
b=title(32,54,'Contributions')+t(1158,54,f"{cal['totalContributions']:,} in the last year",18,soft,'sans',400,'end')
days=[]
last_month=None
for i,w in enumerate(weeks):
    x=42+i*21
    for day in w['contributionDays']:
        d=date.fromisoformat(day['date'])
        n=day['contributionCount']
        days.append(n)
        if d.day<=7 and d.month!=last_month and i<52:
            b+=t(x,95,d.strftime('%b'),14,soft)
            last_month=d.month
        shade=['#221e32','#483078','#7046bd','#966aff','#ceb8ff'][sum(n>=k for k in (1,3,6,10))]
        b+=box(x,111+((d.weekday()+1)%7)*21,17,17,shade,4)
assert sum(days)==cal['totalContributions']
save('contributions',1200,290,b)
longest=current=0
for n in days:
    prev=current
    current=current+1 if n else 0
    longest=max(longest,current)
stats=[('Contributions',sum(days)),('Commits',cc['totalCommitContributions']),('Active days',sum(n>0 for n in days)),('Longest streak',f'{longest}d'),('Current streak',f'{current or prev}d'),('Public repos',repos['totalCount'])]
print(stats)
b=title(32,54,'GitHub')+t(520,53,'last 12 months',16,soft)
for i,(label,value) in enumerate(stats):
    x,y=34+(i%3)*226,137+(i//3)*103
    b+=title(x,y,str(value),43,violet if not i else white)+t(x,y+29,label,16,soft)
save('stats',708,300,b)
b=title(32,54,'Languages')
top=counts.most_common(5)
for i,(name,n) in enumerate(top):
    y=103+i*40
    b+=t(32,y,name,16)+box(166,y-12,176,10,line,5)+box(166,y-12,176*n/sum(counts.values()),10,violet,5)+t(439,y,f'{n/sum(counts.values()):.1%}',16,soft,'mono',400,'end')
save('languages',472,300,b)

def pic(key,alt,width='100%'):
    return f'<img src="./assets/{key}.svg" alt="{escape(alt)}" width="{width}">'
def section(key):
    return f'<br>\n\n<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="./assets/section-{key}-dark.svg">\n  {pic("section-"+key+"-light",key)}\n</picture>'
def link(url,img):
    return f'<a href="https://github.com/jpgwapo{url}">{img}</a>'
def project(i):
    slug,name,kind,desc,tags=projects[i]
    return link('/'+slug,pic('project-'+slug,name+' — '+desc,'32.6%' if i else '100%'))
parts=[pic('header','jpgwapo · Senior Backend Engineer | Java, AWS & Applied AI · Recent public commits'),
section('about'),pic('about','Java and Spring Boot 5+ years, AWS 4+ years, REST APIs 8+ years, SQL 9+ years. Open to senior and technical lead roles.'),
'''## AI & Intelligent Automation

I build tools that let AI assistants search local documents and turn business data into reports and follow-up actions.

<p align="center">
  <img src="https://cdn.simpleicons.org/modelcontextprotocol/AD8AFF" width="36" alt="MCP"> &nbsp;
  <img src="https://cdn.simpleicons.org/python/3776AB" width="36" alt="Python"> &nbsp;
  <img src="https://cdn.simpleicons.org/n8n/EA4B71" width="36" alt="n8n">
</p>

### Featured AI projects

| Project | What it does | Built with |
| --- | --- | --- |
| [MCP Knowledge Server](https://github.com/jpgwapo/mcp-knowledge-server) | Gives an AI assistant read-only access to a local knowledge base. Includes sample documents for a reproducible demo. | Python, MCP |
| [AI Automation Workflows](https://github.com/jpgwapo/n8n-automation-workflows) | Scores new HubSpot leads and suggests follow-up actions. A second workflow turns field notes into client reports. | n8n, DeepSeek, webhooks |

### Currently exploring

- Connecting Spring Boot services to local models with Spring AI and Ollama
- Retrieving relevant document passages with embeddings and pgvector for retrieval-augmented generation (RAG)
- Coordinating multiple AI agents for document processing and business workflows''',
section('selected-work'),project(0)]
for start in [1,4]:
    parts.append('<p>\n'+'\n'.join(project(i) for i in range(start,start+3))+'\n</p>')
parts += [section('toolkit'),pic('stack',', '.join(groups.values()).replace('|',', ')),
'<p align="center"><img src="https://skillicons.dev/icons?i=java,spring,aws,kafka,docker,kubernetes,jenkins,githubactions,postgres,mysql,hibernate,nodejs,nestjs,php,laravel,react,vue,py,swift,git&amp;theme=dark&amp;perline=10" width="70%" alt="Development tools and languages"></p>',
section('activity'),pic('contributions','GitHub contributions over the last year'),'<p>\n'+pic('stats','GitHub statistics','59.4%')+'\n'+pic('languages','Top languages by bytes in public non-fork repositories','39.6%')+'\n</p>','<br>',link('',pic('footer','github.com/jpgwapo'))]
Path('README.md').write_text('<!-- Design inspiration: https://github.com/dhruvsarohaa -->\n\n'+'\n\n'.join(parts)+'\n')
