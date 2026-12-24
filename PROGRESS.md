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
