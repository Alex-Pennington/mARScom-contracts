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

## Second question: the IP backhaul as an ALE channel

Alex, 2027-01-02: "what is the ip backhaul was an ALE channel", then "simulate",
then "for instance if we connectred all the statiuons via audio/ip in ALE CHAN
IP or the like". In the question dialog he chose: the IP path is a simulated
channel. This section is research on that design. Nothing was run.

More commits read for this section: mARScom-station main 8a2b7cd and
mARScom-link main 91a129c. Alex approved the read in the question dialog.

### Answer

With audio over IP on a channel named IP, the backhaul touches the system at the
lowest level: the audio border between the radio (L0) and the modem (L1A and
L1B). All the layers above it stay as they are: the modem, ALE calling and LQA,
the 5066 node and its ARQ, the controller's gate and grants, the service tables,
the core and the forwarding rules. The internet is then one more radio.

The parts exist already, as the air of the T1 stand:

- The station controller takes its receive audio from an RTP stream:
  `audio-source = rtp:GROUP:PORT[:IFACE]` (`tools/gale_rx.py:244`, `:2886`), and
  `ale-audio-source` for the ALE link (`:271`).
- The radio head on Har (the Pi and the FT-857D) already gives its receive audio
  as RTP, with `tools/rtp_send.py` (`tools/radio_head.py`, header).
- `ale-link` has no radio control. It reads audio and writes audio
  (mARScom-link `src/ale_link.cpp`, header).
- The stand's air, `tests/rt_air.py`, sends each keyed burst as RTP to the far
  station. It knows the dial of each burst, so it can carry more than one
  channel. The stand has a third station that hears the same multicast group
  (`tests/rt_stand.py`, `RELAY_DEST`).

### The three levels compared

| Point | Second link in the core | 5066 records on TCP (`s5066-channel`) | Audio over IP on an ALE channel |
|---|---|---|---|
| Level | L3 to L2C border | L2C, below the 5066 node | L0 to L1 border, the audio |
| Core change | Two links, link selection | None found | None found |
| Forwarding rule | New field | None | None: the peer is an ALE address |
| ALE calls and LQA | Not used | Not carried | Carried as tones |
| Stations on one path | Each pair has a connection | Two only (`--a`, `--b`) | All stations on one audio bus |
| Service guard | Service must travel with the message | By channel | By channel: one IP channel for each service |
| Speed | Internet speed | Set by `--rate` | Modem speed, and each call needs ALE link time |
| Exists today | `S5066Client` as a pattern | T1 stand, `127.0.0.1` only (`tools/arq_ctl.py:1051`) | T1 stand air, on one host |

### What the audio design needs

1. A transmit path to the bus. Today a burst is played by `aplay` under gale-key
   or sent to the Pi by `draws-send`. The stand replaces `aplay` with a fake.
   The product needs a radio type that sends the burst as RTP and keys nothing.
2. An audio bus for more than two stations on the VPN. `audio-source` accepts
   only a multicast group. A VPN that does not carry multicast needs a relay
   that mixes the transmitters.
3. A receiver that stays on the IP channel. A radio that scans HF cannot also
   listen to the bus. The radio table must hold an IP receiver that does not
   scan.
4. A channel entry with no frequency. The controller's frame checks (radio on
   its channel, the table, the tuner) must pass for it.
5. A hard separation of the two transmit paths: a burst for the IP channel must
   not key the radio, and a burst for a radio channel must not go to the bus.
6. Bandwidth. RTP L16 at 48 kHz mono is about 770 kbit/s, continuously, for
   each stream. A lower rate or a codec is not tested with the modems.

### Limits of the audio design

- The data rate is the HF modem rate. The internet hop is as slow as a radio hop
  with a perfect signal.
- One transmitter at a time on the bus, as on one frequency. Two stations that
  key together collide.
- The core has one link and one "on air" state, so HF and IP sends cannot go at
  the same time. Not checked: whether the controller can run two ALE links.
- Radio silence (EMCON), the grants and the transmit gap hold an IP send as they
  hold a radio send. That is what the code does. Whether it is wanted is Alex's
  decision.
- Authentication is only the VPN. A host on the bus can send audio as any call.

### Alex on the audio design

Alex, 2027-01-02, after he read the audio design: "thats a bad way but a good
clear exampel". So audio over IP is not the design. The example shows the idea:
the internet path is a channel, and the system selects it as it selects a
channel. The carrier must be something other than audio.

### The same idea with bytes in place of audio

The station controller already has one place where "the air" is an object that
can be changed: `tools/arq_ctl.py` in mARScom-station. The setting `s5066-air`
selects it (`:841`, `:1045-1055`). There are two kinds today:

- `RadioAir` (`:587`): the 5066 transmission is built as modem audio and keyed.
- `ChannelAir` (`:525`): the 5066 transmission goes as records on a TCP
  connection to `s5066-channel`. No audio, no modem, no key.

Both kinds sit behind the same gate (`:1431`). The gate passes a transmission
only on an ALE link that is up in the service of the node, and the ALE link
carries its channel (`c["ale_channel"]`, `:699`). So the controller already
knows the channel of each transmission at the point where it selects the air.

An IP channel without audio is then: a third kind of air, which carries the same
records to the far station on the VPN, and which the controller selects when the
channel of the ALE link is the IP channel. The level is L2C, below the 5066 node
and above the modem. The core, the forwarding rules and the 5066 node do not
change.

What this does not have today:

1. One air for each station, not one for each channel. `self.air` is one object
   from one setting (`:787`, `:1045`).
2. The channel air accepts only `127.0.0.1` (`:1051`), and `s5066-channel`
   joins two sides only (mARScom-link `src/s5066_channel.cpp:6`).
3. An ALE link on the IP channel without tones. `ale-link` makes a link with
   audio only. The gate needs a link, so the controller needs a way to make a
   link on the IP channel that sends no audio. Not read: how `tools/ale_ctl.py`
   could do this.
4. A path for a burst that does not use ARQ. Those go through `gale_tx` as
   modem audio, not through the 5066 node. Not read for this design.
5. The handoff's objection to its design 3 stays: the 5066 node runs its HF ARQ
   and its HF timers on a path that loses nothing.
