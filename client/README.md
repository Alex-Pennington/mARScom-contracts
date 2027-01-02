# Independent Core API client

[Claim 3.2](https://github.com/Alex-Pennington/phoenix_nest_mars/issues/52) asks whether a second interface
can operate through the same Core API as the web screen. This is the acceptance test for
[contracts #3](https://github.com/Alex-Pennington/mARScom-contracts/issues/3).

## Run against a candidate

Use Python 3.10+ and the candidate's built `appliance-core`. From the contracts checkout,
set `BUILD` to its core build directory. Both the independent client and the proposed
[request declarations](../v1/core-requests.json) must be present.

```sh
GALE_REHEARSE_CORE="$BUILD/appliance-core" python3 -IB client/test_core_client.py -v
```

The [synthetic table](../v1/services/mars.json) is a Contracts-owned copy of the existing
loopback fixture. It carries no station identity, key or channel plan. The client uses a
private copy and selects the service by the flags in `services_list`. It never edits a table
to make it eligible. `GALE_CLIENT_SERVICES_DIR` can select an isolated fixture directory for direct tests.

The companion index and harness proposals stage the client in `tests/test_core_client.py`,
the operator profile, API, request supplement and guide vectors in `tests/contract/` and
the synthetic table in `tests/contract/services/`.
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
   [core-requests.json](../v1/core-requests.json) adds the six request fields the client uses for
   `emcon`, `net_open` and `get`. It adds only request declarations for commands that had none.
   The client rejects collisions with existing declarations and checks every field sent,
   including `change_when` by presence. There is no fallback to external documentation.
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
