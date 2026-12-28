# Voxel Worlds on DGX Spark & Mac

Outputs from the [8-World Voxel Art Benchmark](https://github.com/ivanfioravanti/8-world-voxel-benchmark)
(eight short prompts, each asking for one self-contained HTML Three.js voxel world), generated locally across
my DGX Spark fleet and Mac.

**Live filterable gallery:** https://ajbmachon.github.io/voxel-world-benchmark/

Every scene is a single self-contained HTML file (needs internet only for the Three.js CDN).
The landing page at [`index.html`](index.html) is a filterable gallery — filter by **model**, **world**,
**standard vs looped**, **reasoning effort** (`medium` / `high` / `xhigh` / `max`), **status**, free-text search,
and sort by tokens, reasoning effort, model or world. Each card shows the reasoning setting used
(effort + thinking budget where recorded). The status filter defaults to working + repaired
(pick "all runs (incl. broken)" to see failed generations). The same data is in
[`data/results.json`](data/results.json).

## What ran

| Model | Hardware | Variants | Runs | Loads clean |
|---|---|---|---|---:|
| **DeepSeek-V4.1-Flash-1214** | 2× DGX Spark (TensorFold, 256k ctx) | standard (reasoning effort not recorded) | 8 worlds | 8/8 |
| **NemoChonk-Flash-422B Derisked FITQ2 3.5bpw** | 2× DGX Spark (NemoChonk-Engine, 3 requests at once) | thinking on: high & max effort, thinking budget 24,576 | 3 of 16 | 3/3 |
| **Muse-Glimmer-1.5-30B NVFP4 + DFlash-2** | 1× DGX Spark (8 streams, 320k ctx) | thinking on: medium & xhigh effort, thinking budget 24,576 | 8 worlds × 2 efforts (in progress) | — |
| **Qwen4 35B-A3B** | Mac (Sushi STQ, MLX) | standard vs loop ×3 (plus high effort, thinking-cap, CD variants) | 15 | 7/15 |
| **Qwen3.8-Flash-Next** | 2× DGX Spark (TensorFold) | standard vs loop ×4 (4-pass adapter) | 5 | 1/5 (+1 repaired) |
| **Inkling 2 Mini** | Mac (mtplx) | high & xhigh effort, never looped | 4 | 1/4 |

"Loads clean" = Playwright Chromium loaded the page with zero console/page errors and a non-blank canvas
(repaired copies count in the clean column and are marked `repaired` below).

### Reasoning settings per arm

| Arm | `reasoning_effort` | `thinking_budget` | Max output tokens |
|---|---|---:|---:|
| `*_med` (Qwen4 stock / loop ×3, medium) | medium | 0 (uncapped) | 65,536 |
| `spark_stock`, `spark_loop4` (Qwen3.8) | high | 32,768 (bench default) | 65,536 |
| `vox_stock_t1`, `vox_loop_t3`, `vox_loop_t3cd` (Qwen4) | xhigh | 32,768 (bench default) | 65,536 |
| `vox_loop_t3_high` (Qwen4 loop ×3, high) | high | 32,768 | 65,536 |
| `vox_loop_t3cap` (Qwen4 loop ×3 + thinking cap) | xhigh | 24,576 | 65,536 |
| `inkling_high` | high | 0 (uncapped — Inkling ignores the cap anyway) | 65,536 |
| `inkling_xhigh` | xhigh | 32,768 | 65,536 |
| Muse-Glimmer-1.5 medium / xhigh | medium / xhigh | 24,576 | 65,536 |
| NemoChonk-Flash-422B high, first 3 worlds | high | 24,576 (all three used all of it) | 65,536 |
| NemoChonk-Flash-422B high, no limit | high | none | none (rest of the 1M window) |
| NemoChonk-Flash-422B max | max | none | none (rest of the 1M window) |
| NemoChonk-Flash-422B max, second turn | max | none | none (rest of the 1M window) |
| DeepSeek-V4.1-Flash-1214 | not recorded | — | — |

`--effort` maps to `reasoning_effort`; `--think N` caps reasoning tokens (0 = uncapped, bench default 32,768).

## Second turn: go above and beyond

After NemoChonk's first answer at max effort, the same conversation gets one more message
([`prompts/second-turn-above-and-beyond.md`](prompts/second-turn-above-and-beyond.md)) asking for a much better version. The model does
not see its page rendered or any errors. These runs carry the setup **Second turn** in the gallery and are not
comparable with one-prompt runs.

## Standard vs looped

Same prompts, same budget, same machine per pair. Looped = a runtime loop adapter re-runs a middle layer
band at decode time (Qwen4: T3 adapter, 3 passes; Qwen3.8: 4-pass adapter). Standard = base model, no adapter.

| Model / arm | World | Tokens | Wall (s) | Outcome |
|---|---|---:|---:|---|
| Qwen4 standard (`stock_t1_med`, medium) | medieval-castle | 14,809 | 224 | broken — syntax typo |
| Qwen4 standard (`stock_t1_med`, medium) | pirate-cove | 36,389 | 582 | broken — syntax typo |
| Qwen4 loop ×3 (`loop_t3_med`, medium) | medieval-castle | 35,430 | 903 | **working**, 1,179 colours |
| Qwen4 loop ×3 (`loop_t3_med`, medium) | pirate-cove | 34,456 | 899 | **working**, 1,097 colours |
| Qwen3.8 standard (`spark_stock`) | medieval-castle | 65,536 | 1,258–3,306 | broken — truncated at budget, canvas never draws |
| Qwen3.8 standard (`spark_stock`) | pirate-cove | 65,536 | 1,319 | broken — truncated at budget, blank canvas |
| Qwen3.8 loop ×4 (`spark_loop4`) | medieval-castle | 62,326 | 2,368 | broken — `ReferenceError: y is not defined` (hand-repair works) |
| Qwen3.8 loop ×4 (`spark_loop4`) | pirate-cove | 59,622 | 2,276 | **working** (113 colours) |
| Inkling 2 Mini (`inkling_high`) | medieval-castle | 65,333 | 1,519 | **working** (685 colours) |
| Inkling 2 Mini (`inkling_high`) | pirate-cove | 65,536 | 1,604 | broken — truncated |
| Inkling 2 Mini (`inkling_xhigh`) | both worlds | 65,536 | ~1,650 | broken — truncated |

Highlights from the longer write-up (`LEARNINGS.md` in the private lab):
- At **medium effort** the Qwen4 loop adapter turns two broken worlds into the most colour-rich artifacts in
  the whole set — 38 tok/s looped vs 62 unlooped, and ~20% fewer reasoning tokens.
- Looped arms finish more worlds but still ship the same API-level mistakes; the reliable bug-fixer is
  **generate → verify in a real browser → feed the error back**, not the adapter.
- Qwen3.8 stock truncates both worlds at the 64k output budget; its 4-pass adapter finishes one and half-renders
  the other. Inkling spends ~85–93% of its budget on reasoning and ignores a reasoning-token cap entirely.

## Glimmer: the alpine-village repair (needed correction)

On **medium effort**, `alpine-village` crashed Chromium on load (`Page crashed`) while `pirate-cove` rendered.
Root cause: the generated `pine()` helper called `box(x,h+1,z,1,2*s,C.trunkDark)` — one argument short, so the
colour integer was used as the z-extent and the page tried to allocate ~4.8 million voxels, killing the
renderer (V8 OOM). The shipped artifact is a minimally corrected copy:

- added the missing depth argument: `box(x,h+1,z,1,2*s,1,C.trunkDark)`
- pulled the camera out of the trees to `(38, 30, 50)`

It now loads with 0 console errors and 621 distinct colours. At **xhigh effort** both worlds rendered
cleanly without repair.

## Repaired artifacts (`fixed/`)

Hand-repaired copies where the original failed verification; each card shows the fix applied:

| File | Model | Fix |
|---|---|---|
| `fixed/stock_t1_medieval-castle_repaired.html` | Qwen4 stock | deleted a no-op line whose typo (`0?`) broke parsing |
| `fixed/stock_t1_cyberpunk-alley_repaired.html` | Qwen4 stock | `gv()` now returns its block; scale coerced; camera pulled back |
| `fixed/spark_loop4_medieval-castle_repaired.html` | Qwen3.8 loop ×4 | `setColorAt` needs a `THREE.Color`, not a hex number |

## Layout

```
index.html                          filterable gallery (data inlined + data/results.json)
data/results.json                   every run: model, host, mode, arm, effort, think, world, status, metrics, links
deepseek-v4.1-flash-1214/<world>/   index.html, hero.png, prompt.md   (8 worlds)
muse-glimmer-1.5/<effort>/<world>/  index.html, preview.png           (medium & xhigh)
nemochonk-flash-422b/<run>/<world>/  index.html, preview.png          (high, high-no-limit, max, max-second-turn)
qwen4-35b-a3b/<arm>/<world>/        index.html, shot.png
qwen3.8-flash-next/<arm>/<world>/   index.html, shot.png
inkling-2-mini/<arm>/<world>/       index.html, shot.png
fixed/                              hand-repaired artifacts + screenshots
prompts/                            the 8 benchmark prompts, verbatim upstream
```

## Adding a model or a run

1. Drop the artifact under the model's directory and a screenshot next to it.
2. Append one object to the `ENTRIES` list in the builder (or to `data/results.json`) with `model`, `host`,
   `mode` (`standard`/`looped`), `arm`, `effort`, `think`, `world`, `status` (`working`/`repaired`/`broken`),
   metrics, `href`, `thumb`.
3. Regenerate `index.html` and push — the gallery picks up new model, world, arm and reasoning values in its filters automatically.

## License

MIT (see `LICENSE`), except the benchmark prompts which belong to their upstream repo.
