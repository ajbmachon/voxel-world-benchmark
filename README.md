# Voxel Worlds on DGX Spark

Outputs from the [8-World Voxel Art Benchmark](https://github.com/ivanfioravanti/8-world-voxel-benchmark)
(eight short prompts, each asking for one self-contained HTML Three.js voxel world), generated locally on
NVIDIA DGX Spark hardware.

**Live gallery:** https://andremachon.github.io/voxel-world-benchmark/ (open `index.html` after clone too;
every scene is a single self-contained HTML file that only needs internet for the Three.js CDN).

## Models

| Model | Where | What ran |
|---|---|---|
| **DeepSeek-V4.1-Flash-1214** | TP=2 DGX Spark pair (256K ctx) | all 8 worlds, verified 0 console errors each |
| **Muse-Glimmer-1.5-30B NVFP4 + DFlash-2** | one DGX Spark (gx10-3, 8 streams, 320k ctx) | `pirate-cove` + `alpine-village` at medium and xhigh effort |

## What is in here

```
index.html                          gallery of all worlds (screenshots + links)
deepseek-v4.1-flash-1214/<world>/   index.html, hero.png, prompt.md
muse-glimmer-1.5/<effort>/<world>/  index.html, preview.png (where the page renders)
prompts/                            the benchmark prompts Glimmer ran (verbatim upstream)
```

## DeepSeek-V4.1-Flash-1214 — all 8 worlds

| World | Rendered voxels | Output tokens | Views | Times of day |
|---|---:|---:|---:|---:|
| [Medieval Castle](deepseek-v4.1-flash-1214/medieval-castle/index.html) | 75,028 | 23,937 | 7 | 4 |
| [Mediterranean Harbor](deepseek-v4.1-flash-1214/mediterranean-harbor/index.html) | 60,621 | 24,469 | 6 | 4 |
| [Floating Sky Island](deepseek-v4.1-flash-1214/floating-sky-island/index.html) | 23,975 | 24,560 | 6 | 4 |
| [Pirate Cove](deepseek-v4.1-flash-1214/pirate-cove/index.html) | 55,397 | 35,578 | 6 | 4 |
| [Jungle Temple](deepseek-v4.1-flash-1214/jungle-temple/index.html) | 89,704 | 23,610 | 6 | 4 |
| [Treehouse Village](deepseek-v4.1-flash-1214/treehouse-village/index.html) | 98,680 | 24,011 | 6 | 4 |
| [Cyberpunk Alley](deepseek-v4.1-flash-1214/cyberpunk-alley/index.html) | 94,070 | 20,210 | 6 | 4 |
| [Alpine Village](deepseek-v4.1-flash-1214/alpine-village/index.html) | 123,344 | 23,835 | 6 | 4 |
| **total** | **620,819** | **200,210** | | |

Every DeepSeek world loads with zero console/page errors and includes viewpoint buttons and four lighting moods
(dawn/noon/golden/night). The per-world `showcase.mp4` clips from the original run are intentionally not
included to keep this repo light.

## Muse-Glimmer-1.5 — pirate-cove & alpine-village

Served on a single DGX Spark (GB10) with `PARALLEL=8`, `CONTEXT=327680`, FP8 paged KV, DFlash-2 speculation.
Output budget 65,536 tokens with a 24,576-token thinking budget; two worlds ran concurrently as 2 of the 8 streams.

| Effort | World | Output tokens | Wall (s) | HTML bytes | Result |
|---|---|---:|---:|---:|---|
| medium | [pirate-cove](muse-glimmer-1.5/medium/pirate-cove/index.html) | 9,371 | 148.5 | 19,904 | loads clean, 0 errors, 900 distinct colours |
| medium | [alpine-village](muse-glimmer-1.5/medium/alpine-village/index.html) | 7,978 | 132.2 | 17,890 | page crash in Chromium (renderer died at load); kept for the record |
| xhigh | [pirate-cove](muse-glimmer-1.5/xhigh/pirate-cove/index.html) | 43,336 | 807.3 | 34,065 | loads clean, 0 errors, 949 distinct colours |
| xhigh | [alpine-village](muse-glimmer-1.5/xhigh/alpine-village/index.html) | 40,516 | 802.5 | 41,095 | loads clean, 0 errors, 610 distinct colours |

At medium effort, `pirate-cove` renders cleanly while `alpine-village` crashes Chromium on load; at xhigh
effort both render cleanly, with roughly 4–6× the output tokens of medium.

## Reproducing

Prompts are the upstream benchmark's `prompt.md`, unmodified. Verification: headless Chromium via Playwright
(`preserveDrawingBuffer` forced) checking zero console/page errors, non-blank canvas and distinct-colour count.

## License

MIT (see `LICENSE`), except the benchmark prompts which belong to their upstream repo.
