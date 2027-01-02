# Handoff: tyr-marscom-ownership-0102-0217

Successor of tyr-marscom-ownership-orchestrator-1231-1128, started by Skuld on Alex's "Start a new one" (2 January 2027).
Ran on Munin. Coordinator: skuld-cluster-window. Nothing merged by this session; every change is a draft for Alex via Skuld.

## Drafts, and what each waits for

| PR | Issue | State |
|---|---|---|
| contracts#32 | contracts#2 group call | Ready, second reader passed after fixes. Closes #2 on merge with web#80 |
| contracts#33 | contracts#30 log replay | Ready, second reader passed after fixes. Closes #30 on merge with web#80 |
| mARScom-web#80 | the web copy of #32 + #33 | On integ/c14-0101. Joins with #32 and #33; the second of those keeps both tests at the end of test_contracts.py |
| contracts#34 | listen override (nextchannel, 141B A.5.4.7.3) | On #31. Changes when a radio transmits: on Alex's transmit list. Needs nextchannel's apps change that writes listen_override |
| contracts#35 | harness#51 screen rules | Checked by singles against web c92dc82; enough for its 11 imports |
| contracts#36 | owners (key rules, station log, EMCON, text) | Rests (Skuld) |
| contracts#37, #38 | contracts#3 independent client, emcon request | Stored drafts, not run. Alex 0253 UTC: "We already have a system in place" |

The ownership page: this branch, docs/briefs/2027-01-02-who-owns-what.md. #36 corrects it: P.layers.json does assign the
station log (LOG) and EMCON (LINK) code.

## Open ends

- tyr-mARScom-usb-0102-0202 may open a draft with two GUIDE-ASK checksum lines (v1/guide.sha256, v1/guide-ste.sha256)
  for mARScom#108. Skuld asked for a look: only those two lines, each equal to the page's sha256, no contract text.
  Not there when this session ended.
- Queued, not now (the lead's request via tyr-marscom-harness-truth-0102-0226, for the second set of repairs): in
  v1/H.layers.json remove the names e2e-roundtrip/screenshots.spec.ts and screenshots.ts (main lines 16, 17, 228),
  which harness PR 65 deletes with the fake core (Alex: "no 'test' can depend on a fake core"). Change no rule.
- A second reader of #38 was running when #37/#38 were stored; its result changes no work.
- Commits before the trailer correction name "Claude Opus 5.6" (wrong line in the launch order); each PR notes it.
  Later commits name Claude Opus 5.5.

## Where things are

- Worktrees of ~/mARScom-contracts (Munin): .claude/worktrees/{ownership-0102, group-call-2, event-replay-30,
  listen-override, harness-lines-51, owners-0102, client-3, emcon-3, combine-32-33 (detached, no commit)}.
- Scratch, read-only GitHub clones and the web worktree for web#80: ~/tyr-own-0102-wkzL. Left, not deleted.
- Answer files for peers on Munin: ~/.local/state/singles-0102/contract-answer.md,
  ~/.local/state/marscom-nextchannel/listen-override-answer.md.
- No live session was started by this session; its subagents were read-only and have ended or end by themselves.
