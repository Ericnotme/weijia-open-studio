"""Publish the field-notes illustrations into the currently served blog."""
import fcntl
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HOST = os.environ['BLOG_HOST']
ART = '/blog/field-notes-art-v1/'
STORIES = {
    '/blog/qingcheng-joint-building-01/': (
        '管件搭成屋顶，圈住一间青城山下的小屋。', 'Pipe fittings form a roof around a house in the Qingcheng foothills.',
        '从卖管子到修房子。青城山口述史的想象插画。', 'From selling pipes to building homes. An imagined scene for the Qingcheng oral history.'),
    '/blog/computer-and-brain-modern/': (
        '纸折的大脑和一台老式电脑之间，一根黄线弯成了问号。', 'A yellow wire bends into a question mark between a folded-paper brain and a vintage computer.',
        '如果人和电脑犯了同一个错，谁来检查？', 'If a person and a computer make the same mistake, who checks their work?'),
}

def require(test, message):
    if not test:
        raise RuntimeError(message)

def origin(uri):
    return subprocess.check_output(['curl','--max-time','15','-fsS','--resolve',HOST+':443:127.0.0.1','https://'+HOST+uri])

def write_atomic(path, data, mode):
    fd, name = tempfile.mkstemp(dir=str(path.parent),prefix='.field-notes-')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(name, mode)
        os.replace(name, str(path))
    finally:
        if os.path.exists(name):
            os.unlink(name)

def thumbnail(name):
    return ('<div class="post-visual" aria-hidden="true"><img src="{0}{1}.webp" '
            'srcset="{0}{1}-sm.webp 300w, {0}{1}.webp 600w" sizes="(max-width:700px) calc(100vw - 74px), '
            '(max-width:950px) 108px, 144px" width="600" height="400" style="aspect-ratio:3/2" '
            'alt="" loading="lazy" decoding="async"></div>').format(ART,name)

def patch_index(source, routes):
    counts = {route:0 for route in routes}
    def row(match):
        original = match.group()
        title = re.search(r'<h3\b[^>]*>\s*<a\b[^>]*?\bhref\s*=\s*["\x27]([^"\x27]+)', original, re.I)
        if not title or title.group(1) not in routes:
            return original
        route = title.group(1)
        counts[route] += 1
        pic = thumbnail(routes[route])
        if pic in original:
            return original
        require(not re.search(r'<img\b',original,re.I),'Existing thumbnail now present at '+route)
        number = re.search(r'<span\b[^>]*class=["\x27]post-no["\x27][^>]*>.*?</span>', original,re.S)
        require(number,'Missing number in '+route)
        return original[:number.end()] + pic + original[number.end():]
    changed = re.sub(r'<article\b[^>]*>.*?</article>', row, source, flags=re.S|re.I)
    require(all(v==1 for v in counts.values()),'Article map changed: '+str(counts))
    return changed

def patch_story(source, route, name):
    zh, en, caption, caption_en = STORIES[route]
    marker = 'class="field-notes-plate"'
    if marker in source:
        require(ART+name+'.webp' in source, 'Existing plate differs on '+route)
        return source
    # Keep all existing sections, translations, and original source markup intact.
    h1 = re.search(r'<h1\b[^>]*>.*?</h1>', source,re.I|re.S)
    require(h1,'Missing title at '+route)
    if route.endswith('computer-and-brain-modern/'):
        end = re.search(r'</header>',source[h1.end():],re.I)
        require(end,'Article header changed')
    else:
        end = re.search(r'</p>',source[h1.end():],re.I)
        require(end,'Article introduction changed')
    point = h1.end()+end.end()
    # Keep the actual written language for stand-alone Chinese pages.
    multilingual = 'LAB_I18N' in source or 'data-lab-language' in source
    image = '<img src="{0}{1}.webp" width="600" height="400" alt="{2}" decoding="async">'.format(ART,name,html.escape(zh,quote=True))
    if multilingual:
        image = image.replace('<img ', '<img class="fn-zh" lang="zh-CN" ') + image.replace('<img ', '<img class="fn-en" lang="en" ').replace(html.escape(zh,quote=True),html.escape(en,quote=True))
        caption = '<span class="fn-zh" lang="zh-CN">{}</span><span class="fn-en" lang="en">{}</span>'.format(caption,caption_en)
    style = ('<style>.field-notes-plate{max-width:600px;margin:1.6rem auto 2rem}.field-notes-plate img{display:block;'
             'width:100%;height:auto;border-radius:4px}.field-notes-plate figcaption{font:0.86rem/1.65 system-ui,sans-serif;'
             'margin-top:.65rem;opacity:.82}.field-notes-plate .fn-en,html[lang^=en] .field-notes-plate .fn-zh{display:none}'
             'html[lang^=en] .field-notes-plate img.fn-en{display:block}html[lang^=en] .field-notes-plate span.fn-en{display:inline}</style>')
    figure = '<figure '+marker+'>'+image+'<figcaption>'+caption+'</figcaption></figure>'
    require(source.count('</head>')==1,'Head changed')
    return (source[:point]+figure+source[point:]).replace('</head>',style+'</head>',1)

def active_root():
    config = subprocess.check_output(['nginx','-T'],stderr=subprocess.STDOUT).decode()
    live_index = origin('/blog/')
    roots = set()
    for rd in re.findall(r'(?:^|[;{}])\s*root\s+([^;{}]+);',config,re.M):
        root = Path(rd.strip('\x22\x27 ')).resolve()
        index = root/'blog/index.html'
        if str(root).startswith(os.environ['BLOG_ROOT_PREFIX']) and index.is_file() and index.read_bytes()==live_index:
            roots.add(root)
    require(len(roots)==1,'Could not uniquely identify the current blog')
    return roots.pop()

def run():
    with zipfile.ZipFile(sys.argv[0]) as bundle:
        routes = dict(json.loads(bundle.read('routes.json').decode()))
        assets = {ART+n.split('/')[1]:bundle.read(n) for n in bundle.namelist() if re.fullmatch(r'art/[a-z0-9-]+\.webp',n)}
    require(len(routes)==12 and len(assets)==24,'Incomplete image package')
    with open(os.environ['BLOG_PUBLISH_LOCK'],'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        root = active_root()
        updates = {}
        for uri in ['/blog/']+list(STORIES):
            target = root/uri.strip('/')/'index.html'
            require(target.resolve()==target and target.is_file(),'Unexpected article target: '+uri)
            original = target.read_bytes()
            require(original==origin(uri),'Live copy differs for '+uri)
            source = original.decode('utf-8')
            revised = patch_index(source,routes) if uri=='/blog/' else patch_story(source,uri,routes[uri])
            updates[uri] = target,original,revised.encode('utf-8')
        dest = root/ART.strip('/')
        require(not dest.is_symlink() and dest.resolve()==dest,'Unexpected image directory')
        for uri,data in assets.items():
            p = root/uri.lstrip('/')
            require(not p.is_symlink() and (not p.exists() or p.read_bytes()==data),'Image name collision')
        print('Validated 12 index entries and 2 article headers.')
        if '--check' in sys.argv:
            return
        backup = Path(tempfile.mkdtemp(prefix='weijia-blog-art-',dir=os.environ['BLOG_BACKUP_PARENT']))
        dest.mkdir(exist_ok=True,mode=0o755); dest.chmod(0o755)
        for uri,data in assets.items():
            p = root/uri.lstrip('/')
            if not p.exists():
                write_atomic(p,data,0o644)
            require(origin(uri)==data,'Image did not verify: '+uri)
        written=[]
        try:
            # Index is the last file switched; each file is independently recoverable.
            for uri in list(STORIES)+['/blog/']:
                target,old,new = updates[uri]
                require(target.read_bytes()==old,'Concurrent update to '+uri)
                if new!=old:
                    b=backup/uri.strip('/')/'index.html'
                    b.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(str(target),str(b))
                    require(b.read_bytes()==old,'Backup did not match')
                    write_atomic(target,new,target.stat().st_mode & 0o777)
                    written.append(uri)
                require(origin(uri)==new,'Published HTML did not verify: '+uri)
        except BaseException:
            for uri in reversed(written):
                p,old,new=updates[uri]
                if p.read_bytes()==new:
                    write_atomic(p,old,p.stat().st_mode & 0o777)
            raise
        print('LIVE: 12 index illustrations, 2 article figures, 24 verified WebP files. Backup: '+str(backup))
if __name__=='__main__':
    run()
