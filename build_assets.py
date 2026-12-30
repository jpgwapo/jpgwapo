from pathlib import Path
from html import escape

out = Path(__file__).resolve().parent / 'assets'
out.mkdir(exist_ok=True)
mint, ice, gray = '#78f5ca', '#f5f8ff', '#bacbe1'

def label(x,y,s,size,color=ice,bold=400):
    return f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{bold}" fill="{color}">{escape(s)}</text>'

def save(name,w,h,body):
    (out / (name+'.svg')).write_text(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
<rect width="100%" height="100%" rx="18" fill="#101c30"/>
{body}
</svg>''')

hero = label(40,51,'BACKEND    /    CLOUD ENGINEERING',19,mint,700)
hero += label(36,141,'jpgwapo',88,ice,700)
hero += label(40,201,'Senior Java Backend & Cloud Engineer',29,ice,700)
hero += label(40,248,'Spring Boot   /   AWS   /   Kafka   /   SQL',23,gray)
for i in range(3):
    y=65+i*78
    path=f'M640 143 H687 Q700 143 700 {143+(y-143)*.25} V{y} H878'
    hero+=f'<path d="{path}" fill="none" stroke="#42647c" stroke-width="3"/>'
    hero+=f'<circle r="5" fill="{mint}" opacity="0"><set attributeName="opacity" to="1" begin="0s" dur="indefinite"/><animateMotion dur="{3+i*.6}s" repeatCount="indefinite" path="{path}"/></circle>'
    hero+=f'<rect x="740" y="{y-24}" width="91" height="48" rx="12" fill="#1c3b50" stroke="{mint}"/>'
    hero+=label(762,y+7,['API','MQ','DB'][i],21,mint,700)
    hero+=f'<circle cx="878" cy="{y}" r="7" fill="{mint}"/>'
hero+='<circle cx="640" cy="143" r="15" fill="#101c30" stroke="#78f5ca" stroke-width="5"/>'
save('header',920,290,hero)
for name,title in [('repos','Repositories'),('activity','Activity')]:
    save(name,206,54,label(19,34,title,20,ice,700)+label(166,35,'↗',24,mint))
for i,(name,title,stack) in enumerate([
    ('commerce','E-commerce platform','React  /  Laravel  /  MySQL  /  Python'),
    ('knowledge','MCP Knowledge Server','Python  /  Model Context Protocol'),
    ('water','Water Sort Puzzle','SwiftUI  /  iOS')]):
    save(name,760,120,label(24,54,'0'+str(i+1),25,mint,700)+label(86,53,title,32,ice,700)+label(87,91,stack,23,gray)+label(690,74,'↗',38,mint))
