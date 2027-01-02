# Findings: contract items for an internet link between gateway stations

Written 2027-01-02. These are findings from a read of mARScom-contracts at main
9d9e52e. They are not a plan and not a task. Nothing here is approved for
building. Alex assigns the task.

The design that these findings assume is "design 1" of the handoff of
2027-01-01: the internet hop is a second link in the messaging core, chosen per
next hop by the forwarding rules, and the STANAG 5066 node stays HF only. Alex
has not ruled on that design.

## Contract items that design 1 touches

1. `v1/core-api.json`, status reply. The reply is closed: a field that is not
   listed is a contract break. It has one `modem`, one `modem_ready` and one
   `modem_busy`. Ready and busy for a second link need new fields, unless they
   go in the `link` field, which is an untyped object in this file.
2. `v1/core-api.json`, commands. `route_set`, `route_list`, `route_del`,
   `route_move` and `route_rerun` are listed by class only, with no fields. A
   new rule field for an internet peer does not break this file. A new command
   for a peer table does: it needs an entry, and the README count of 186
   changes.
3. `v1/core-api.json`, `Message` type. It is closed. It has `service`, `world`
   and `waiting_for_link`. It has no `transport` or `link` field. To show which
   link carried a message, add an optional field.
4. `v1/interfaces.json`. There is no profile for a core-to-core link. The
   `modem` profile names only `ModemDriver` and the Appendix A socket. The `sis`
   profile gets the service from the socket name,
   `/run/gale-rx/sis-<service>.sock`. On the internet link the service must
   travel in the message, and a new profile must say so.
5. `v1/P.layers.json` and `v1/registry.json`. The gate fails on each new source
   file that is not listed and on each new include across modules
   (`check_layers.py:28`). A new driver needs a module. The drivers that exist:
   `loopback_modem` and `greybeard_modem` in ADAPTER, `appa_modem` in APPA,
   `s5066_client` in SIS. `main.cpp` and `core.h` need the new header in their
   include lists. The scanner does not read `.inc` files.
6. `delivery.json` and `v1/event.schema.json`. The evidence labels are
   `next_hop_node`, `next_hop_client`, `frame_ack` and `receipt`. None fits a
   confirmation from a peer core over the internet. The event list is closed, so
   a new event needs a new schema version.

Two smaller items:

- `v1/guide.sha256` pins 47 guide pages, `BBS-ROUTES.page` and `EMCON.page`
  among them. A text change to one of them changes its hash here.
- `scenarios.json` has no scenario that crosses an internet link.

## How a contract change must land

`check.py:96` requires `core-api.json` to be byte-equal in three places: this
repository, mARScom-apps `api/`, and mARScom-web `src/core/`. The README says to
review the change in the owning child repository, then update the mirrors and
the hashes together. An incompatible wire or semantic change needs a new
version.

## Open questions for Alex (from the handoff)

- Does the "no route between services, ever" rule treat the internet link as
  part of a service, or as a new kind of crossing?
- Does radio silence (EMCON) also hold internet sends? The answer decides
  whether the status reply needs one more field.
- Gateway to gateway only, or may a user station with internet use the link?
- Who runs the VPN and hands out peer addresses?

## Not done

- The gate (`check.py`) was not run. It needs the apps and web checkouts.
- The apps, web, network, station and link trees were not read in this work.
- What the `link` object in the status reply carries is not known here. It is
  in mARScom-apps.

## Check against the newer main (2027-01-02)

The read above was at 9d9e52e. That commit was 53 commits behind main on Saga
(52d1a38). Main on GitHub (d13e04c) is 9 commits ahead of Saga; those 9 change
only `v1/harness.md` and `v1/key-list.md`, which these findings do not use.

Each item was checked again at 52d1a38:

| Item | Still right | What changed |
|---|---|---|
| 1. Status reply is closed, one `modem`, `modem_ready`, `modem_busy`; `link` is an untyped object | Yes | Nothing in these fields |
| 2. `route_*` commands have a class only | Yes | The file now has 189 commands, not 186. The README says 188 |
| 3. `Message` has `service`, `world`, `waiting_for_link`, and no `transport` or `link` | Yes | Nothing |
| 4. `v1/interfaces.json` has no core-to-core profile | Yes | The file did not change |
| 5. Layer lists: each new file and each new include must be listed | Yes | `v1/P.layers.json` now has 151 files, not 144. The drivers are in the same modules |
| 6. `delivery.json` and `v1/event.schema.json` | Yes | The files did not change |
| Guide hashes | Yes | Still 47 pages; a second list, `v1/guide-ste.sha256`, is new |
| The byte-equal rule for `core-api.json` | Yes | It is now at `check.py:106`, not `:96` |

New in main and possibly of use: a `tx_state` command, and an `emcon.h` file in
the layer list.

The design changed after this file was written. The plan
(`2027-01-02-vpn-ale-channel-plan.md`) puts the work in the station controller,
not in the core. Items 1 to 3 then apply only if the operator must see the VPN
channel in a new field.
