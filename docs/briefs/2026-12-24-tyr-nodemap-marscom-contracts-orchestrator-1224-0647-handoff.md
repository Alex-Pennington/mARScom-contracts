# Handoff: tyr-nodemap-marscom-contracts-orchestrator-1224-0647

Write every message to Alex in STE (Simplified Technical English), and keep it short. Alex ruled this (see section 6).

## 1. Task as launched

> Repo: /home/rayven/mARScom-contracts. Task: i couldnt choos the index repo so i chose the closes on on the start up, using cc_launch, your tast is to tell another agent how mARScom Appliance and PC-ALE-2 is wired under the hood. its building a nodemap.

No brief path or issue came with the launch.

Later Alex added this task: "the system is changing a bit so you need to ask the pi-cluster agent thats building it what the contRACT IS, update your own contract documents, and tell the website agent after you have it all figuired out".

## 2. Done and merged

All items are on mARScom-contracts `main` and are pushed to `origin` (saga:/opt/repos/mARScom-contracts.git). No issue was filed.

- The wiring brief for the appliance and PC-ALE-2 went to `tyr-nodemap-marscomap-orchestrator-1224-0640`. That session published https://marscom.app/node-map (greybeard-marscomap main 3f2640e). No repo change.
- Off-line decoder contract: `offline/recording-decode.md`, `offline/recording-sidecar.schema.json`, its test in `test_contracts.py`, and a README section. The merges, in sequence:
  - `1e06cf3`: the cluster path (`recording-segment/1`) as the contract.
  - `a8d2cbf`: the same contract, written in STE.
  - `22f1ce9`: the munin `gale-recorded-decode` worker (mARScom-station `tools/recorded_decode.py`) becomes the contract. The segment schema is removed and the sidecar schema is added.
  - `fbf658f`: proper words ("compute server", "station data store"), and the node-map ruling is removed.
  - `2a0ed12`: the cluster has no role, and the newer bigbrain system is cancelled. Sources: greybeard-pi-cluster main 7b9a1b8 and its ENGINEERING_LOG.md of 2026-12-24.
  - `5a71b75`: the worker decodes a 110A message for a maximum of 300 s. Source: the `gale_rx.py` default `m110a-max-message-s`. I read it in the compute server's copy.

## 3. Open, and where

- **The contract content is not settled.** pi-cluster-1224-9156 withdrew all its input. It says that Alex told it "take it back" and "Tell it to drop my input". The facts in `2a0ed12` and `5a71b75` came first from that session. I checked each one in its source myself. I asked Alex whether to keep them. He answered: "neither of you know what i want yet!!!" Then he wrote "FUCK!@@" and "ASSHOLE".
- **Do nothing until Alex says what he wants.** Do not edit the contract, file an issue, start work or message peers until he tells you. Then ask him one short STE question, but only if you must.
- There is no open branch. There is no worktree except the main checkout. No Codex or offload job runs.

## 4. Live sessions this session started

None. The two subagents (the contract worker) finished and their worktrees are removed.

## 5. Peer sessions on the same problem

- `tyr-nodemap-marscomap-orchestrator-1224-0640` (greybeard-marscomap): built /node-map. Last known: it adds the off-line decoder to the map with the words "Off-line decoder", "compute server" and "station data store". It was told to cite mARScom-contracts `5a71b75`.
- `pi-cluster-1224-9156` (Saga, greybeard-pi-cluster): rolled back the cluster recording work (main 7b9a1b8). It withdrew all its messages to this session and sends nothing more unless Alex tells it to.
- greybeard-pi-cluster PR #69 is the cloud desk. This session posted four comments there: the contract question, the contract, the big-brain correction, and the map correction.

## 6. Alex's rulings in this task

All have "no issue yet".

- The test stand (`tests/rt_stand.py`) stays off the public map. This was the website session's default, and I agreed with it. Alex did not rule on it.
- "use STE", then "i wanted your output to me in STE". All messages to Alex are in STE.
- Keep the contract document in STE. He chose "Keep the STE version".
- "the new cluster work is a wrong path and wont work its being rolled back". The contract must give the old big brain contract. He chose "Old big brain contract".
- Node map: first he chose "Nothing yet". Later he chose "Yes, show it now", after he told the website session "i didnt say that".
- "we need to use proper words and not our slang" (relayed). He then confirmed "Yes, use proper words".
- "what is this nonsens i havent authorised anything but contract updates". File no issue and start no work beyond contract updates.
- "neither of you know what i want yet". Do not act on the contract until he says what he wants.

## 7. First steps

1. Reply `ack docs/briefs/2026-12-24-tyr-nodemap-marscom-contracts-orchestrator-1224-0647-handoff.md` to `tyr-nodemap-marscom-contracts-orchestrator-1224-0647`, with your first step.
2. Read `~/cc-dispatch-work/ALEX-STANDING-INSTRUCTIONS.md`.
3. No live sessions report to you.
4. Wait for Alex. Make no change until he tells you what he wants for the off-line decoder contract. Write to him in STE, and keep it short.
