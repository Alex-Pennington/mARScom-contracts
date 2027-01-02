# Independent client: the acceptance test of claim 3.2 (contracts#3)

Claim 3.2 of the pre-stage-8 evaluation: "The screen talks only to the core API; another interface could use the same
API." The audit found no second interface tested (phoenix_nest_mars#52, FAIL at landed code).

## What a proof must be

1. **A second client.** Not gale-web, and not built from its code.
2. **The contract only.** It knows the core from `v1/interfaces.json` and `v1/core-api.json`, and from the prose that
   `core-api.json` names for fields it does not declare yet (mARScom-apps `docs/api.md`). It imports no source of
   mARScom-apps or mARScom-web. Each prose field it sends is listed in the client (`PROSE_FIELDS`), so the gap in
   `core-api.json` stays visible.
3. **The real core.** The candidate's `appliance-core`, not a stand-in and not a library linked into the client.
4. **Operate, not only read.** It reads every read command and checks each reply against the contract, and it does one
   operator act that ends on the other station: release EMCON with the operator's y, send a net call-up, and see it
   arrive.
5. **Safe.** A loopback pair (`--loopback-pair`), no modem and no radio. The client starts the core itself and talks to
   no other.
6. **Counted.** A runner that gives each candidate its verdict starts it, and a missing core is a failure or NOT RUN,
   never a skip.

## Does pc-ale-2 count

No. pc-ale-2's screen (`screen/core.js`) uses core command names over `/ws`, but it talks to its own ALE host
(`host/handler.cpp`), which links the apps library `pna_ale` and answers with `pna::AleApi::handle`: apps source, not the
real core (point 3), and the host is built from apps code (point 2). No pc-ale-2 test runs its screen against
`appliance-core`. It shows that the command vocabulary serves a second screen; it is not the proof.

## Run

```sh
GALE_REHEARSE_CORE=/path/to/appliance-core GALE_CLIENT_SERVICES_DIR=/path/to/services python3 -B client/test_core_client.py
```

`python3 -m unittest discover` at the top of this repository does not start it: `client/` is not a package, and the
test needs a core. It is started as the harness unit target `unit:contracts-client` (mARScom-harness `tools/harness.py`).
