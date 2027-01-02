# Owners v1 (draft)

Who decides four things that no other contract file assigns in words. This file describes the program as it is. It
decides nothing new. Read at GitHub main: web `ff135f8`, apps `6b40175`, network `38513ec`, station `8a2b7cd`,
mARScom `56583c1`; each line holds on the candidate 14 branches too (web `c92dc82`, apps `a0aa20e`, network `6f4a998`,
station `e9ade3a`, contracts `839d7be`). A module is a name of [P.layers.json](P.layers.json); its layer and proposed family are in
[registry.json](registry.json). Where the program gives no clear owner, the entry says **open** and why.

## When a key works

- **The page decides whether a press starts an action.** mARScom-web `src/frame/guards.ts` (`actionBlock`),
  `src/confirm/protected.ts` and `src/confirm/gate.ts`. The [key list](key-list.md) publishes the outcome as
  `data-key-ready`; it does not publish the rules. No layer file covers the web's TypeScript.
- **The core and the station controller decide whether a transmission follows.** A key order goes out only on the
  operator's y, and EMCON refuses it (apps `api_key.cpp`, `key_confirm`; module CONTROL, L2A). The station controller
  checks its service and channel tables; a grant does not prove a transmission ([interfaces.json](interfaces.json),
  station).
- A device at the terminal end reads the key list. It copies no rule.

## The station log

- **apps, module LOG (L7).** The entries are kept and listed by `ops.cpp` and `api_ops.cpp` (`.in` templates in apps;
  `log_add`, module LOG); the
  command `station_log` is answered in `api_station.cpp` (module API, L7, apps). The in-box report of the log is built in
  `api_inbox.cpp` (module MSG).
- The core's event log (command `log`) is a different log, kept in the store (`store.cpp`). Its replay is contracts#30.

## Radio silence (EMCON)

- **The state and the hold: module LINK** (`emcon.cpp`, `emcon.h`; L2B, proposed family link), in the apps tree. The
  command `emcon` is answered in `api_station.cpp` (module API, apps). Turning it off is two steps, the question and the
  operator's y.
- **The station controller** revokes its grants on EMCON and does not restore them when EMCON ends (mARScom-station
  `docs/station-controller.md`, grants).
- Each start of the core is in EMCON, whatever it was before (apps `docs/api.md`, emcon; contracts PR #23).
- **Open:** which repository owns EMCON's code. The module is in the apps tree, its proposed family is link, and
  mARScom-network `host/emcon.inc` holds the core's EMCON order too. No document names one owner.

## The contract text

- The contract files are in this repository. A change is reviewed in the child that owns the behaviour, and the copies
  and hashes change with it ([README](../README.md), Ownership and compatibility). Web keeps a copy of
  [core-api.json](core-api.json).
- A change to a suite repository is merged and pushed only on Alex's word (the suite workspace's `CLAUDE.md`,
  greybeard-ai-rules branch `project/mARScom`). That file is not in a suite repository.
- **Open:** who may write the contract text. No contract file names a writer, and no child's README does.
