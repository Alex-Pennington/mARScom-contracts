# Independent Core API client

[Claim 3.2](https://github.com/Alex-Pennington/phoenix_nest_mars/issues/52) asks whether a second interface
can operate through the same Core API as the web screen. This is the acceptance test for
[contracts #3](https://github.com/Alex-Pennington/mARScom-contracts/issues/3).

## Run against a candidate

Use Python 3.10+ and the candidate's built `appliance-core`. From the contracts checkout, set `PAIR` to the
directory containing the candidate's `station` and `station-core` trees and `BUILD` to its core build directory.

```sh
GALE_REHEARSE_CORE="$BUILD/appliance-core" \
GALE_CLIENT_SERVICES_DIR="$PAIR/station-core/P/src/appliance-core/tests/fixtures/services" \
python3 -IB client/test_core_client.py -v
```

Use only disposable local test inputs. The apps fixture directory includes a synthetic `mars.json` with a
worked service that can send in the loopback pair. The station's ordinary test tables alone do not provide
that fixture. The client selects by the flags in `services_list`. It never edits a table to make it eligible.

For the candidate verdict, the companion index and harness changes stage the client in `tests/test_core_client.py`,
the three JSON files below in `tests/contract/` and the synthetic apps table in `tests/contract/services/`.
The offline unit target `unit:contracts-client` runs the staged client with `GALE_REHEARSE_CORE`. Only a green
candidate run counts toward #3. Missing inputs fail the client or produce NOT RUN at the harness gate.

`PNA_CORE_BIN` is a fallback for direct runs. `MARSCOM_CONTRACT_DIR` selects an explicit contract directory.
Without it, the client uses the sibling `contract/` directory in the assembled tree or this repository's `v1/`.
Run `python3 -B -m unittest discover -v` separately for offline checks of imports, fields and the type reader.
These checks do not start a core or establish acceptance.

## What the test proves

1. **A second client.** The test uses Python's standard library. It imports no apps or web code. The screen
   in pc-ale-2 talks to its own ALE host linked to the apps library, so it cannot establish this claim.
2. **Published interfaces.** [interfaces.json](../v1/interfaces.json) specifies loopback TCP with one JSON
   object per line. [core-api.json](../v1/core-api.json) supplies the commands, classes and field schemas.
   The client checks fields sent, including `change_when` by presence. The API's named prose
   (`mARScom-apps/appliance/docs/api.md`) supplies six request fields absent from the published JSON.
   `PROSE_FIELDS` records `emcon.on`, `emcon.prepare_id`, `emcon.confirm` under “emcon”, `net_open.name`
   and `net_open.roster` under “Nets”, and `get.id` under “list, get”. A new declaration makes that entry
   fail until the client uses the published field.
3. **Real core, local only.** The client launches one `appliance-core --loopback-pair` with fresh synthetic
   identities, two free loopback ports, a new store, a private home and copies of the tables. Before any
   change it checks both identities, loopback mode and restart EMCON on the same connections it uses for
   the test. It accepts no target address, configures no modem or radio, and reaps the child and removes
   the private directory on success and failure.
4. **Read coverage.** The sweep asks every read without arguments. `MAY_REFUSE_EMPTY` names the requests
   which may require arguments, stored data or a missing external component. A refusal must carry a
   nonempty error. Unknown commands, internal errors and unexpected refusals fail. Each success with a
   declared reply is checked for missing, extra and mistyped fields, including nested rows. Every reply
   must have a boolean `ok` and the fresh core's store mode. Commands without reply schemas have only the
   envelope and the workflow's explicit checks.
5. **Guide.** Six [guide vectors](../v1/guide-vectors.json) run against the actual embedded pages, including
   English, STE, a missing screen and generated form fallback. An invalid language must be refused. The
   other vectors involve different cards or profiles and have separate offline coverage in `test_contracts.py`.
6. **Operation and receipt.** A opens one net with B on its roster and checks `net_status`. A asks to release
   EMCON, verifies that it stays on, then answers that specific question with the operator's Y. B stays in
   EMCON. A addresses `net_callup` to the open net, checks the called roster and broadcast destination and
   verifies the outgoing row. After B's received count rises, both `list` and `get` must show the exact inbound
   message ID, source, destination, precedence and body. This proves receipt in the other store on loopback.
   It makes no claim about radio delivery, an operator acknowledgement or hardware.
