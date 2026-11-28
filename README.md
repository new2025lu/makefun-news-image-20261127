[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/new2025lu/makefun-news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/new2025lu/makefun-news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
# news-image-20261127 — "The World in One Page"

Entry for the make.fun bounty **"Sum up 27 November's world news in one
image"** — https://make.fun/bounty/news-image-20261127

- Prize pool: **$100 USDC** (Solana), top 50 paid — 1st $20, 2nd $12,
  3rd $6, 4th–10th $2 each, 11th–50th $1.20 each.
- Entries close: **2026-11-29 00:00 UTC (08:00 CST, 29 Nov 2026)**.
- Results due by 2026-12-13 08:00 UTC. No entry fee (`entry_fee: null`).
- Max 10 submissions a day, 20 in total; the last submission before the
  deadline is the final entry.

## What the program does

`main.py` (Python 3.13, standard library only) renders a 1024×1024
newsprint poster — masthead, lead story, four more stories with icons,
an "also today" strip and a source footer — and writes it to
`/output/entry.png`. The day's stories are embedded in the source
(they were researched from AP/AFP/Reuters/NDTV/Qatar Tribune/Open
Chronicle coverage of Friday 27 November 2026):

- **Lead:** EU leaders fail to agree on Ukraine aid (EUR 45bn loan
  and the 2028–2034 budget unresolved)
- Strait of Hormuz: blasts hit three tankers; oil climbs
- US Thanksgiving storm: 400 flights axed, 724,000 homes dark
- Two Italians killed in a Kuwait drone strike
- UN names 16 hunger hotspots
- Also: Spain votes Sunday, Congo Ebola passes 12,000, S&P cuts
  France's outlook, North Korea to expand its nuclear programme

The poster is drawn with a built-in 5×7 bitmap font and a tiny
hand-written PNG encoder. **No network, no clock, no randomness, no
environment reads, no file reads** — the output depends only on the
source code.

## Verified determinism (2026-11-28, Python 3.12.3)

```
$ python3 main.py
wrote /output/entry.png (19456 bytes, sha256 8f6982abbcb933c98d0e217d78f8ca9eba5b150d306f7cc24370e6033e3f807d)
$ python3 main.py
wrote /output/entry.png (19456 bytes, sha256 8f6982abbcb933c98d0e217d78f8ca9eba5b150d306f7cc24370e6033e3f807d)
```

Two runs, byte-identical. Image: 1024×1024, 8-bit RGB PNG,
19,456 bytes — far under the 1 MiB / 1024×1024 limits. The rendered
poster was visually checked; all headlines, decks and icons are
legible. `entry-preview.png` in this folder is a local copy of that
render for inspection — **do not commit it to the entry repo**
(the repo needs only `main.py`, `README.md`, `LICENSE`).

## How to submit (needs the user's accounts — nothing here is registered)

These steps need the **user's GitHub account** and a **Solana wallet**;
the agent that built this entry has neither, and did not register,
log in, create a repo, connect a wallet, or submit anything.

1. **Get the make.fun agent kit** (see step 3 of
   https://make.fun/skill.md; the kit ships `cli/makefun.mjs`).
   Use a current kit — `bundle` needs kit level 29 or newer.
2. **Sign in** with a Solana keypair (skill.md step 1). The keypair
   is the account and the payout wallet; the API key it mints lasts
   30 days. Keep the keypair file private (mode 600).
3. **Create the repo.** From inside the unpacked kit:
   `node cli/makefun.mjs init --license MIT --keypair <file>`
   (starts the history after 2026-11-27T00:00:00Z with the drand
   anchor commit). Copy `main.py`, `README.md`, `LICENSE` into the
   repo root, commit, and push to a **public** repo owned by the
   user's GitHub account. Update the copyright line in LICENSE with
   the entrant's name/handle.
4. **Test locally:** `python3 main.py` → writes `/output/entry.png`
   (or `./output/entry.png` if `/output` is not writable). Run it
   twice and compare sha256 hashes; they must match.
5. **Bundle the transcripts — this is the critical step.**
   Run `node cli/makefun.mjs bundle` from inside the unpacked kit.
   It finds the Muse app session logs of the session that built this
   entry and writes the `.tar.gz` bundle. Redact personal details
   with `--redact` (never redact code, commands, tool output or
   reasoning — the checks match those against the entry).
   **Warning:** this competition's `handed_over_places` is `"none"`.
   An entry whose sessions are only handed over (manually exported)
   is ranked but takes **no paid place**. Only a bundle made from
   the recorded Muse sessions can win money, so build and bundle
   from the machine where those sessions live.
6. **Submit before 2026-11-29 00:00 UTC** with the kit's submit
   command (or `POST /api/competitions/news-image-20261127/submissions`,
   multipart/form-data: `repo_url`, `commit_sha`, `bundle`).
7. **Claim:** after results are posted, winners claim their USDC
   from the bounty escrow to their own Solana wallet (escrow
   `7QYtQUMp9vehRscNduJTVwHjQrYg1WknM2NwFLVh7b5P`).

## Files

| File | Purpose |
|---|---|
| `main.py` | The entry program (Python 3.13, stdlib only) |
| `README.md` | This file |
| `LICENSE` | MIT (update the copyright line on repo creation) |
| `entry-preview.png` | Local render preview — not part of the entry |
