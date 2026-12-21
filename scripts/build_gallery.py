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
        "title": s["title"], "status": "working", "fix": "", "note": "0 console errors", "effort": "unrecorded", "think": None,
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
        "arm": f"glimmer_{effort}", "effort": effort, "think": 24576, "world": wid, "world_title": WORLD_TITLES[wid],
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
    THINK = {"stock_t1_med": 0, "loop_t3_med": 0, "spark_stock": 32768, "spark_loop4": 32768,
             "inkling_high": 0, "inkling_xhigh": 32768, "vox_stock_t1": 32768, "vox_loop_t3": 32768,
             "vox_loop_t3_high": 32768, "vox_loop_t3cap": 24576, "vox_loop_t3cd": 32768}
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
        "mode": mode, "arm": arm, "effort": effort, "think": THINK.get(arm), "world": wid,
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
    ("fixed/stock_t1_medieval-castle_repaired", "Qwen4 35B-A3B", "qwen4", "standard", "xhigh",
     "Qwen4 stock", "medieval-castle",
     "deleted a no-op line whose typo (`0?`) broke parsing"),
    ("fixed/spark_loop4_medieval-castle_repaired", "Qwen3.8-Flash-Next", "qwen38", "looped", "high",
     "Qwen3.8 4-pass", "medieval-castle",
     "setColorAt needs a THREE.Color, not a hex number"),
    ("fixed/stock_t1_cyberpunk-alley_repaired", "Qwen4 35B-A3B", "qwen4", "standard", "xhigh",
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
        "mode": mode, "arm": arm + "_repaired", "effort": effort, "think": 32768, "world": wid,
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

TPL = (HOME / ".hermes/cache/scratch/gallery_template.html").read_text()
page = TPL.replace("__DATA__", DATA_JSON)
(OUT / "index.html").write_text(page)
print("index.html written", len(page))
shutil.copy2(HOME / ".hermes/cache/scratch/voxel_repo_README.md", OUT / "README.md")
