## Project goal: Sale Night comic (learn by doing)

Work through **Sale Night comic.pdf** in this repo by **building and running code**, not only reading. One folder per chapter with step scripts and the chapter code challenge.

| Chapter | Comic topic | Repo status |
| ------- | ----------- | ------------- |
| 1 | Async, fan-out, hedged requests (p99 / tail latency) | **Done** — `chapter_one/` (steps 1–5, `ch1_hedged_requests.py`, inspection examples) |
| 2 | LSM-tree (writes, flush, newest value, compaction) | **Next** — add `chapter_two/` + `ch2_lsm_tree.py` |
| 3 | Quorums / stale reads | Todo |
| 4 | Sharding | Todo |
| 5 | Serializable transactions (write skew) | Todo |
| 6 | Fencing tokens | Todo |
| 7 | Idempotent consumer | Todo |
| 8 | Final review (no new code challenge) | Todo |

When helping on this repo, prefer the same patterns as Chapter 1: short scripts with comments, `asyncio.run(main())` in `.py` files, and a capstone file that passes the comic’s test sketch.

## Agent skills

### Issue tracker

GitHub Issues on `HasanGoni/data-intensive-systems` (`gh` CLI). See `docs/agents/issue-tracker.md`.

### Triage labels

Default five-role vocabulary (`needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`). See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout (`GLOSSARY.md` + `docs/adr/` when they exist). See `docs/agents/domain.md`.