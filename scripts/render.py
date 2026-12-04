#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""render.py — roadmap.json -> self-contained responsive HTML (offline, phone-friendly).

Usage:
    python scripts/render.py roadmap.json -o roadmap.html

Schema: see references/roadmap-schema.md (top-level topic/goal/steps[];
each step has title/concepts/checkpoint/kind_hint/resources[{kind,title,url,reason}]).
"""
import argparse
import html
import json
import sys
from pathlib import Path

KIND_ZH = {"video": "视频", "article": "文章", "book": "书籍", "doc": "文档", "repo": "开源项目"}
KIND_EN = {"video": "Video", "article": "Article", "book": "Book", "doc": "Doc", "repo": "Repo"}
KIND_CLS = {"video": "k-video", "article": "k-article", "book": "k-book", "doc": "k-doc", "repo": "k-repo"}
HINT_ZH = {"video": "视频为主", "doc": "文档为主", "book": "书籍为主", "article": "文章为主", "repo": "实战为主"}
HINT_EN = {"video": "video-first", "doc": "docs-first", "book": "books-first", "article": "articles-first", "repo": "hands-on"}


def esc(s):
    return html.escape(str(s or ""))


def concepts_list(c):
    if isinstance(c, list):
        items = c
    else:
        items = str(c or "").split("\n")
    return "".join("<li>%s</li>" % esc(x) for x in items if x.strip())


def res_li(r, lang):
    kind = r.get("kind") if r.get("kind") in KIND_CLS else "doc"
    label = (KIND_ZH if lang == "zh" else KIND_EN).get(kind, kind)
    return (f'<li class="res"><span class="ktag {KIND_CLS[kind]}">{esc(label)}</span>'
            f'<a href="{esc(r.get("url"))}" target="_blank" rel="noopener">{esc(r.get("title"))}</a>'
            f'<p class="reason">{esc(r.get("reason"))}</p></li>')


def build_one(data, lang, idx=0):
    zh = lang == "zh"
    t = data.get("steps", [])
    tres = data.get("resources", [])   # 路线级资源：不挂具体阶段的综合补充阅读
    n_res = len(tres) + sum(len(s.get("resources", [])) + len(s.get("resources_alt", [])) for s in t)
    blocks = []
    for i, s in enumerate(t, 1):
        con_html = "<ul class='concepts'>%s</ul>" % concepts_list(s.get("concepts"))
        cp = s.get("checkpoint")
        cp_html = "<div class='checkpoint'>%s%s</div>" % (
            "过关标准：" if zh else "Checkpoint: ", esc(cp)) if cp else ""
        hint = (HINT_ZH if zh else HINT_EN).get(s.get("kind_hint"), "混合" if zh else "mixed")
        n0 = len(s.get("resources", []))
        blocks.append(f"""<div class="step" id="step-{idx}-{i}">
        <div class="step-head"><span class="step-no">{i:02d}</span>
          <h4>{esc(s.get('title'))}</h4>
          <span class="hint">{esc(hint)}</span>
          <span class="rcount" id="cnt-{idx}-{i}">{n0} {"个素材" if zh else "resources"}</span>
          <span class="done-flag" id="doneflag-{idx}-{i}" style="display:none">✅</span>
          <label class="donewrap"><input type="checkbox" id="done-{idx}-{i}" onchange="markDone({idx},{i},this.checked)"> {"标记完成" if zh else "done"}</label>
        </div>
        {con_html}
        {cp_html}
        <ul class="reslist" id="res-{idx}-{i}"></ul>
        <div class="quizwrap" id="quiz-{idx}-{i}" style="display:none">
          <div class="quiztitle">{"阶段自测" if zh else "Self-test"}</div>
          <ol class="quizlist"></ol>
        </div>
        <div class="toolrow">
          <button class="mini" onclick="toggleQuiz({idx},{i})">{"📝 阶段自测" if zh else "📝 self-test"}</button>
          <button class="mini" onclick="toggleNote({idx},{i})">{"✏️ 写笔记" if zh else "✏️ notes"}</button>
          <button class="mini" onclick="toggleAdd({idx},{i})">{"➕ 添加素材" if zh else "➕ add"}</button>
        </div>
        <div id="note-{idx}-{i}" style="display:none">
          <textarea class="notebox" id="notetext-{idx}-{i}" placeholder="{"记点学习笔记（自动保存本地）" if zh else "study notes (saved locally)"}" oninput="saveNote({idx},{i},this.value)"></textarea>
        </div>
        <div id="add-{idx}-{i}" style="display:none">
          <input class="addin" id="addt-{idx}-{i}" placeholder="{"素材名称" if zh else "title"}">
          <input class="addin" id="addu-{idx}-{i}" placeholder="https://...">
          <select class="addin" id="addk-{idx}-{i}">
            <option value="video">{"视频" if zh else "video"}</option><option value="article">{"文章" if zh else "article"}</option>
            <option value="book">{"书籍" if zh else "book"}</option><option value="doc">{"文档" if zh else "doc"}</option>
            <option value="repo">{"开源项目" if zh else "repo"}</option>
          </select>
          <button class="mini" onclick="addRes({idx},{i})">{"保存" if zh else "save"}</button>
        </div>
      </div>""")
    goal = data.get("goal")
    goal_html = "<p class='goal'>%s%s</p>" % ("目标：" if zh else "Goal: ", esc(goal)) if goal else ""
    extra = ""
    if tres:
        label = "主题级综合资源" if zh else "General resources"
        extra = "<h3 class='sub'>%s（%d）</h3><ul class='reslist'>%s</ul>" % (
            esc(label), len(tres), "".join(res_li(r, lang) for r in tres))
    prog = ('<div class="progresswrap"><div class="progressbar" id="pbar"></div>'
            '<span class="progresstext" id="ptext"></span></div>')
    return prog + f"""  <section class="topic" id="rm{idx}">
    <div class="topic-head">
      <h2>{esc(data.get('topic'))}</h2>
      <div class="meta"><span>{len(t)} {"个阶段" if zh else "steps"}</span><span>{n_res} {"个素材" if zh else "resources"}</span><span>{esc(data.get('generated_at', ''))}{" 规划" if zh else ""}</span></div>
    </div>
    {goal_html}
    {''.join(blocks)}
    {extra}
  </section>"""


def build(data, lang):
    zh = lang == "zh"
    # 多路线模式：顶层含 roadmaps[] 时同页展示全部（带锚点导航）
    roadmaps = data.get("roadmaps") or [data]
    n_steps = sum(len(r.get("steps", [])) for r in roadmaps)
    n_res = sum(len(r.get("resources", [])) for r in roadmaps) + \
            sum(len(s.get("resources", [])) for r in roadmaps for s in r.get("steps", []))
    sections = "".join(build_one(r, lang, i) for i, r in enumerate(roadmaps))
    nav = ""
    if len(roadmaps) > 1:
        links = "".join(f'<a href="#rm{i}">{esc(r.get("topic"))}</a>' for i, r in enumerate(roadmaps))
        nav = f'<nav>{links}</nav>'
    # JS 交互数据：每路线每阶段的素材双批+自测题（素材列表由 JS 渲染以支持换一批/添加/反馈）
    js_data = []
    for r in roadmaps:
        js_data.append([{
            "res": s.get("resources", []),
            "alt": s.get("resources_alt", []),
            "quiz": s.get("quiz", []),
        } for s in r.get("steps", [])])
    js_json = json.dumps(js_data, ensure_ascii=False).replace("</", "<\\/")

    ui = {
        "title": "学习路径索引" if zh else "Learning Roadmap",
        "stats": ("共 <b>{n}</b> 条路线 · <b>{s}</b> 个阶段 · <b>{r}</b> 个精选资源" if zh else
                  "<b>{n}</b> roadmaps · <b>{s}</b> steps · <b>{r}</b> curated resources").format(
                      n=len(roadmaps), s=n_steps, r=n_res),
        "sub": "静态页 · 离线可用 · 手机可读" if zh else "Static page · works offline · phone-friendly",
        "foot": "由 Teach Yourself Anything 生成 · 点链接直达资源 · 可打印" if zh else
                "Generated by Teach Yourself Anything · click links to open resources · printable",
    }
    return f"""<!DOCTYPE html>
<html lang="{'zh-CN' if zh else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ui['title']}</title>
<style>
:root {{ --ink:#1a2332; --line:#d8dee8; --accent:#0f62fe; --accent2:#ff6b35; --bg:#f6f8fb; }}
* {{ box-sizing:border-box; margin:0; }}
body {{ font-family:'PingFang SC','Microsoft YaHei',system-ui,sans-serif; background:var(--bg); color:var(--ink); line-height:1.7; }}
header {{ background:linear-gradient(135deg,#14213d,#1f3a5f); color:#fff; padding:28px 24px 20px; }}
header h1 {{ font-size:22px; letter-spacing:1px; }}
header .stats {{ margin-top:8px; font-size:13px; opacity:.85; font-variant-numeric:tabular-nums; }}
header .stats b {{ color:#ffb703; }}
.hdrbtns {{ margin-top:10px; display:flex; gap:8px; }}
.mini.hdr {{ background:rgba(255,255,255,.12); border-color:rgba(255,255,255,.3); color:#fff; }}
.mini.hdr:hover {{ background:rgba(255,255,255,.25); color:#fff; }}
nav {{ background:#fff; border-bottom:1px solid var(--line); padding:10px 16px; display:flex; flex-wrap:wrap; gap:8px; position:sticky; top:0; z-index:9; }}
nav a {{ font-size:13px; color:var(--accent); text-decoration:none; border:1px solid var(--line); border-radius:14px; padding:3px 12px; }}
nav a:hover {{ background:var(--accent); color:#fff; }}
main {{ max-width:900px; margin:0 auto; padding:20px 16px 60px; }}
.topic {{ background:#fff; border:1px solid var(--line); border-radius:10px; margin-top:26px; overflow:hidden; }}
.topic-head {{ background:linear-gradient(90deg,#eef3fa,transparent); border-left:4px solid var(--accent); padding:14px 18px; }}
.topic-head h2 {{ font-size:19px; }}
.meta {{ margin-top:4px; font-size:12px; color:#5a6b82; display:flex; gap:14px; font-variant-numeric:tabular-nums; }}
.goal {{ padding:10px 18px; font-size:14px; color:#33415c; background:#fbfcfe; border-bottom:1px dashed var(--line); }}
.step {{ padding:14px 18px; border-top:1px solid var(--line); }}
.step-head {{ display:flex; align-items:baseline; gap:10px; flex-wrap:wrap; }}
.step-no {{ font-family:Consolas,monospace; font-size:13px; color:var(--accent2); font-weight:700; }}
.step-head h4 {{ font-size:16px; display:inline; }}
.hint, .rcount {{ font-size:11px; color:#5a6b82; border:1px solid var(--line); border-radius:10px; padding:1px 8px; }}
.concepts {{ margin:8px 0 0 8px; padding-left:18px; font-size:13.5px; color:#33415c; }}
.checkpoint {{ margin-top:8px; font-size:13px; background:#fff7ed; border-left:3px solid var(--accent2); padding:6px 10px; border-radius:4px; }}
.reslist {{ list-style:none; margin-top:10px; display:flex; flex-direction:column; gap:8px; }}
.res {{ font-size:13.5px; padding:7px 10px; background:#f6f8fb; border-radius:6px; }}
.res a {{ color:var(--accent); text-decoration:none; font-weight:600; word-break:break-all; }}
.res a:hover {{ text-decoration:underline; }}
.reason {{ margin-top:2px; font-size:12px; color:#6b7a90; }}
.ktag {{ display:inline-block; font-size:11px; border-radius:3px; padding:0 6px; margin-right:8px; color:#fff; }}
.k-video {{ background:#c2410c; }} .k-article {{ background:#0f62fe; }} .k-book {{ background:#7c3aed; }} .k-doc {{ background:#0d9488; }} .k-repo {{ background:#334155; }}
footer {{ text-align:center; font-size:12px; color:#8a97a8; padding:18px; }}
h3.sub {{ padding:0 18px; margin-top:14px; font-size:15px; }}
.resbtns, .toolrow {{ padding:6px 18px 0; display:flex; gap:8px; align-items:center; }}
.mini {{ font-size:12px; border:1px solid var(--line); background:#fff; border-radius:12px; padding:2px 10px; cursor:pointer; color:var(--ink); }}
.mini:hover {{ border-color:var(--accent); color:var(--accent); }}
.batchdot {{ font-size:11px; color:#8a97a8; }}
.quizwrap {{ margin:10px 18px 0; border:1px solid var(--line); border-radius:8px; padding:10px 14px; background:#fbfcfe; }}
.quiztitle {{ font-size:13px; font-weight:700; margin-bottom:6px; }}
.quizlist {{ padding-left:18px; font-size:13px; }}
.ans {{ color:#0d9488; margin-top:2px; }}
.notebox {{ display:block; width:calc(100% - 36px); margin:8px 18px 0; min-height:70px; border:1px solid var(--line); border-radius:6px; padding:8px; font-family:inherit; font-size:13px; }}
.addin {{ margin:8px 4px 0 0; border:1px solid var(--line); border-radius:6px; padding:4px 8px; font-size:13px; }}
#add-0-1, .addrow {{ margin:8px 18px 0; }}
.donewrap {{ font-size:12px; color:#5a6b82; margin-left:auto; }}
.done-flag {{ color:#0d9488; }}
.progresswrap {{ max-width:900px; margin:14px auto 0; padding:0 16px; position:relative; height:18px; }}
.progressbar {{ height:8px; background:#e8edf4; border-radius:4px; overflow:hidden; }}
.progressbar > i {{ display:block; height:100%; background:var(--accent); border-radius:4px; transition:width .3s; }}
.progresstext {{ position:absolute; right:16px; top:0; font-size:12px; color:#5a6b82; }}
.fb {{ cursor:pointer; margin-left:6px; font-size:12px; color:#8a97a8; }}
@media (max-width:640px) {{ .step-head {{ align-items:flex-start; flex-direction:column; gap:4px; }} main {{ padding:12px 10px 40px; }} nav {{ padding:8px 10px; }} }}
@media print {{ nav {{ display:none; }} body {{ background:#fff; }} .topic {{ border:none; }} }}
</style>
</head>
<body>
<header><h1>{ui['title']}</h1>
<div class="stats">{ui['stats']}　|　{ui['sub']}</div>
<div class="hdrbtns"><button class="mini hdr" onclick="exportProgress()">{"⬇ 导出进度" if zh else "⬇ export"}</button>
<button class="mini hdr" onclick="importProgress()">{"⬆ 导入进度" if zh else "⬆ import"}</button></div></header>
{nav}
<main>
{sections}
</main>
<footer>{ui['foot']}</footer>
<script>
var DATA = {js_json};
var ZH = {'true' if zh else 'false'};
function batches(idx,i){{ var s=DATA[idx][i-1]; var b=[s.res]; if((s.alt||[]).length) b.push(s.alt); var ex=JSON.parse(localStorage.getItem('tya-extra-'+idx+'-'+i)||'[]'); if(ex.length) b.push(ex); return b; }}
function resHtml(r,idx,i,bi,n){{ var kind=r.kind||'doc';
  return '<li class="res"><span class="ktag k-'+kind+'">'+kind+'</span>'
    +'<a href="'+r.url+'" target="_blank" rel="noopener">'+r.title+'</a>'
    +'<span class="fb" onclick="fb('+idx+','+i+','+bi+','+n+',1)">👍'+fbN(idx,i,bi,n,1)+'</span>'
    +'<span class="fb" onclick="fb('+idx+','+i+','+bi+','+n+',-1)">👎'+fbN(idx,i,bi,n,-1)+'</span>'
    +'<p class="reason">'+(r.reason||'')+'</p></li>'; }}
function fbN(idx,i,bi,n,v){{ return localStorage.getItem('tya-fb-'+idx+'-'+i+'-'+bi+'-'+n+'-'+v)||0 }}
function fb(idx,i,bi,n,v){{ var k='tya-fb-'+idx+'-'+i+'-'+bi+'-'+n+'-'+v; localStorage.setItem(k,(+fbN(idx,i,bi,n,v))+1); renderRes(idx,i,bi); }}
function renderRes(idx,i,bi){{ var bs=batches(idx,i); var eff=bi%bs.length; var b=bs[eff];
  document.getElementById('res-'+idx+'-'+i).innerHTML=b.map(function(r,n){{ return resHtml(r,idx,i,eff,n); }}).join('');
  document.getElementById('cnt-'+idx+'-'+i).textContent=b.length+(ZH?' 个素材':' resources');
  var bd=document.getElementById('bd-'+idx+'-'+i); if(bd) bd.textContent=bs.length>1?((ZH?'第':'batch ')+((eff)+1)+(ZH?'批':'')):''; }}
function toggleBatch(idx,i){{ var k='tya-batch-'+idx+'-'+i; var b=(+localStorage.getItem(k)||0)+1; localStorage.setItem(k,b); renderRes(idx,i,b); }}
function toggleQuiz(idx,i){{ var w=document.getElementById('quiz-'+idx+'-'+i); var open=w.style.display==='none'; w.style.display=open?'block':'none';
  if(open && !w.dataset.done){{ w.dataset.done=1; var s=DATA[idx][i]; var ol=w.querySelector('.quizlist');
    ol.innerHTML=(s.quiz||[]).map(function(q){{ return '<li>'+q.q+'<div class="ans" style="display:none">✓ '+q.a+'</div>'
      +'<button class="mini ansbtn">'+(ZH?'看答案':'answer')+'</button></li>'; }}).join('');
    ol.onclick = function(e){{ var t=e.target; if(t.classList && t.classList.contains('ansbtn')){{ var a=t.previousElementSibling; a.style.display=a.style.display==='none'?'block':'none'; }} }}; }} }}
function toggleNote(idx,i){{ var w=document.getElementById('note-'+idx+'-'+i); var open=w.style.display==='none'; w.style.display=open?'block':'none';
  if(open) document.getElementById('notetext-'+idx+'-'+i).value=localStorage.getItem('tya-note-'+idx+'-'+i)||''; }}
function saveNote(idx,i,v){{ localStorage.setItem('tya-note-'+idx+'-'+i,v) }}
function toggleAdd(idx,i){{ var w=document.getElementById('add-'+idx+'-'+i); w.style.display=w.style.display==='none'?'block':'none'; }}
function addRes(idx,i){{ var t=document.getElementById('addt-'+idx+'-'+i).value; var u=document.getElementById('addu-'+idx+'-'+i).value;
  var k=document.getElementById('addk-'+idx+'-'+i).value; if(!t||!u) return;
  var ex=JSON.parse(localStorage.getItem('tya-extra-'+idx+'-'+i)||'[]'); ex.push({{kind:k,title:t,url:u,reason:(ZH?'手动添加':'added manually')}});
  localStorage.setItem('tya-extra-'+idx+'-'+i,JSON.stringify(ex));
  var b=batches(idx,i).length-1; renderRes(idx,i,b);
  document.getElementById('addt-'+idx+'-'+i).value=''; document.getElementById('addu-'+idx+'-'+i).value=''; }}
function markDone(idx,i,done){{ var k='tya-done-'+idx+'-'+i; if(done) localStorage.setItem(k,'1'); else localStorage.removeItem(k);
  document.getElementById('doneflag-'+idx+'-'+i).style.display=done?'inline':'none'; progress(); }}
function progress(){{ var total=0,done=0; DATA.forEach(function(steps,idx){{ steps.forEach(function(s,i){{ total++;
  if(localStorage.getItem('tya-done-'+idx+'-'+(i+1))) done++; }}); }});
  var pct=total?Math.round(done/total*100):0; var bar=document.getElementById('pbar');
  if(bar){{ bar.innerHTML='<i style="width:'+pct+'%"></i>';
  document.getElementById('ptext').textContent=done+'/'+total+' ('+pct+'%)'+(ZH?' · 完成':' done'); }} }}
function exportProgress(){{ var dump={{}}; for(var k in localStorage){{ if(k.indexOf('tya-')===0) dump[k]=localStorage.getItem(k); }}
  var blob=new Blob([JSON.stringify(dump,null,1)],{{type:'application/json'}});
  var a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download='roadmap-progress.json'; a.click(); }}
function importProgress(){{ var inp=document.createElement('input'); inp.type='file'; inp.accept='.json';
  inp.onchange=function(){{ var f=inp.files[0]; if(!f) return; var rd=new FileReader();
    rd.onload=function(){{ try{{ var dump=JSON.parse(rd.result); var n=0;
      for(var k in dump){{ if(k.indexOf('tya-')===0){{ localStorage.setItem(k,dump[k]); n++; }} }}
      location.reload(); }} catch(e){{ alert((ZH?'导入失败：':'import failed: ')+e); }} }};
    rd.readAsText(f); }}; inp.click(); }}
(function restore(){{ DATA.forEach(function(steps,idx){{ steps.forEach(function(s,i){{ var j=i+1; renderRes(idx,j,+localStorage.getItem('tya-batch-'+idx+'-'+j)||0);
  if(localStorage.getItem('tya-done-'+idx+'-'+j)){{ var f=document.getElementById('doneflag-'+idx+'-'+j); if(f) f.style.display='inline';
  var c=document.getElementById('done-'+idx+'-'+j); if(c) c.checked=true; }} }}); }}); progress(); }})();
</script>
</body>
</html>"""


def main():
    ap = argparse.ArgumentParser(description="roadmap.json -> shareable HTML")
    ap.add_argument("input", help="roadmap JSON file")
    ap.add_argument("-o", "--output", default=None, help="output HTML path (default: <input>.html)")
    ap.add_argument("--lang", default=None, choices=["zh", "en"], help="UI language (auto-detect if omitted)")
    a = ap.parse_args()
    data = json.loads(Path(a.input).read_text(encoding="utf-8"))
    # 语言优先级：--lang 参数 > JSON 显式 lang 字段 > 按 topic 文本自动检测
    # （多路线模式顶层无 topic，检测样本取第一条路线的 topic）
    sample = data.get("topic") or ((data.get("roadmaps") or [{}])[0].get("topic")) or "x"
    if a.lang:
        lang = a.lang
    elif data.get("lang") in ("en", "zh"):
        lang = data["lang"]
    else:
        lang = "en" if all(ord(c) < 128 for c in sample) else "zh"
    out = Path(a.output) if a.output else Path(a.input).with_suffix(".html")
    out.write_text(build(data, lang), encoding="utf-8")
    rms = data.get("roadmaps") or [data]
    n = sum(len(r.get("steps", [])) for r in rms)
    print(f"OK {out} ({out.stat().st_size // 1024} KB, {len(rms)} roadmaps, {n} steps)")


if __name__ == "__main__":
    sys.exit(main())
