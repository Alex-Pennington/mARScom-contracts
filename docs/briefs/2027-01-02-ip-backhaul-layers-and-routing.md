# Research: the level at which an IP backhaul touches mARScom

Written 2027-01-02. Task, in Alex's words: "your task is to research at what
level an ip backhault would tough. look at the layers and routing."

This is research. It is not a plan, and nothing here is approved for building.

## Commits read

- mARScom-contracts main 9d9e52e (layer map, registry, API contract).
- mARScom-network main 38513ec (routing, dispatch, drivers).
- mARScom-apps main 6b40175 (API guide, `main.cpp`, `bbs.h`).
- Not read: the branches `integ/c14-0101`. They are not in the Saga bare
  repositories of network and apps. The pr1 repairs can change line numbers.

## Answer

An IP backhaul is a second link below the messaging core. It enters at the
driver interface, at the border between the Network layer (L3) and the data
link (L2C). The function that selects it is link selection. The API guide puts
link selection in the Network layer ("which link controller carries the
traffic", apps `appliance/docs/api.md:476-479`). The code has no link selection
today, because the core has one link.

Nothing below the driver interface changes: the 5066 node and its ARQ (L2C),
the ALE link (L2B), station control and scan (L2A), the modems (L1B), the DSP
(L1A) and the radio (L0). Nothing in the Greybeard layer map is in the path.
Message format and encryption (L6) do not change.

## Where each part is, in the code

| Function | Code | Module in the layer map | Change for an IP link |
|---|---|---|---|
| Select the next hop | `host/forwarding.inc:10` (`rule_for`), `:91-111` (`send_routed`), `:441-501` (`next_ale`); stamped into `bbs.cpp` | BBS, L7 | A rule must name an internet peer in its address list |
| Refuse a crossing between services | `src/route.cpp:46-92` | NET, L3 | None, if the service comes with the message |
| Hold the link and send | `host/dispatch.inc:137-138`, `:189`, `:275`; `host/src/core.h:638`; stamped into `core.cpp` | QUEUE, L4 | Hold two links, and select one per message |
| The link | `src/modem.h`, `src/s5066_client.h` | ADAPTER and SIS, L2C/L3 | One new driver |
| Build the link at start | apps `appliance/src/main.cpp:637`, `:1012-1040` | RUNTIME | One more `--link` kind, or two links at once |

The guide and the layer map do not agree on one point. The guide says that the
routing table and store and forward are Network layer functions. The layer map
puts the file that does them, `bbs.cpp`, in BBS at L7. So the next-hop decision
is a Network function by the model and an application module by the file.

## Routing facts, from the code

1. The rule matches the recipient of the message (a routing indicator or a
   call), not the link. The next hop is `rule->ale[pos]`, and the message is
   submitted again to that address with `core_.submit` (`forwarding.inc:110`).
   A relayed hop is an ordinary message.
2. If the copy fails, expires or gets no acknowledgement, the engine submits to
   the next address of the rule (`forwarding.inc:441-501`). A receipt from the
   next hop stops that. So an internet peer first and a radio address second
   gives fallback with no new logic.
3. The route function only checks the service. It does not select a next hop or
   a link.
4. The core has one `modem_` and one `on_air_` state. One busy link stops all
   sends (`dispatch.inc:138`).
5. Radio silence (EMCON) stops all sends before any link is looked at
   (`dispatch.inc:137`). As the code is today, EMCON will hold internet sends
   too. A different behaviour needs a ruling and a code change.
6. The link gate (`dispatch.inc:1-4`, `:143-164`) holds a message until the ALE
   link monitor reports a link to its destination. An internet peer has no ALE
   link. With the gate on, a message to an internet peer waits and then fails.
   The gate must know the internet link.
7. The transmit gap (`tx_gap_s`, `dispatch.inc:139`) is one timer for the
   station. An internet send will reset it and will wait for it.
8. The frame between cores (`src/frame.h:10`) has no service field. On receive,
   the service comes from the link: the SIS socket name (`host/receive.inc:10`)
   or the capture sidecar (`src/greybeard_modem.cpp:618`). The driver interface
   carries it already: `ModemDecode.service` (`src/modem.h:18`). An internet
   driver can give the service with each frame through `on_decode`, for example
   with one connection per service. The frame format does not have to change.
9. An acknowledgement goes out through the same `modem_->send`
   (`dispatch.inc:189`). `on_rx` does not say which link the bytes came from.
   With two links, the core must record the link of each received frame, so
   that the acknowledgement goes back on it.
10. `S5066Client` is the pattern for an addressed driver: it reads the
    destination from the frame and finds the peer in a peers file
    (`src/s5066_client.h:10`, `:49`).

## Not done

- Nothing was built or run. No repository other than mARScom-contracts was
  changed, and that only by these two files under `docs/briefs/`.
- The standards text (141B Appendix D, STANAG 5066) was not read in this work.
  The statements on Level 2 and Level 4 come from the handoff of 2027-01-01.
- mARScom-station, mARScom-link and mARScom-web were not read.
