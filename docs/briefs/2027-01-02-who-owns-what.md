# Who owns what in mARScom, from the source of 2 January 2027

Read at GitHub main: contracts d13e04c, web ff135f8, apps 6b40175, network 38513ec, station 8a2b7cd,
harness c66edc2, mARScom 56583c1. "Contract" means a file in mARScom-contracts. The layer labels of
`v1/registry.json` modules are the proposed families of README.md:19; `mARScom/REPOSITORIES.md` is not a contract.

| What | Owner: repository, layer | A contract says so | Only a child repo or nobody says so |
|---|---|---|---|
| Screens | web, `src/screens/` (UI, L7) | registry.json:310 UI, web. harness.md:25 names the Screen surface: `data-testid`, `data-text-id` | web README.md:7 |
| Keys of a page | web, `src/frame/KeyList.tsx`, `key-list.ts`; tables `src/keys.ts`, `src/screens/msg/keys.ts` | key-list.md:5 "the operator page of mARScom-web", a part of the Screen surface (:3) | Key names of the form `screens.<id>` (web key-list.ts:96) are not in key-list.md:12 |
| Key rules: when a key acts, the question before an act | web, `src/frame/guards.ts`, `src/confirm/protected.ts`, `src/confirm/gate.ts` | **None.** key-list.md:20-24 describes the rules and names no owner | The station's own check of a key order is apps `api_key.cpp:203` |
| Messages | compose, receive, in-box, store: apps (MSG, L7). queue, route, retry, receipt: network (QUEUE, L4) | registry.json:250 MSG apps, :270 QUEUE network; P.layers.json:510, :515 | REPOSITORIES.md:35 "Network owns delivery policy. Apps supplies persistence". The store code is in both repos, byte for byte |
| Radio state: PTT, channel, ALE link | station (RADIO L0, KEY L0/L2A); ALE link state, LQA: link (LINK, LQA L2B) | registry.json:230, :234, :274; interfaces.json:13 "Respect ... controller channel selection ... A grant does not prove transmission" | apps README.md:34 "Station retains transmit authorization" |
| Station state: log, EMCON, restart | restart, runtime: apps (RUNTIME, Management). station log: apps `api_inbox.cpp`. EMCON: the command in apps, the flag writer in network | registry.json:282 RUNTIME apps | **None** for the station log and EMCON. The station log is written in MSG code, not in the LOG layer (registry.json:238) |
| The contract | mARScom-contracts `v1/`; web holds a byte copy of core-api.json, apps and web hold guide copies | README.md:15 "Keep changes in the child repos", :20 "update mirrors and hashes together" | Who may edit the contract text is not written in any contract |
| What an outside device may rely on | The profiles of interfaces.json: operator (TCP 4100, `/ws`, core-api.json), station socket, scanner, SIS, modem, capture. For a screen device: the Screen surface and the key list, read in the page | interfaces.json:3-36; harness.md:22-28; key-list.md | **None** for a device other than gale-web and the harness: interfaces.json names gale-web as the only operator client. **None** for the log printer (contracts#30) |

What this means for a device at the terminal end (Alex, 2026-12-31: HMI modules are sideloaded and live at the
terminal end of the contract): today it may rely only on the page's tags and key list and on core-api.json reads.
No contract names it as a client, and no contract gives it the key rules; it reads "works now" from the key list.
