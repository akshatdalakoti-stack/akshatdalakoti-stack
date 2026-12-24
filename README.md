<img src="assets/comic/00-title.svg" width="100%" alt="Title page. Hand-lettered 'AKSHAT DALAKOTI' over a burst of speed lines, a small figure sitting on the letters reading a book. Caption: builds things, then takes them apart to see why they worked. Volume 1: a story in three crashes.">

<p align="center"><sub>
  <a href="https://github.com/akshatdalakoti-stack/minidb">ch.1 · the torn page</a> &middot;
  <a href="https://github.com/akshatdalakoti-stack/tenantscaler-k8s">ch.2 · the greedy tenant</a> &middot;
  <a href="https://github.com/akshatdalakoti-stack/breaksafe">ch.3 · hardened</a> &middot;
  <a href="https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html">the lab</a>
</sub></p>

<a href="https://github.com/akshatdalakoti-stack/minidb"><img src="assets/comic/01-torn-night.svg" width="100%" alt="Chapter 1, the torn page. 02:14 at night, a figure at a desk by a moonlit window, typing. 'Not again.' The database died again."></a>

<a href="https://github.com/akshatdalakoti-stack/minidb"><img src="assets/comic/02-torn-panic.svg" width="100%" alt="A terminal bursts out of speed lines: panic: torn page. Half old bytes, half new."></a>

<a href="https://github.com/akshatdalakoti-stack/minidb"><img src="assets/comic/03-torn-wal.svg" width="100%" alt="The figure writes WAL on a whiteboard: append the change, flush the log, only then touch the page; on a crash, replay it. 'Log first, then act.' So he wrote it all down first: minidb."></a>

<p align="center"><sub><b><a href="https://github.com/akshatdalakoti-stack/minidb">minidb</a></b> — a database storage engine in Go, standard library only: B+tree index, buffer pool, write-ahead log with ARIES crash recovery, 2PL locking and a small SQL layer.</sub></p>

<a href="https://github.com/akshatdalakoti-stack/tenantscaler-k8s"><img src="assets/comic/04-tenant-crowd.svg" width="100%" alt="Chapter 2, the greedy tenant. Four GPU replicas packed with blobs stamped A, a long queue of A behind them, and at the very end one small sweating blob stamped B: 'it's been forty seconds.' Tenant A brought 400 requests; tenant B brought one."></a>

<a href="https://github.com/akshatdalakoti-stack/tenantscaler-k8s"><img src="assets/comic/05-tenant-shares.svg" width="100%" alt="The figure draws a pie chart of guaranteed shares, A, B and C, on a whiteboard: 'everyone gets a share they can count on.'"></a>

<a href="https://github.com/akshatdalakoti-stack/tenantscaler-k8s"><img src="assets/comic/06-tenant-lanes.svg" width="100%" alt="The same replicas split into lanes; the B blob is being served and is happy. Nobody waits behind someone else's crowd: tenantscaler-k8s."></a>

<p align="center"><sub><b><a href="https://github.com/akshatdalakoti-stack/tenantscaler-k8s">tenantscaler-k8s</a></b> — per-tenant guaranteed shares for a shared LLM replica pool: an autoscaler that decides whose requests get the scarce replicas, coupled to a token-fair gateway. Runs on one PC, in Kubernetes, from one command.</sub></p>

<a href="https://github.com/akshatdalakoti-stack/breaksafe"><img src="assets/comic/07-hard-friday.svg" width="100%" alt="Chapter 3, hardened. Friday, 17:58. The figure proudly types a securityContext with runAsNonRoot and readOnlyRootFilesystem: 'hardened. secure. done.'"></a>

<a href="https://github.com/akshatdalakoti-stack/breaksafe"><img src="assets/comic/08-hard-crash.svg" width="100%" alt="The pod cracks apart: CrashLoopBackOff, open /var/cache: read-only file system. It was safe. It was also dead."></a>

<a href="https://github.com/akshatdalakoti-stack/breaksafe"><img src="assets/comic/09-hard-replay.svg" width="100%" alt="A replay tape feeds the same traffic into the before and after versions; the difference at /var/cache is highlighted and fixed with an emptyDir. Replay the same traffic into both, fix what differs: breaksafe."></a>

<p align="center"><sub><b><a href="https://github.com/akshatdalakoti-stack/breaksafe">breaksafe</a></b> — hardens Kubernetes workloads to PSS restricted with a read-only root filesystem, repairs what breaks, and verifies by replaying traffic side by side.</sub></p>

<img src="assets/comic/10-epilogue.svg" width="100%" alt="Epilogue. 02:14, the next night. The figure is back at the desk with coffee; the monitor lists mini-redis, agentware and smartchunk. A sticky note on the screen reads: People who try to outbid destiny end up on pikes. — Mousesack. To be continued.">

---

### Cast

**Akshat** — writes Go, mostly the layer underneath other software: storage engines,
schedulers, Kubernetes plumbing. Builds things, then takes them apart to see why they worked.

### Next episodes

- **[mini-redis](https://github.com/akshatdalakoti-stack/mini-redis)** — a small Redis in Go that speaks the real RESP protocol
- **[agentware](https://github.com/akshatdalakoti-stack/agentware)** — trajectory-aware scheduling for multi-step LLM agents, with reproducible benchmarks
- **[smartchunk](https://github.com/akshatdalakoti-stack/smartchunk)** — structure-aware Markdown chunking for RAG that never splits code, tables or lists
- **[echosense](https://github.com/akshatdalakoti-stack/echosense)** — BirdNET on ESP32 nodes, identifying wildlife calls on-device
- **[reinforcement-learning-agent](https://github.com/akshatdalakoti-stack/reinforcement-learning-agent)** — tabular Q-learning to PPO, seven agents and five controlled experiments

### The lab

Physics and generative scenes, integrated and baked, that you can [run live](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/):
[space&#8209;filling curve](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#curve) ·
[lightning](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#bolt) ·
[slime mold](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#slime) ·
[tesseract](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#tess) ·
[horizon](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#synth) ·
[chaos fan](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#chaos) ·
[reaction&#8209;diffusion](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#rd) ·
[traffic jam](https://akshatdalakoti-stack.github.io/akshatdalakoti-stack/lab.html#jam)

### Elsewhere

[LinkedIn](https://www.linkedin.com/in/akshat-dalakoti-82b78137a/) ·
[LeetCode](https://leetcode.com/u/dalakoti_0019_akshat/) ·
akshatdalakoti@gmail.com

<p align="center"><sub>every panel is hand-built SVG, drawn by <code>tools/gen_comic.py</code></sub></p>
