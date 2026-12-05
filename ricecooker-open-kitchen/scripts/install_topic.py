"""Install the reviewed topic and one blog link in an existing Weijia Lab static release."""
import argparse
import fcntl
import hashlib
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('root', type=Path)
parser.add_argument('page_file', type=Path)
parser.add_argument('--apply', action='store_true')
args = parser.parse_args()
root = args.root.resolve()
blog = root / 'blog/index.html'
target = root / 'research/ricecooker-open-kitchen/index.html'
route = '/research/ricecooker-open-kitchen/'
page = args.page_file.read_bytes()
digest = lambda b: hashlib.sha256(b).hexdigest()
assert all(t.encode() in page for t in ['187.431','42,468.84','ordered-periods','2026-12-05'])
card = ('<article class="post-row" data-post data-category="research" lang="zh-CN" id="ricecooker-open-kitchen"><span class="post-no">新</span><div><div class="post-meta">交易与 AI 研究 · 2026.12.05</div><h3><a href="'+route+'">饭宝重新开锅：四万多 USDT，后来去了哪儿？</a></h3><p>翻 2022 年的月账，重排 42 期样本外结果，再查一份迟到 187 秒的纸面报价。</p></div><div class="post-end">交互专题<span class="arrow" aria-hidden="true">↗</span></div></article>').encode()
def put(path, data, mode):
    f=tempfile.NamedTemporaryFile(dir=str(path.parent), delete=False)
    try:
        with f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(f.name,mode)
        os.replace(f.name,str(path))
    finally:
        if os.path.exists(f.name):
            os.unlink(f.name)
def main():
    assert blog.resolve() == blog and target.resolve() == target
    before = blog.read_bytes()
    assert b'/blog/binance-2022-december-23/' in before
    if target.exists() and target.read_bytes()!=page:
        sys.exit('Existing topic differs. Kept existing file.')
    if card not in before and route.encode() in before:
        sys.exit('Existing blog link differs. Kept existing entry.')
    if card in before:
        after=before
    else:
        marker = re.search(rb'<article\b[^>]*\bdata-post\b[^>]*>',before)
        assert marker
        after=before[:marker.start()]+card+before[marker.start():]
    print('topic',digest(page),'blog before',digest(before),'blog after',digest(after))
    if not args.apply: return
    new_page=not target.exists()
    if new_page:
        target.parent.mkdir(parents=True,exist_ok=True)
        put(target,page,0o644)
    try:
        assert blog.read_bytes()==before, 'Concurrent blog change; please re-run'
        if after!=before:
            backup=Path(tempfile.mkdtemp(prefix='weijia-rice-blog-'))/'index.html'
            shutil.copy2(str(blog),str(backup))
            print('Previous blog saved in',backup)
            put(blog,after,blog.stat().st_mode & 0o777)
        assert target.read_bytes()==page and blog.read_bytes()==after
    except BaseException:
        if new_page and target.exists() and target.read_bytes()==page and route.encode() not in blog.read_bytes():
            target.unlink()
        raise
    print('Ricecooker topic installed.')
with open(os.path.join(tempfile.gettempdir(),'weijia-rice-topic-publish.lock'),'a') as lock:
    fcntl.flock(lock,fcntl.LOCK_EX)
    main()
