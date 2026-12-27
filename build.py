"""Builds index.html from src.html, the original portrait dots and the scroll script.
Projects and blog posts come from content.json.
Run: python3 build.py             writes index.html
     python3 build.py --colors    writes colors.html, the same site with a color switcher
     python3 build.py --preview   writes preview.html, with sample items to try the swipe
(needs ../site-original next to this folder)"""
import base64, hashlib, json, pathlib, re, sys
from html import escape as e
here = pathlib.Path(__file__).resolve().parent
orig = here.parent / 'site-original' / 'aarav-personal-site'
page = (orig / 'index.html').read_text()
raw = base64.b64decode(re.search(r"atob\('([^']+)'\)", page).group(1))
n = len(raw) // 10
keep = 109327  # the front-face dots; the rest were only drawn for turned heads
blob = (here / 'portrait.bin').read_bytes()  # written by collar.py: same dots, plus skin, shirt or jacket labels
assert len(blob) == keep * 11 and blob[:keep*6] == raw[:keep*6], 'portrait.bin does not match the original dots'
html = (here / 'src.html').read_text()

content = json.loads((here / 'content.json').read_text())
for x in content['blog']:  # long posts live in their own file; a line starting with ## is a heading
    if x.get('body_file'): x['body'] = (here / x['body_file']).read_text()
preview = '--preview' in sys.argv
for x in content['blog'] + content['projects']:  # only ordinary web links are allowed
    for k in ('link', 'github'):
        assert not x.get(k) or x[k].startswith('https://'), f'{x["title"]}: {k} must start with https://'
if preview:
    for k in ('two', 'three'):
        content['projects'].append({**{k2: content['projects'][0][k2] for k2 in ('image', 'image_text')}, **{'title': f'Sample {k}', 'summary': 'Sample text, only here to try the swipe.', 'built_with': 'Sample', 'github': 'https://github.com/aaravparakh'}})
        content['blog'].append({'title': f'Sample post {k}', 'date': 'Sample date', 'summary': 'Sample text, only here to try the swipe.', 'body': 'First sample paragraph.\n\nSecond sample paragraph.'})
NAMES = {'projects': 'projects', 'blog': 'posts'}
ARROW = '<svg viewBox="0 0 11 11" aria-hidden="true"><path d="M1 10 10 1M2.5 1H10v7.500"/></svg>'

def slug(x):
    return 'post-' + re.sub(r'[^a-z0-9]+', '-', x['title'].lower()).strip('-')

def act(kind, i, x, cls):
    """The one link or button that belongs to an item."""
    solid = cls.startswith('btn')
    if kind == 'projects' and x.get('github'):
        return f'<a class="{cls}" href="{e(x["github"])}" target="_blank" rel="noopener">{e(x.get("button", "Try it live."))}{" " + ARROW if solid else ""}</a>'
    if kind == 'blog' and x.get('link'):
        return f'<a class="{cls}" href="{e(x["link"])}" target="_blank" rel="noopener">Read post{" " + ARROW if solid else ""}</a>'
    if kind == 'blog' and x.get('body'):
        return f'<button class="{cls}" data-open="{slug(x)}">Read post</button>'
    return ''

def section(kind, empty):
    items = content[kind]
    if not items:
        return f'    <p class="lede">{e(empty)}</p>'
    out = [f'    <div class="track" tabindex="0" role="group" aria-label="{kind.title()}">']
    for i, x in enumerate(items):
        a = act(kind, i, x, 'btn solid')
        out.append(f'      <article class="slide"><h3 class="big">{e(x["title"])}</h3><p class="lede">{e(x["summary"])}</p>'
            + (f'<div class="btns">{a}</div>' if a else '')
            + (f'<dl><div><dt>Built with</dt><dd>{e(x["built_with"])}</dd></div></dl>' if x.get('built_with') else '')
            + (f'<p class="when">{e(x["date"])}</p>' if x.get('date') else '') + '</article>')
    out.append('    </div>\n    <div class="bar">')
    if len(items) > 1:
        for name, d in (('Previous', 'M15 6H2M7 1 2 6l5 5'), ('Next', 'M1 6h13M9 1l5 5-5 5')):
            out.append(f'      <button class="step" aria-label="{name}"><svg viewBox="0 0 16 12" aria-hidden="true"><path d="{d}"/></svg></button>')
        out.append('      <span class="count" aria-live="polite"></span>')
    out.append(f'      <button class="link" data-open="all-{kind}">All {NAMES[kind]}</button>\n    </div>')
    return '\n'.join(out)

def picture(x):
    data = base64.b64encode((here / x['image']).read_bytes()).decode()
    return f'data:image/{pathlib.Path(x["image"]).suffix[1:].replace("jpg", "jpeg")};base64,{data}'

def shots():
    return '  <div class="shots"><div class="strip">' + ''.join(
        f'<button class="shot" data-open="shot" data-i="{i}" aria-label="Enlarge the {e(x["title"])} screenshot"><img src="{picture(x)}" alt="{e(x["image_text"])}" draggable="false"><span class="grow"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M9.500 2H14v4.500M14 2 9 7M6.500 14H2V9.500M2 14l5-5"/></svg></span></button>'
        for i, x in enumerate(content['projects'])) + '</div></div>'

def dialogs():
    top = '<div class="dtop"><button class="btn" data-close="1">Close</button></div>'
    out = [f'<dialog id="shot" aria-label="Screenshot">{top}<div class="zoom"><img alt=""></div></dialog>']
    for kind in ('projects', 'blog'):
        if not content[kind]: continue
        rows = ''.join(f'<li><button class="name" data-go="{kind}:{i}">{e(x["title"])}</button><p>{e(x["summary"])}</p>{act(kind, i, x, "link")}</li>' for i, x in enumerate(content[kind]))
        out.append(f'<dialog id="all-{kind}" aria-label="All {NAMES[kind]}">{top}<h2>All {NAMES[kind]}</h2><ol class="all">{rows}</ol></dialog>')
    for i, x in enumerate(content['blog']):
        if x.get('body') and not x.get('link'):
            body = ''.join(f'<h3>{e(p.strip()[3:])}</h3>' if p.strip().startswith('## ') else f'<p>{e(p.strip())}</p>' for p in x['body'].split('\n\n') if p.strip())
            out.append(f'<dialog class="post" id="{slug(x)}" aria-label="{e(x["title"])}">{top}<article class="note"><h2>{e(x["title"])}</h2>' + (f'<p class="when">{e(x["date"])}</p>' if x.get('date') else '') + f'{body}</article></dialog>')
    return '\n'.join(out)

html = html.replace('__PROJECTS__', section('projects', 'The first project is coming soon.'))
html = html.replace('__BLOG__', section('blog', "Short posts on what I'm reading, building or changing my mind about. The first one is coming soon."))
html = html.replace('__SHOTS__', shots())
html = html.replace('__DIALOGS__', dialogs())
html = html.replace('__BLOB__', base64.b64encode(blob).decode())
glide = re.findall(r'<script>\n(/\* soft settle.*?)</script>', page, re.S)[0].strip()
# do not pull back up inside a section that is taller than the window
hook = 'ahead=Math.sign(d)===dir;'
assert glide.count(hook) == 1
glide = glide.replace(hook, hook + '\n      if(d<0&&s.offsetHeight>h+4)continue;')
# in-page links use the same glide, so nothing competes with the settle
ms = 'ms=380+Math.min(320,Math.abs(d));'
assert glide.count(ms) == 1 and glide.endswith('})();')
glide = glide.replace(ms, 'ms=380+Math.min(320,Math.abs(d))+Math.min(500,Math.abs(d)/6);')
start = 'const from=scrollY,d=to-from,'
assert glide.count(start) == 1
glide = glide.replace(start, 'going=aimed(to);' + start)
# leftover trackpad momentum must not cancel a menu click; a real scroll still does
for a, b in (("addEventListener(e,ev=>{stop();", "addEventListener(e,ev=>{if(menu&&raf&&e==='wheel'&&Math.abs(ev.deltaY)<12)return;stop();"),
             ("if(best!==null&&bd>1)glide(best);", "if(best!==null&&bd>1){menu=false;glide(best)}")):
    assert glide.count(a) == 1
    glide = glide.replace(a, b)
glide = glide[:-5] + """  /* keep the reader's place when the window changes size or a phone rotates */
  var going=-1,menu=false;
  function aimed(to){const max=document.documentElement.scrollHeight-innerHeight;return secs.findIndex(s=>Math.abs(Math.min(s.offsetTop,max)-to)<3)}
  let tops=secs.map(s=>s.offsetTop);
  addEventListener('resize',()=>{
    const now=secs.map(s=>s.offsetTop);
    if(now.every((v,j)=>v===tops[j]))return;
    /* mid-glide: finish at the section it was heading for */
    const to=raf?going:-1;
    if(to>=0){stop();tops=now;scrollTo({top:now[to],behavior:'instant'});last=scrollY;return}
    let i=0;while(i<tops.length-1&&scrollY>=tops[i+1]-2)i++;
    const f=i<tops.length-1?Math.max(0,scrollY-tops[i])/(tops[i+1]-tops[i]):0;
    stop();tops=now;
    scrollTo({top:now[i]+(i<now.length-1?f*(now[i+1]-now[i]):0),behavior:'instant'});last=scrollY;
  });
  document.addEventListener('click',e=>{
    const a=e.target.closest('a[href^="#"]');
    if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.button)return;
    e.preventDefault();stop();history.pushState(null,'',a.hash);menu=true;
    glide(Math.min(document.querySelector(a.hash).offsetTop,document.documentElement.scrollHeight-innerHeight));
  });
})();"""
html = html.replace('__GLIDE__', glide)
# colors: every palette lives in palettes.json, and "use" names the one on the site
palettes = json.loads((here / 'palettes.json').read_text())
looks, use = palettes['looks'], palettes['looks'][palettes['use']]
def light_of(h):
    v = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
for key, look in looks.items():
    for mode in ('light', 'dark'):
        c = look[mode]
        for a, b in (('ink', 'paper'), ('grey', 'paper'), ('accent', 'paper'), ('on', 'fill'), ('on2', 'second')):
            hi, lo = sorted((light_of(c[a]), light_of(c[b])), reverse=True)
            assert (hi + .05) / (lo + .05) >= 4.5, f'{key} {mode}: {a} on {b} is hard to read'
css = lambda c: ';'.join(f'--{k}:{v}' for k, v in c.items())
colors = '--colors' in sys.argv
html = html.replace('__LIGHT__', css(use['light'])).replace('__DARK__', css(use['dark']))
html = html.replace('__PAPER_LIGHT__', use['light']['paper']).replace('__PAPER_DARK__', use['dark']['paper']).replace('__FAVICON__', use['light']['ink'][1:])
html = html.replace('__LOOKS__\n', (''.join(f':root[data-look={k}]{{{css(v["light"])}}}\n:root.dark[data-look={k}]{{{css(v["dark"])}}}\n' for k, v in looks.items())
    + ''.join(f'.look[data-look={k}] i:first-child{{background:{v["light"]["suit"]}}}.look[data-look={k}] i:last-of-type{{background:{v["light"]["fill"]}}}\n' for k, v in looks.items())
    + """.looks{position:fixed;inset:auto 0 0;z-index:6;display:flex;gap:4px;overflow-x:auto;padding:8px var(--g);background:var(--paper);border-top:1px solid var(--ink)}
.look{flex:none;display:flex;align-items:center;min-height:44px;padding:0 14px;font:inherit;font-size:15px;color:inherit;background:none;border:1px solid transparent;cursor:pointer}
.look i{width:16px;height:16px}.look i:last-of-type{margin-right:9px}.look[aria-pressed=true]{border-color:var(--ink);font-weight:700}
main section{padding-bottom:calc(var(--g) + 62px)}
""") if colors else '')
if colors:
    html = html.replace('</main>', '</main>\n<div class="looks" role="group" aria-label="Color schemes">' + ''.join(f'<button class="look" data-look="{k}" aria-pressed="{str(k == palettes["use"]).lower()}"><i></i><i></i>{e(v["name"])}</button>' for k, v in looks.items()) + """</div>
<script>
document.querySelectorAll('.look').forEach(b=>b.onclick=()=>{document.documentElement.dataset.look=b.dataset.look;document.querySelectorAll('.look').forEach(x=>x.setAttribute('aria-pressed',x===b))});
</script>""")
# the browser may only run the scripts and styles in this file, and may load nothing from anywhere else
def hashes(tag):
    return ' '.join("'sha256-" + base64.b64encode(hashlib.sha256(x.encode()).digest()).decode() + "'" for x in re.findall(rf'<{tag}>(.*?)</{tag}>', html, re.S))
html = html.replace('__CSP__', f"default-src 'none'; script-src {hashes('script')}; style-src {hashes('style')}; img-src data:; base-uri 'none'; form-action 'none'")
assert '\u2014' not in html
(here / ('colors.html' if colors else 'preview.html' if preview else 'index.html')).write_text(html)
print(n, 'dots in original,', keep, 'kept,', len(html), 'bytes')
