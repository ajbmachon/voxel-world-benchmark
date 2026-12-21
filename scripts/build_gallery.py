#!/usr/bin/env python3
"""Build the unified voxel-world-benchmark repo from all local runs."""
import json, os, re, html as H, shutil, pathlib

HOME = pathlib.Path.home()
SRC_DS  = HOME / ".hermes/shared/voxel-bench"
SRC_GL  = HOME / ".hermes/shared/qwen4-loop-test/voxel"
SRC_LAB = HOME / ".hermes/shared/voxel-loop-lab"
OUT     = HOME / "Projects/voxel-world-benchmark"

WORLD_TITLES = {
    "medieval-castle": "Medieval Castle", "mediterranean-harbor": "Mediterranean Harbor",
    "floating-sky-island": "Floating Sky Island", "pirate-cove": "Pirate Cove",
    "jungle-temple": "Jungle Temple", "treehouse-village": "Treehouse Village",
    "cyberpunk-alley": "Cyberpunk Alley", "alpine-village": "Alpine Village",
}

ENTRIES = []

if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

# ---------------- DeepSeek: 8 worlds ----------------
ds_root = OUT / "deepseek-v4.1-flash-1214"
ds_stats = json.loads((SRC_DS / "benchmark-stats.json").read_text())
for s in ds_stats["scenes"]:
    wid = s["id"]
    dst = ds_root / wid
    dst.mkdir(parents=True)
    for fn in ("index.html", "hero.png", "prompt.md"):
        shutil.copy2(SRC_DS / wid / fn, dst / fn)
    ENTRIES.append({
        "id": f"ds/{wid}", "model": "DeepSeek-V4.1-Flash-1214", "family": "deepseek",
        "host": "2x DGX Spark (TensorFold, 256k ctx)", "mode": "standard", "arm": "dsv41",
        "world": wid, "world_title": WORLDS_TITLE if False else WORLD_TITLES[wid],
        "title": s["title"], "status": "working", "fix": "", "note": "0 console errors",
        "tokens": s["output_tokens"], "reasoning": None, "wall_s": None,
        "html_bytes": os.path.getsize(dst / "index.html"), "colours": None,
        "voxels": s["rendered_voxels"], "href": f"deepseek-v4.1-flash-1214/{wid}/index.html",
        "thumb": f"deepseek-v4.1-flash-1214/{wid}/hero.png",
    })

# ---------------- Glimmer ----------------
gl_root = OUT / "muse-glimmer-1.5"
GL = [
    # effort, src_arm, world, tokens, wall_s, status, colours, fix, use_fixed_src
    ("medium", "glimmer_med_s1", "pirate-cove", 9371, 148.5, "working", 900, "", False),
    ("medium", "glimmer_med_s1", "alpine-village", 7978, 132.2, "repaired", 621,
     "crashed Chromium (V8 OOM). pine() called box(x,h+1,z,1,2*s,C.trunkDark) without the depth "
     "argument, so the colour integer (4,857,365) was used as the z-loop bound and the page allocated "
     "voxels forever. Added depth=1; also pulled the camera back from inside the trees to (38,30,50).",
     True),
    ("xhigh", "glimmer_xhigh_s1", "pirate-cove", 43336, 807.3, "working", 949, "", False),
    ("xhigh", "glimmer_xhigh_s1", "alpine-village", 40516, 802.5, "working", 610, "", False),
]
for effort, arm, wid, tok, wall, status, colours, fix, use_fixed in GL:
    if use_fixed:
        src_html = SRC_GL / arm / wid / "fixed" / "index.html"
        src_png  = SRC_GL / arm / wid / "fixed" / "shot.png"
    else:
        src_html = SRC_GL / arm / wid / "index.html"
        src_png  = SRC_GL / arm / wid / "shot.png"
    dst = gl_root / effort / wid
    dst.mkdir(parents=True)
    shutil.copy2(src_html, dst / "index.html")
    shutil.copy2(src_png, dst / "preview.png")
    ENTRIES.append({
        "id": f"gl/{effort}/{wid}", "model": "Muse-Glimmer-1.5-30B NVFP4", "family": "glimmer",
        "host": "1x DGX Spark (8 streams, 320k ctx)", "mode": "standard",
        "arm": f"glimmer_{effort}", "world": wid, "world_title": WORLD_TITLES[wid],
        "title": f"{WORLD_TITLES[wid]} ({effort} effort)", "status": status, "fix": fix,
        "note": "0 console errors" if status != "broken" else "",
        "tokens": tok, "reasoning": None, "wall_s": wall,
        "html_bytes": os.path.getsize(dst / "index.html"), "colours": colours, "voxels": None,
        "href": f"muse-glimmer-1.5/{effort}/{wid}/index.html",
        "thumb": f"muse-glimmer-1.5/{effort}/{wid}/preview.png",
    })

# ---------------- Loop lab arms ----------------
ARM_META = {
    "stock_t1_med":   ("Qwen4 35B-A3B", "qwen4", "Mac (Sushi STQ)", "standard", "medium", ""),
    "vox_stock_t1":   ("Qwen4 35B-A3B", "qwen4", "Mac (Sushi STQ)", "standard", "default", ""),
    "loop_t3_med":    ("Qwen4 35B-A3B", "qwen4", "Mac (Sushi STQ)", "looped", "medium", "loop x3"),
    "vox_loop_t3":    ("Qwen4 35B-A3B", "qwen4", "Mac (Sushi STQ)", "looped", "default", "loop x3"),
    "vox_loop_t3_high": ("Qwen4 35B-A3B", "qwen4", "Mac (Sushi STQ)", "looped", "high", "loop x3, high effort"),
    "vox_loop_t3cap": ("Qwen4 35B-A3B", "qwen4", "Mac (Sushi STQ)", "looped", "default", "loop x3 + thinking cap"),
    "vox_loop_t3cd":  ("Qwen4 35B-A3B", "qwen4", "Mac (Sushi STQ)", "looped", "default", "loop x3 + CD"),
    "spark_stock":    ("Qwen3.8-Flash-Next", "qwen38", "2x DGX Spark (TensorFold)", "standard", "default", ""),
    "spark_loop4":    ("Qwen3.8-Flash-Next", "qwen38", "2x DGX Spark (TensorFold)", "looped", "default", "loop x4 (4-pass adapter)"),
    "inkling_high":   ("Inkling 2 Mini", "inkling", "Mac (mtplx)", "standard", "high", ""),
    "inkling_xhigh":  ("Inkling 2 Mini", "inkling", "Mac (mtplx)", "standard", "xhigh", ""),
}
FAMILY_DIR = {"qwen4": "qwen4-35b-a3b", "qwen38": "qwen3.8-flash-next", "inkling": "inkling-2-mini"}

# stats from the lab's verified results (latest row per arm/world with canvas info)
vr = {}
for l in (SRC_LAB / "voxel_results.jsonl").read_text().splitlines():
    if not l.strip(): continue
    r = json.loads(l)
    vr[(r["arm"], r["world"])] = r

# parsed entries from the old verified gallery (has px/colours/status/fix text)
gal = (SRC_LAB / "gallery_fixed.html").read_text()
cards = re.findall(r'<section class="card" data-model="([^"]*)" data-world="([^"]*)" data-status="([^"]*)">(.*?)</section>', gal, re.S)
seen = set()
for model, world_label, status, body in cards:
    href = re.search(r'class="open"><a href="([^"]+)"', body)
    img  = re.search(r'<img src="([^"]+)"', body)
    h2   = re.search(r'<h2>(.*?)</h2>', body)
    meta = re.search(r'<p class="meta">(.*?)</p>', body, re.S)
    why  = re.search(r'<p class="why">(.*?)</p>', body, re.S)
    href = H.unescape(href.group(1)) if href else ""
    if not href.startswith("voxel/"):
        continue  # repair rounds skipped
    arm = href.split("/")[1]
    wid = href.split("/")[2]
    if (arm, wid) in seen: continue
    seen.add((arm, wid))
    if not isinstance(model, str) or not model: continue
    model_name, fam, host, mode, effort, note = ARM_META[arm]
    r = vr.get((arm, wid), {})
    colours = None
    m = re.search(r'colours\s+(\d+)', meta.group(1)) if meta else None
    if m: colours = int(m.group(1))
    fix = "" if status == "working" else H.unescape(why.group(1)).strip() if why else ""
    # normalize world
    src_dir = SRC_LAB / "voxel" / arm / wid
    if not (src_dir / "index.html").exists():
        continue
    dst = OUT / FAMILY_DIR[fam] / arm / wid
    dst.mkdir(parents=True)
    shutil.copy2(src_dir / "index.html", dst / "index.html")
    if (src_dir / "shot.png").exists():
        shutil.copy2(src_dir / "shot.png", dst / "shot.png")
    ENTRIES.append({
        "id": f"{arm}/{wid}", "model": model_name, "family": fam, "host": host,
        "mode": mode, "arm": arm, "effort": effort, "world": wid,
        "world_title": WORLD_TITLES.get(wid, world_label),
        "title": f"{arm} / {wid}", "status": status, "fix": fix,
        "note": "" if status != "working" else "0 console errors",
        "tokens": r.get("completion_tokens"), "reasoning": r.get("reasoning_tokens"),
        "wall_s": r.get("wall_s"), "html_bytes": (dst / "index.html").stat().st_size,
        "colours": colours, "voxels": None,
        "href": f"{FAMILY_DIR[fam]}/{arm}/{wid}/index.html",
        "thumb": f"{FAMILY_DIR[fam]}/{arm}/{wid}/shot.png" if (src_dir / "shot.png").exists() else "",
    })

# ---------------- fixed/ repaired artifacts (lab convention) ----------------
fixed_src = [
    ("fixed/stock_t1_medieval-castle_repaired", "Qwen4 35B-A3B", "qwen4", "standard", "max",
     "Qwen4 stock", "medieval-castle",
     "deleted a no-op line whose typo (`0?`) broke parsing"),
    ("fixed/spark_loop4_medieval-castle_repaired", "Qwen3.8-Flash-Next", "qwen38", "looped", "default",
     "Qwen3.8 4-pass", "medieval-castle",
     "setColorAt needs a THREE.Color, not a hex number"),
    ("fixed/stock_t1_cyberpunk-alley_repaired", "Qwen4 35B-A3B", "qwen4", "standard", "max",
     "Qwen4 stock", "cyberpunk-alley",
     "gv() now returns its block; scale coerced; camera pulled back"),
]
(OUT / "fixed").mkdir()
for rel, model_name, fam, mode, effort, arm, wid, fix in fixed_src:
    shutil.copy2(SRC_LAB / (rel + ".html"), OUT / (rel + ".html"))
    shutil.copy2(SRC_LAB / (rel + "_shot.png"), OUT / (rel + "_shot.png"))
    ENTRIES.append({
        "id": f"fix/{arm}/{wid}", "model": model_name, "family": fam, "host":
        "2x DGX Spark (TensorFold)" if fam == "qwen38" else "Mac (Sushi STQ)",
        "mode": mode, "arm": arm + "_repaired", "effort": effort, "world": wid,
        "world_title": WORLD_TITLES[wid], "title": f"{arm} / {wid} (repaired)",
        "status": "repaired", "fix": fix, "note": "repaired copy renders; original failed verification",
        "tokens": None, "reasoning": None, "wall_s": None,
        "html_bytes": (OUT / (rel + ".html")).stat().st_size, "colours": None, "voxels": None,
        "href": rel + ".html", "thumb": rel + "_shot.png",
    })

# ---------------- prompts ----------------
(OUT / "prompts").mkdir()
for d in sorted((SRC_DS / "prompt.md").parent.iterdir() if False else []):
    pass
for wid in WORLD_TITLES:
    p = SRC_DS / wid / "prompt.md"
    if p.exists():
        shutil.copy2(p, OUT / "prompts" / f"{wid}.md")

shutil.copy2(SRC_LAB / "LICENSE", OUT / "LICENSE")

# ---------------- data/results.json ----------------
(OUT / "data").mkdir()
(OUT / "data/results.json").write_text(json.dumps(ENTRIES, indent=1))
print("entries:", len(ENTRIES), "| working:", sum(e["status"]=="working" for e in ENTRIES),
      "repaired:", sum(e["status"]=="repaired" for e in ENTRIES),
      "broken:", sum(e["status"]=="broken" for e in ENTRIES))

# ---------------- build index.html gallery ----------------
def esc(s): return H.escape(str(s or ""), quote=True)
DATA_JSON = json.dumps(ENTRIES, ensure_ascii=False).replace("</", "<\\/")

page = r'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Voxel Worlds — 8-World Voxel Art Benchmark across local models</title>
<style>
  :root{--bg:#0b0d12;--card:#12161f;--line:#232a38;--txt:#e6edf3;--sub:#8b98a5;--accent:#58a6ff;--ok:#3fb950;--warn:#d29922;--bad:#f85149}
  *{box-sizing:border-box}
  body{margin:0;background:var(--bg);color:var(--txt);font:15px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif}
  header{max-width:1240px;margin:0 auto;padding:44px 24px 12px}
  h1{font-size:2rem;margin:0 0 6px;letter-spacing:-.02em}
  .lede{color:var(--sub);max-width:900px;margin:0}
  .lede a{color:var(--accent)}
  main{max-width:1240px;margin:0 auto;padding:0 24px 64px}
  .bar{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;padding:14px 0 18px;position:sticky;top:0;background:var(--bg);z-index:5;border-bottom:1px solid var(--line)}
  .bar label{display:flex;gap:6px;align-items:center;color:var(--sub);font-size:.85rem}
  select,input[type=search]{background:#11141c;color:var(--txt);border:1px solid var(--line);border-radius:8px;padding:6px 9px;font:inherit;font-size:.85rem}
  input[type=search]{min-width:170px}
  .chk{display:flex;gap:6px;align-items:center;color:var(--sub);font-size:.85rem;cursor:pointer}
  .count{color:var(--sub);font-size:.82rem;margin-left:auto}
  .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:18px;margin-top:20px}
  .card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden;text-decoration:none;color:inherit;transition:transform .15s,border-color .15s}
  .card:hover{transform:translateY(-2px);border-color:var(--accent)}
  .thumb{aspect-ratio:16/10;background:#070a0f;overflow:hidden}
  .thumb img{width:100%;height:100%;object-fit:cover;display:block}
  .nothumb{aspect-ratio:16/10;display:grid;place-items:center;padding:16px;text-align:center;color:var(--bad);background:#160f10;font:12px ui-monospace,monospace}
  .body{padding:12px 14px 14px;display:flex;flex-direction:column;gap:6px;flex:1}
  .body h3{margin:0;font-size:1rem;font-weight:600}
  .badges{display:flex;flex-wrap:wrap;gap:6px}
  .b{font-size:.68rem;text-transform:uppercase;letter-spacing:.05em;border:1px solid var(--line);border-radius:999px;padding:2px 7px;color:var(--sub)}
  .b.loop{color:#c297ff;border-color:#5b3e99}
  .b.stock{color:#8fd6ff;border-color:#2b5876}
  .b.ok{color:var(--ok);border-color:var(--ok)}
  .b.rep{color:var(--warn);border-color:var(--warn)}
  .b.bad{color:var(--bad);border-color:var(--bad)}
  .meta{margin:0;color:var(--sub);font-size:.8rem;font-variant-numeric:tabular-nums}
  .host{color:var(--sub);font-size:.78rem}
  .open{color:var(--accent);font-size:.8rem;margin-top:auto;padding-top:4px}
  .fixbox{border-left:2px solid var(--warn);padding:4px 8px;color:#e3c77d;font-size:.76rem;background:#15130d;border-radius:4px}
  .fixbox.bad{border-color:var(--bad);color:#e08a8a;background:#1a1010}
  footer{max-width:1240px;margin:0 auto;padding:24px;color:var(--sub);font-size:.8rem}
  footer a{color:var(--accent)}
  .empty{grid-column:1/-1;padding:40px;text-align:center;color:var(--sub)}
  @media (prefers-color-scheme:light){:root{--bg:#f7f8fa;--card:#fff;--line:#d8dee6;--txt:#1a1f27;--sub:#586374} input[type=search],select{background:#fff}}
</style>
</head>
<body>
<header>
  <h1>Voxel Worlds — 8-World Voxel Art Benchmark</h1>
  <p class="lede">Self-contained Three.js voxel worlds produced by local models from the
  <a href="https://github.com/ivanfioravanti/8-world-voxel-benchmark">8-World Voxel Art Benchmark</a> prompts:
  <strong>standard vs looped</strong> runs across DeepSeek-V4.1-Flash-1214, Muse-Glimmer-1.5, Qwen4 35B-A3B,
  Qwen3.8-Flash-Next and Inkling 2 Mini on DGX Spark and Mac hardware. Click any card to open the live world.</p>
</header>
<main>
  <div class="bar">
    <label>model <select id="fm"><option value="">all</option></select></label>
    <label>world <select id="fw"><option value="">all</option></select></label>
    <label>mode <select id="fmode"><option value="">all</option><option value="standard">standard</option><option value="looped">looped</option></select></label>
    <label>status <select id="fs"><option value="valid">working + repaired</option><option value="working">working only</option><option value="repaired">repaired only</option><option value="broken">broken only</option><option value="">all runs (incl. broken)</option></select></label>
    <label>search <input type="search" id="fq" placeholder="arm, world, host…"></label>
    <label>sort <select id="sort"><option value="model">model</option><option value="tokens-desc">tokens ↓</option><option value="tokens-asc">tokens ↑</option><option value="world">world</option></select></label>
    <span class="count" id="count"></span>
  </div>
  <div class="grid" id="grid"></div>
</main>
<footer>
  Generated with Hermes Agent · verified in Playwright Chromium · MIT license (prompts belong to the upstream benchmark).
  Results data: <a href="data/results.json">data/results.json</a>.
</footer>
<script>
const DATA = __DATA__;
const fmt = n => n == null ? '' : Number(n).toLocaleString('en-US');
const grid = document.getElementById('grid');
const fm = document.getElementById('fm'), fw = document.getElementById('fw'), fmode = document.getElementById('fmode'),
      fs = document.getElementById('fs'), fq = document.getElementById('fq'), sortEl = document.getElementById('sort'),
      countEl = document.getElementById('count');
function uniq(key){ return [...new Set(DATA.map(d => d[key]).filter(Boolean))].sort(); }
uniq('model').forEach(m => fm.add(new Option(m, m)));
uniq('world').forEach(w => fw.add(new Option((DATA.find(d => d.world === w) || {}).world_title || w, w)));

function metaLine(d){
  const bits = [];
  if (d.tokens != null) bits.push(fmt(d.tokens) + ' tok');
  if (d.reasoning != null) bits.push(fmt(d.reasoning) + ' reasoning');
  if (d.wall_s != null) bits.push(Math.round(d.wall_s) + ' s');
  if (d.voxels) bits.push(fmt(d.voxels) + ' voxels');
  if (d.html_bytes) bits.push(fmt(d.html_bytes) + ' B');
  if (d.colours != null) bits.push(d.colours + ' colours');
  return bits.join(' · ');
}
function render(){
  let rows = DATA.slice();
  const q = fq.value.trim().toLowerCase();
  rows = rows.filter(d => {
    if (fm.value && d.model !== fm.value) return false;
    if (fw.value && d.world !== fw.value) return false;
    if (fmode.value && d.mode !== fmode.value) return false;
    if (fs.value) {
      if (fs.value === 'valid') { if (d.status === 'broken') return false; }
      else if (d.status !== fs.value) return false;
    }
    if (q && !(d.id + ' ' + d.arm + ' ' + d.world_title + ' ' + d.world + ' ' + d.model + ' ' + d.host + ' ' + d.mode).toLowerCase().includes(q)) return false;
    return true;
  });
  const by = (k) => (a, b) => (a[k] ?? '') < (b[k] ?? '') ? -1 : 1;
  if (sortEl.value === 'model') rows.sort((a, b) => a.model.localeCompare(b.model) || a.world.localeCompare(b.world));
  else if (sortEl.value === 'world') rows.sort((a, b) => (a.world_title || a.world).localeCompare(b.world_title || b.world));
  else if (sortEl.value === 'tokens-desc') rows.sort((a, b) => (b.tokens || 0) - (a.tokens || 0));
  else rows.sort((a, b) => (a.tokens || Infinity) - (b.tokens || Infinity));
  grid.innerHTML = '';
  countEl.textContent = rows.length + ' of ' + DATA.length + ' runs';
  if (!rows.length) { grid.innerHTML = '<div class="empty">No runs match the filters.</div>'; return; }
  for (const d of rows) {
    const a = document.createElement('a'); a.className = 'card'; a.href = d.href;
    const st = {working:'ok', repaired:'rep', broken:'bad'}[d.status] || '';
    const stLabel = {working:'working', repaired:'repaired', broken:'broken'}[d.status] || d.status;
    const modeBadge = d.mode === 'looped' ? `<span class="b loop">looped</span>` : `<span class="b stock">standard</span>`;
    const thumb = (d.status !== 'broken' && d.thumb)
      ? `<div class="thumb"><img src="${d.thumb}" alt="" loading="lazy" onerror="this.parentElement.replaceWith(Object.assign(document.createElement('div'),{className:'nothumb',textContent:'no screenshot (page failed)'}))"></div>`
      : `<div class="nothumb">${(d.fix || 'page did not render').replace(/</g, '&lt;')}</div>`;
    let fixHtml = '';
    if (d.fix) fixHtml = `<div class="fixbox ${d.status === 'broken' ? 'bad' : ''}">${d.status === 'repaired' ? 'fix: ' : ''}${d.fix.replace(/</g, '&lt;')}</div>`;
    a.innerHTML = thumb + `<div class="body">
      <h3>${d.world_title || d.world}</h3>
      <div class="badges"><span class="b">${d.model}</span>${modeBadge}<span class="b ${st}">${stLabel}</span></div>
      <p class="meta">${metaLine(d)}</p>
      <p class="host">${d.arm} · ${d.host}</p>
      ${fixHtml}
      <span class="open">open this world ↗</span>
    </div>`;
    grid.appendChild(a);
  }
}
[fm, fw, fmode, fs, fq, sortEl].forEach(el => el.addEventListener('input', render));
render();
</script>
</body>
</html>
'''.replace("__DATA__", DATA_JSON)
(OUT / "index.html").write_text(page)
print("index.html written", len(page))
