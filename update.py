import json, re, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime
from PIL import Image
from io import BytesIO
root=Path('site'); root.mkdir(exist_ok=True); (root/'thumbs').mkdir(exist_ok=True)
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30) as r: return r.read()
feed='https://www.youtube.com/feeds/videos.xml?playlist_id=PLa0TiESlVZUU'
ns={'a':'http://www.w3.org/2005/Atom','yt':'http://www.youtube.com/xml/schemas/2015'}
entries=ET.fromstring(get(feed)).findall('a:entry',ns)
items=[]
for e in entries:
    id=e.findtext('yt:videoId','',ns)
    if not re.fullmatch(r'[\w-]{11}',id): continue
    for quality in ('maxresdefault','sddefault','hqdefault'):
        try:
            img=Image.open(BytesIO(get(f'https://i.ytimg.com/vi/{id}/{quality}.jpg'))).convert('RGB')
            if img.width<320: continue
            img.save(root/'thumbs'/f'{id}.jpg',quality=92); break
        except Exception: continue
    else: raise RuntimeError(f'Thumbnail fehlt: {id}')
    items.append({'id':id,'title':e.findtext('a:title','Video',ns),'date':e.findtext('a:published','',ns),'thumbnails':{'high':{'url':f'thumbs/{id}.jpg'}}})
if not items: raise RuntimeError('Keine Videos im Feed; bestehende Veröffentlichung bleibt erhalten.')
(root/'videos.json').write_text(json.dumps(items,ensure_ascii=False),encoding='utf-8')
