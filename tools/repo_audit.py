"""Inventory tracked source/docs and run reproducible, offline static checks."""
import argparse
import ast
from collections import Counter, defaultdict
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json
import re
import subprocess
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
TYPES = {'.js', '.mjs', '.cjs', '.py', '.html', '.in', '.md', '.json'}
EXECUTABLE = {'', 'module', 'application/javascript', 'text/javascript', 'text/ecmascript'}
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(\s*(<[^>\n]+>|[^\s)]+)")
FRAGMENT = re.compile(r'\{\{[A-Z_]+\}\}|@@[a-zA-Z_]+@@|__[A-Z_]+__')

class HTML(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.scripts, self.links = [], []
        self.active = None
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'script':
            self.active = (self.getpos()[0], a.get('type', ''), bool(a.get('src')), [])
        for name in (['src'] if tag in {'script','img','iframe','source'} else ['href'] if tag in {'a','link'} else []):
            if a.get(name):
                self.links.append((self.getpos()[0], a[name]))
    def handle_data(self, data):
        if self.active:
            self.active[-1].append(data)
    def handle_endtag(self, tag):
        if tag == 'script' and self.active:
            self.scripts.append(self.active)
            self.active = None

def files(extra, commit):
    args=['git','ls-tree','-r','--name-only','-z',commit] if commit else ['git','ls-files','-z']
    raw=subprocess.check_output(args,cwd=ROOT).decode('utf-8').split('\0')
    yield from (ROOT/p for p in sorted(set(filter(None,raw))|set(extra)))

def md_links(text):
    fence=None
    for line_no,line in enumerate(text.splitlines(),1):
        if match:=re.match(r'^\s*(`{3,}|~{3,})',line):
            ch=match[1][0]
            if fence is None:fence=ch
            elif ch==fence:fence=None
            continue
        if fence is None:
            for m in LINK.finditer(line):
                yield line_no,m.group(1).strip('<>')

def module_links(text):
    quoted=re.compile(r"(?m)^[ \t]*(?:import[ \t]+(?:[^'\";]+?[ \t]+from[ \t]+)?|export[^'\";\n]*?[ \t]+from[ \t]+)['\"](\.{1,2}/[^'\"]+)['\"]")
    yield from ((text.count('\n',0,m.start())+1,m[1]) for m in quoted.finditer(text))

JS_CACHE = {}

def javascript_source(rel, code, read_text):
    # cfd.js is a build input. Check the actual JSON expansion used by its builder.
    if rel == 'research/ssw/02-separation-model/model/cfd.js':
        marker = '/*__CFD_FIELDS__*/'
        if code.count(marker) != 1:
            raise ValueError('Expected one CFD data marker')
        data = read_text('research/ssw/02-separation-model/model/fields.json')
        json.loads(data)
        return code.replace(marker, data, 1)
    return code

def generated_import(rel, uri):
    # Exact build-time rewrites, not a general exemption for missing imports.
    return {
        ('game/v05-unified/rig.js', './vendor/three.module.js'):
            ('game/v05-unified/build.py', 'game/v05-release/vendor/three.module.js'),
        ('game/v0721/view.js', './skin.js'):
            ('game/v0721/build.py', 'game/v072/skin.js'),
        ('game/v0721/view.js', './walk.js'):
            ('game/v0721/build.py', 'game/v072/walk.js'),
        ('game/v08/base/human.js', '../v05-release/vendor/three.module.js'):
            ('game/v08/base/build.py', 'game/v05-release/vendor/three.module.js'),
        ('game/v08/base/human.js', './asset.js'):
            ('game/v08/base/build.py', 'game/v0731/mpfb-player.json'),
    }.get((rel, uri))

def check_js(code, module):
    key = (sha256(code.encode('utf-8')).hexdigest(), module)
    if key in JS_CACHE:
        return JS_CACHE[key]
    error = subprocess.run(['node','--check','--input-type='+('module' if module else 'commonjs')],
                          input=code, text=True, capture_output=True).stderr
    JS_CACHE[key] = error
    return error

def scan(extra=(), commit=None):
    counts, sizes, duplicate, issues = Counter(),Counter(),defaultdict(list),[]
    parsed=Counter()
    JS_CACHE.clear()
    nodes=list(files(extra,commit))
    def tracked_text(path):
        return (subprocess.check_output(['git','show',f'{commit}:{path}'],cwd=ROOT).decode('utf-8')
                if commit else (ROOT/path).read_text(encoding='utf-8'))
    available={p.relative_to(ROOT).as_posix() for p in nodes}
    for f in nodes:
        rel=f.relative_to(ROOT).as_posix()
        read = (lambda:subprocess.check_output(['git','show',f'{commit}:{rel}'],cwd=ROOT)) if commit else f.read_bytes
        suffix=f.suffix.lower()
        counts[suffix or '(none)']+=1
        if not commit and not f.is_file():
            issues.append([rel,0,'missing tracked path',rel]);continue
        b=read(); sizes[suffix or '(none)']+=len(b)
        if suffix not in TYPES:continue
        duplicate[sha256(b).hexdigest()].append(rel)
        text=b.decode('utf-8-sig',errors='strict')
        links=[]
        if suffix=='.md':
            links=list(md_links(text));parsed['markdown_files']+=1
        elif suffix=='.py':
            parsed['python_sources']+=1
            try:ast.parse(text,filename=rel)
            except SyntaxError as e:issues.append([rel,e.lineno,'python syntax',e.msg])
        elif suffix=='.json':
            parsed['json_files']+=1
            try:json.loads(text)
            except ValueError as e:issues.append([rel,0,'json parse',str(e)])
        elif suffix in {'.js','.mjs','.cjs'}:
            parsed['js_sources']+=1
            links=list(module_links(text))
            try:
                checked = javascript_source(rel, text, tracked_text)
                if checked != text: parsed['expanded_js_templates'] += 1
                if e:=check_js(checked,suffix!='.cjs'):issues.append([rel,0,'js syntax',e.splitlines()[-3]])
            except (ValueError, OSError, subprocess.CalledProcessError) as error:
                issues.append([rel,0,'js template input',str(error)])
        elif suffix in {'.html','.in'}:
            h=HTML();h.feed(text);h.close()
            links=h.links;parsed['html_or_template']+=1
            for n,kind,external,parts in h.scripts:
                c=''.join(parts)
                if external or kind not in EXECUTABLE or not c.strip():continue
                if FRAGMENT.search(c) and (suffix=='.in' or 'motion-stages' in rel or 'scan-preview' in rel):
                    # A template has substitution tokens; check its output at build time.
                    parsed['template_inline_skipped']+=1;continue
                if kind=='module':links.extend((n+line-1,path) for line,path in module_links(c))
                parsed['html_inline_js']+=1
                if e:=check_js(c,kind=='module'):issues.append([rel,n,'inline js syntax',e.splitlines()[-3]])
        for n,uri in links:
            u=urlsplit(uri)
            if u.scheme or u.netloc or not u.path or FRAGMENT.search(u.path):continue
            target=(ROOT/unquote(u.path.lstrip('/')) if u.path.startswith('/') else f.parent/unquote(u.path)).resolve()
            if not target.is_relative_to(ROOT):continue
            candidate=target.relative_to(ROOT).as_posix()
            present=candidate in available or any(p.startswith(candidate.rstrip('/')+'/') for p in available)
            if not present:
                rewrite=generated_import(rel,uri)
                if rewrite and all(path in available for path in rewrite):
                    parsed['build_time_imports']+=1
                elif rel=='game/v0731/human.js' and uri=='./asset.js':
                    parsed['generated_imports']+=1 # build.py embeds the verified MPFB2 JSON.
                elif rel in {'game/v071/tests/baseline/rig-motion-pass.js','game/v072/tests/baseline/rig-motion-pass.js'} and uri=='../v05-release/vendor/three.module.js':
                    parsed['baseline_text_imports']+=1 # Comparison harness replaces this text before import.
                else:issues.append([rel,n,'local link',uri])
    return {'extension_counts':dict(counts),'extension_bytes':dict(sizes),'checked':dict(parsed),
            'duplicate_sets':[arr for arr in duplicate.values() if len(arr)>1], 'issues':issues}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--extra',action='append',default=[])
    p.add_argument('--ref',help='Audit the exact tracked bytes of a commit instead of the worktree')
    p.add_argument('--output',type=Path)
    p.add_argument('--fail-on-issues',action='store_true')
    args=p.parse_args()
    result=scan(args.extra,args.ref)
    s=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if args.output:args.output.write_text(s,encoding='utf-8')
    else:print(s,end='')
    if args.fail_on_issues and result['issues']:raise SystemExit(1)
if __name__=='__main__':main()
