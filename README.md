# mARScom contracts

[Project index](https://github.com/Alex-Pennington/mARScom) · [Audit runner](https://github.com/Alex-Pennington/mARScom-audit)

## Offline performance evidence v1

[Observation schema](observation.schema.json) defines one timed attempt, joined to its run manifest by run_id. The key is (run_id, scenario, mode, trial). Trials start at 1. Duration is elapsed milliseconds measured by the observing process, including the boundaries documented by the runner. A failed attempt has a duration but contributes no successful latency. Skipped checks belong in the manifest. Never pool scenarios, builds or modes implicitly.

[Scenario definitions](scenarios.json) fix the measurement endpoints. An exact decode requires the expected mode, end marker and payload. A stored message requires verified receiver content. A frame acknowledgement is distinct from an operator receipt. Neither a local send nor a next-hop confirmation establishes end-to-end delivery.

[Delivery examples](delivery.json) distinguish local completion, node/client confirmation, inbox evidence and frame ACK. These are normalized audit labels. Do not put audit identifiers on the air or change SIS framing. Keep unanswered attempts unknown until a matching late result resolves them. Count a replacement transmission as a new attempt.

## Compatibility scope

The implementation repositories still own their production APIs. At the Phase 0 pins, Phoenix describes status.usage as Object and the web copy defines Usage and UsageSource. [Usage schema](usage.schema.json) describes the typed block when present and permits additive fields. The enclosing field may be absent. This candidate contract leaves both source copies unchanged. Guide copy differences remain open.

Use Python 3 with jsonschema 4.x and run `python3 test_contracts.py`. The audit runner validates every observation. Version incompatible changes separately and retain the contract commit with each measurement.
