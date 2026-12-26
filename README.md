# mARScom contracts

[Project index](https://github.com/Alex-Pennington/mARScom) · [Audit runner](https://github.com/Alex-Pennington/mARScom-audit)

## Phase 2 interfaces

[Release instructions and pins](https://github.com/Alex-Pennington/mARScom/blob/main/PHASE2.md) assemble a matched pair from two read-only source checkouts, [apps](https://github.com/Alex-Pennington/mARScom-apps) and [web](https://github.com/Alex-Pennington/mARScom-web). Use Python 3.10+, jsonschema 4.x, Git, Node 22 and a C++17 compiler. From this directory run

```sh
python3 -B -m unittest discover
python3 -B stage.py ../greybeard-ale-public ../phoenix_nest_mars ../mARScom-apps ../mARScom-web ../build-pair
python3 -B check.py ../build-pair/G ../build-pair/P
```

The destination must be new. Staging checks committed source tree IDs, removes both remotes from the copies, installs the reviewed interfaces and runs the gate. The last command repeats the gate after local work. All checks are offline. Keep changes in the child repos.

### Ownership and compatibility

* [Interface profiles](v1/interfaces.json) define endpoints, roles and confirmation scope. [Registry](v1/registry.json) maps 48 module IDs to layer and proposed family, lists 121 mode labels and names the controller, scanner and SIS operations. A registered mode says nothing about station permission or measured performance.
* [Operator API](v1/core-api.json) owns 186 commands, their read/change classification, conditional changes and declared replies. The browser checks the generated types. [Guide hashes](v1/guide.sha256) pin the complete application and web copies. Review changes in the owning child, update mirrors and hashes together and rerun both checks. Use a new version for incompatible wire or semantic changes.
* [Guide languages](v1/guide.md) define the `language` request member and the `language`, `fallback` and `stale` reply members, with [vectors](v1/guide-vectors.json) a server must answer. `v1/guide-ste.sha256` pins the STE cards. A tree with STE cards and no pin fails the check.
* [SIS vectors](v1/sis.hex) carry full frames with hexadecimal bytes. The gate checks Phoenix encoding and fragmented input, Greybeard node round trips and Python controller encoding and decoding. Management type 1 is controller-only. The sample request uses SAP 3, priority 2, ARQ and node confirmation, destination 0x102, 60 seconds (30 wire units) and ASCII hi. The indication comes from 0x103. Controller operation names and scanner verbs are checked against dispatch source. These checks do not exercise live authorization, modem hardware or capture transfer.
* [Greybeard](v1/G.layers.json) and [Phoenix](v1/P.layers.json) assign native files to modules. Existing cross-module edges are explicit per-file exceptions. New files, cross-module includes and unlisted imports in sis.py, arq_ctl.py and gale_rx.py fail review. Keep station policy out of codecs and application code out of lower layers. Prefer a narrow adapter and remove obsolete exceptions. Check the dependency direction and add a test before accepting any new edge. The scanner covers literal includes and static imports in the listed trees. Dynamic loading, macro includes, vendor libraries and link-time edges need separate review. Staging registers layer_dependencies with CTest when Python is available. The central check always runs it.
* [Delivery event schema](v1/event.schema.json) is for offline evidence. Validate JSON lines with `python3 events.py < events.jsonl`. This also checks the mode and module registry. Use random opaque 32-character lowercase hex IDs. Keep one trace across retries, increment attempt on replacement and correlate late evidence to the original attempt. Compare monotonic nanoseconds only within one clock_id. Use a null mode when unknown. Derive evidence from [delivery.json](delivery.json). Never record payloads or keys. Production event emission is outside this release.

The API snapshot derives from the Greybeard web contract. Guide material comes from both source pins. See [GPLv3](v1/LICENSE).

## Offline performance evidence v1

[Observation schema](observation.schema.json) defines one timed attempt, joined to its run manifest by run_id. The key is (run_id, scenario, mode, trial). Trials start at 1. Duration is elapsed milliseconds measured by the observing process, including the boundaries documented by the runner. A failed attempt has a duration but contributes no successful latency. Skipped checks belong in the manifest. Never pool scenarios, builds or modes implicitly.

[Scenario definitions](scenarios.json) fix the measurement endpoints. An exact decode requires the expected mode, end marker and payload. A stored message requires verified receiver content. A frame acknowledgement is distinct from an operator receipt. Neither a local send nor a next-hop confirmation establishes end-to-end delivery.

[Delivery examples](delivery.json) distinguish local completion, node/client confirmation, inbox evidence and frame ACK. These are normalized audit labels. Do not put audit identifiers on the air or change SIS framing. Keep unanswered attempts unknown until a matching late result resolves them. Count a replacement transmission as a new attempt.

## Off-line decoder

[Off-line decoder contract](offline/recording-decode.md) defines the worker on the compute server that decodes closed recordings on a station data store. It writes the results next to the recordings. The [sidecar schema](offline/recording-sidecar.schema.json) gives the values that make a recording ready to decode.

## Compatibility scope

The implementation repositories still own their production APIs. At the Phase 0 pins, Phoenix describes status.usage as Object and the web copy defines Usage and UsageSource. [Usage schema](usage.schema.json) describes the typed block when present and permits additive fields. The enclosing field may be absent. Phase 2 resolves both differences in the assembled pair. The historical checkouts retain their original data.

Use Python 3 with jsonschema 4.x and run `python3 test_contracts.py`. The audit runner validates every observation. Version incompatible changes separately and retain the contract commit with each measurement.

## Checks on a pull request

Every pull request and push to main starts the `suite` workflow. It assembles the suite from the index pins with your commit in place of this repository's pin, and runs what `tools/harness.py select` picks for the changed paths. Contracts changes always run the contracts gate, the core ctest and the Web API and guide copy checks. A check that fails runs again on the base commit: only a failure the base does not have turns the run red, and the others are listed by name as KNOWN. A change that needs a second repository names it in the pull request body, for example `Suite-With: mARScom-contracts@pull/12`. To run one part by hand, see [Pull requests in the harness guide](https://github.com/Alex-Pennington/mARScom-station/blob/main/docs/harness.md#pull-requests).
