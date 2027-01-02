# Progress

## 2026-12-24

Session: tyr-nodemap-marscom-contracts-orchestrator-1224-0647

- Changed: the off-line decoder contract was added in `offline/recording-decode.md`, with the schema `offline/recording-sidecar.schema.json`, the test `test_recording_sidecar` in `test_contracts.py` and an "Off-line decoder" section in `README.md`. The contract gives the `gale-recorded-decode` worker of mARScom-station `tools/recorded_decode.py`. It states the input, the decode, the output and the exit codes. The handoff brief is `docs/briefs/2026-12-24-tyr-nodemap-marscom-contracts-orchestrator-1224-0647-handoff.md`.
- Not settled: Alex said "neither of you know what i want yet". Make no change to the contract until he says what he wants. The facts on the cluster removal, the cancelled newer system and the 300 s 110A limit came first from a peer that withdrew them. They are checked in their sources.
- Verified: `python3 -B -m unittest discover` gives "Ran 8 tests ... OK", exit 0.
- Next: the successor holds. No follow-up issues.
- Sessions started today:
  - tyr-nodemap-marscom-contracts-orchestrator-1224-0952: job bb06dc83, standing by as the successor, acked the brief. Stop: `claude stop bb06dc83`.
  - Subagent contract worker: finished, already stopped.
- Tokens: not recorded. `~/claude-doctor/tools/weekly-tokens.py` is missing: "can't open file '/home/rayven/claude-doctor/tools/weekly-tokens.py': [Errno 2] No such file or directory".

## 2026-12-24

Session: tyr-nodemap-marscom-contracts-orchestrator-1224-0952

- Changed: no contract file. `offline/recording-decode.md`, the schema and the test are as the predecessor left them.
- Alex's rulings this session:
  - Hold the contract and change nothing until he says what he wants.
  - He first named a cluster service on the compute cloud, with Uror (on naglfar, temp folder) as the data store. Later he ruled: drop the off-line decode as not useful. The live path decodes, and the recordings are only kept.
  - He ruled "Cluster agent only" for the next step: the cluster agent builds nothing for the off-line decode, and the contract stays as it is.
- Open: `offline/recording-decode.md` still describes the munin worker, and that worker is stopped. It still holds text that is not Alex's: "The cluster has no role" and the "Cancelled" section. Alex has not ruled on whether the contract is removed or marked dropped. Make no change until he says.
- Facts read this session, with sources:
  - munin runs mARScom-station `ab23334` `recorded_decode.py` and greybeard-ale `087c7765` `gale_rx.py`. The contract cites mARScom-station `16ee8b5c4f`.
  - The 110A message cut is 300 s only as an upper limit. The code cuts at the burst end plus 10 s, minimum 20 s, and re-cuts at 300 s when the short copy gives no full decode.
  - `m110d_rx --stream` runs the file decoder again on each segment (mARScom-modem `third_party/m110-modem/src/m110d/appd_stream.h:1-27`).
  - `modem_tx_wav` was missing in `~/recorded-decode/bin` on munin, so no 110A verdict was checked.
- Verified: `python3 -B -m unittest discover` gives "Ran 8 tests ... OK", exit 0.
- Next: no follow-up issues. Alex decides what happens to the contract.
- Sessions started: none. The off-line decode work and the cluster plan belong to `tyr-lead-ale-public-orchestrator-1224-1532` and `tyr-pi-cluster-orchestrator-1224-1456`, which other sessions started. This session sent each one a message only. The cluster agent acked that it stopped the plan.
- Tokens: not recorded. `~/claude-doctor/tools/weekly-tokens.py` is missing: "No such file or directory".
