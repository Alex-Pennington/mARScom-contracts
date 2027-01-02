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

## Alex's ruling: it starts as an ALE channel

Alex, 2027-01-02: "it must start at as an ALE channel". The design starts at the
ALE channel. The internet path is a row in the channel table of a service, and
the station reaches a peer on it with an ALE link, as on a radio channel.

This section follows one link claim through the station controller
(mARScom-station main 8a2b7cd) and names each place that assumes a radio. It is
research. It is not a plan.

### The path of a link claim today

`ale_ctl.py:925` (`set_up`) does these steps in sequence:

| Step | Code | What it assumes | For an IP channel |
|---|---|---|---|
| 1. Select the channel | `ale_ctl.py:930`: the channel named, else the best by LQA, else the service's send channel | A label of the service | No change: the IP channel is a label |
| 2. Find the row | `gale_rx.py:4701` (`channel_of`) | The row belongs to the service | No change |
| 3. Is ALE allowed on the row | `ale_ctl.py:461`: the row flag `ale_<generation>` | Generations `2g` and `3g` | A flag for the IP link kind |
| 4. Service table rules | `gale_rx.py:4732` (`table_refusal`) | The row has the service's mode, and its dial passes the key rules | A rule that allows a row with no dial |
| 5. Pick the radio and tune | `gale_rx.py:4715` (`pick_radio`), `:5471` (`claim_tune`) | A radio whose range holds the dial; tune and read back | A radio entry for the internet path; no tune |
| 6. Make the link | `ale_ctl.py:830-847`: `LINK ADDR` to the link program | `ale-link` (2G) or RLSU (3G), each a program with a control socket | A link program that makes the link with no tones |
| 7. Key each frame | `ale_ctl.py` `order_frame`: each frame is a WAV, keyed as one order | gale-key or the radio head | No key |
| 8. Carry the traffic | `arq_ctl.py:1431` (gate), `:1045` (air) | One air for the station | The air selected by the channel of the link |

Step 1 is where your idea fits with no change. The rest are the places to
change.

### Three findings

1. The channel row must have a dial in HF and a mode from a fixed list
   (`channels.py:96-100`). This is the first place that refuses an IP channel.
   A row with no frequency is a change to the channel table format, and the
   core's copy of the plan (`src/channels.h` in mARScom-network) has the same
   form.
2. The controller already picks a radio for each row (`pick_radio`). So an
   internet path as one more entry in the radio table is the pattern that is
   there. Skuld's fact agrees: Gangleri keys through gale-key and Har through
   the radio head.
3. The link program is already one of a set. `ale_ctl.py:443-464` has
   "generations": `2g` (`ale-link`) and `3g` (RLSU). Each is a program behind
   the same control lines (`LINK`, `RELEASE`, `LINKED`, `UNLINKED`), and each
   row has a flag for each generation. A link kind for the IP channel that
   speaks the same control lines goes in the same place.

### Not known

- LQA. The ranking uses only 2G measurements (`ale_ctl.py:904-923`). An IP
  channel has no BER and no SINAD. How it ranks against a radio channel is a
  decision.
- Scanning. Not read: how the scan plan and the scanner treat a row that no
  radio scans.
- The called station. Not read: how a station answers a call on the IP channel
  (`answer_claim`, the `ale` grant).
- A burst without ARQ. Not read for this design.
- The pr1 branches `integ/c14-0101` change station and link. They are not in the
  Saga bare repositories, so this read is of main.

## The channel with bytes: Alex's model and the attack

Alex, 2027-01-02:

- "i agree with te model minus the actual audio demod... would that work?
  attack that"
- "vpn"
- "VPN TAP or TUN no addresses use udp"

The model: one channel on the internet that all the stations use as an ALE
channel. It carries bytes, not audio. It is on a VPN. The stations send UDP and
use no IP address for each other. The ALE address is the address.

### Attacks that failed

1. "ALE needs tones." The ALE protocol is separate from the audio. mARScom-link
   `src/ale_link.h` says: "No sockets, no clock, no radio: the driver passes the
   time in ..., hands over decoded words, says when the channel is busy ... and
   takes the frames to transmit." `tests/ale_link_test.cpp` drives two of them
   with no audio.
2. "The 5066 node needs a slow modem." The node accepts `data_rate` up to
   100000000 (`src/s5066_node.cpp:239`), and the test channel carries its
   frames as bytes.

### Real problems

1. The internet has no shared channel. A TAP VPN solves this: it is one Ethernet
   segment, so a UDP broadcast or multicast datagram reaches all the stations
   with no list. A TUN VPN carries IP packets from one station to one station,
   and in general it does not pass a broadcast between stations. WireGuard is
   TUN only. Not read: which VPN the estate uses.
2. The safety gates assume a transmitter (grant, operator's y, radio silence,
   transmit gap, frequency rules, dummy load check). Each exception for the
   internet channel is a change in the code that protects the real transmitter.
3. A channel with no frequency breaks the formats (channel table, the core's
   plan, the scanner). A false frequency is dangerous, because a radio can tune
   to it. With UDP, the channel has a natural identifier: a port, or a
   multicast group.

### What "no addresses" changes

With no IP address for each station, the VPN proves only that a station is a
member. It does not prove which member. A member can send with the ALE address
of a different member. This is the same as on a radio channel.

### Smaller points

- A TAP VPN has a server that connects the stations. If it stops, the channel
  stops, and ALE goes to a radio channel.
- UDP can lose a datagram. ARQ repairs that. A message without ARQ can be lost,
  as on radio.
- One datagram must be smaller than the VPN's packet size. A 5066 frame is at
  most about 1 kB, so it fits.
- The controller already reads multicast on a named interface:
  `audio-source = rtp:GROUP:PORT[:IFACE]` (mARScom-station `tools/gale_rx.py`).
- The ALE and 5066 timers are set for radio. The core sends on one link at a
  time. Messages without ARQ need a byte path. Third-party rules apply at the
  far gateway.

## Alex: "give vpn a freqwuency and a 'radio'"

Alex, 2027-01-02. The VPN channel gets a frequency value in the channel table,
and the VPN gets an entry in the radio table.

### Why this fits the code

The controller already selects a radio for each channel row by frequency.
`pick_radio` (`gale_rx.py:4715`) takes the first radio whose `freq_range_hz`
holds the row's dial and whose modes hold the row's mode. So:

- If the VPN frequency is outside the range of each real radio, no real radio is
  selected for the VPN channel.
- If the range of the VPN 'radio' holds only that frequency, the VPN 'radio' is
  not selected for a real channel.

The separation of the two transmit paths is then the range check that is there
today. It needs no new exception in the key path.

### The rule that makes it safe

The VPN frequency must be a value that no real radio can accept. A value inside
HF is not safe: the range of a real radio holds it, and the selection then
depends on the sequence of names in the radio table.

### What refuses it today

1. The channel table accepts a dial only from 1.5 MHz to 30 MHz
   (`channels.py:97`, `services.py` `HF_HZ`). A value outside HF needs a change
   to this rule.
2. The service table must allow a key on that value: it must be inside the
   service's bands, data segments and automatic segments
   (`services.py:449-462`, `key_refusal`). Each service table needs an entry
   for the VPN value.
3. The row's mode must be the service's default mode (`gale_rx.py:4738`).
4. The controller drives only two driver kinds (`gale_rx.py:2066`, `DRIVEN`).
   The VPN 'radio' needs a third kind that accepts a tune and reads it back.

### What to keep away from the VPN channel

- The antenna tuner. After each tune the controller tells the tuner the
  frequency (`gale_rx.py:8071`, `tuner_follow`).
- The radio head's list of permitted frequencies (`channels.py`, `draws-list`).
  The VPN row must not go into that list.
- The scan plan of a real receiver.
- The station records. A record that shows a frequency for a send that was not
  on the air is a false record.

## Alex: the frequency is a value like an IP address

Alex, 2027-01-02: "plan on using a frequency like an ipaddress or somehting the
like." The value in the frequency field of the VPN channel is an identifier of
the VPN channel, such as its IP address written as a number. It is not a radio
frequency.

What this gives:

- One field holds two facts: that the row is the VPN channel, and where the
  channel is on the VPN (for example a multicast group).
- An IPv4 address as a number is far above HF in most cases. A multicast group
  (224.0.0.0 to 239.255.255.255) is 3.76e9 to 4.03e9. The 192.168 range is
  about 3.23e9, and the 172.16 range is about 2.89e9. No HF radio accepts such a
  value, so the condition "no real radio can accept it" holds.

What to check:

- The 10.0.0.0 range is 167772160 to 184549375. As a frequency that is 168 MHz
  to 185 MHz, which is in VHF. A radio with VHF in its range can accept a value
  there. Compare the value with `freq_range_hz` of each radio in the radio
  table before it is used.
- The frequency field is a whole number of Hz in each format read here. Not
  checked: each place that stores or compares it, for a value above 2^31.
- The rules in "What refuses it today" and "What to keep away from the VPN
  channel", above, do not change.

## Two guards between the VPN channel and a real radio: options for Alex

Skuld (the lead agent) gave this as information on 2027-01-02. It is not a
ruling. Alex decides.

The guard in "The rule that makes it safe", above, compares a number with the
range of each radio. It is correct only if each radio table is correct.

- Guard A, by kind. The VPN channel has a kind of its own in the channel row.
  The code for a real radio refuses a row of that kind before it reads the
  number. The row already has a field of this type: `mode`, with a fixed list
  (`channels.py:58`). One more mode value is possible, but the service table
  rule "the row's mode is the service's default mode" (`gale_rx.py:4738`) then
  needs an exception for it.
- Guard B, by value. The VPN frequency is a value that no real radio accepts.
  This is Alex's direction (a value like an IP address).

Option 1: Guard B only. Fewer changes. Safety depends on each radio table.
Option 2: Guard A first, Guard B second. One more change to the channel row
and to the mode rule. An error in a radio table then does not key a radio.

## Open for Alex

1. Does the "no route between services, ever" rule permit the VPN channel as a
   channel of one service?
2. Does radio silence (EMCON) hold a send on the VPN channel? The code holds it
   today.
3. Gateway stations only, or may a user station with internet be on the
   channel?
4. Who operates the VPN?
5. Option 1 or option 2, above.

## After pr1

Compare this read with the new main of network, apps, station and link. The
pr1 repairs change them.

## Tor and BitTorrent as alternatives with no server of ours

Alex, 2027-01-02: "explor, tor, and torrent as non server dependedn
al;ternitives. whild shot".

Source: general knowledge of the two systems. Nothing was installed or tested,
and no document was read for this section. Check each statement before a
decision.

The need: a channel that all the gateway stations are on, with no server that
we must operate and that stops the channel when it stops.

### Tor (onion services)

How it would be used: each station is an onion service. A station connects to
each other station through the Tor network.

- Good: no server of ours. It works from behind a home router, a mobile network
  or a satellite link, because each station only makes outgoing connections.
- Good: the onion address of a station is its public key. So the address proves
  which station it is. This solves the identity problem of the VPN with "no
  addresses".
- Good: the traffic is encrypted.
- Bad: Tor carries TCP only. It does not carry UDP, and it has no broadcast. The
  channel program must keep one connection to each other station and copy each
  transmission to each connection. So each station needs the list of onion
  addresses.
- Bad: the delay is large, from some tenths of a second to some seconds, and it
  changes. The ALE and 5066 timers are made for radio, so they can accept this.
- Bad: it depends on the Tor network, which other persons operate. Some
  networks block Tor.

### BitTorrent (the DHT)

The part that is useful is the DHT: the table that BitTorrent clients share to
find each other with no tracker.

How it would be used: each station announces itself in the DHT under one secret
key for the channel. Each station finds the internet addresses of the others
there. Then the stations send UDP to each other directly.

- Good: no server of ours, and no list of members. A station needs only the
  channel key. This is the nearest to "no addresses, use UDP".
- Bad: it only finds stations. It does not carry the traffic, and it does not
  encrypt or prove identity. We must add that.
- Bad: direct UDP between two stations fails when the two are behind routers
  that do not permit it. Mobile networks and satellite links are frequently of
  this type. A ship is the most probable station to have this problem.
- Bad: each station that knows the channel key can see the internet addresses
  of all the stations.
- Bad: a new station finds the DHT through start servers that other persons
  operate.

A second idea with BitTorrent: each message is a small torrent, and the group of
stations is the swarm. Then all stations get each message, as on a shared
channel. This is a message store, not an ALE channel, so it does not agree with
"it must start as an ALE channel".

### Comparison

| Point | TAP VPN | Tor | BitTorrent DHT |
|---|---|---|---|
| Server of ours | Yes, one | No | No |
| Depends on servers of other persons | No | Yes, the Tor network | Yes, to start |
| Shared segment with broadcast | Yes | No | No |
| UDP | Yes | No, TCP only | Yes |
| Works behind a mobile or satellite link | Yes | Yes | Not always |
| Proves which station | Only with addresses | Yes, by key | No |
| List of members necessary | No | Yes | No, one channel key |
| Delay | Small | Large | Small |

### Conclusion (mine, not ruled on)

- Neither one gives a shared segment. The channel program must do the copy to
  all stations in each case.
- Tor can carry the channel with no server of ours, and it solves identity. It
  costs UDP and speed.
- The DHT can find the stations with no list, but it cannot connect a station
  behind a strict router.
- Not examined, and possibly nearer to the need: a mesh VPN with a layer 2
  mode and no single server.

## Alex's ruling: VPN with UDP broadcast

Alex, 2027-01-02: "ok lets stick with vpn upd broadcast". Tor and BitTorrent are
not used.

The design basis, all in Alex's words of 2027-01-02:

1. "it must start at as an ALE channel"
2. The model "minus the actual audio demod": the channel carries bytes.
3. "VPN TAP or TUN no addresses use udp", then "vpn upd broadcast".
4. "give vpn a freqwuency and a 'radio'"
5. "plan on using a frequency like an ipaddress or somehting the like."

What follows from "UDP broadcast" (mine, not ruled on): the VPN must pass a
broadcast from one station to all the others. A TAP VPN does this. A TUN VPN in
general does not. Not read: which VPN the estate uses, and whether it can do
this.

Nothing is approved for building.

## Which VPN: Alex, "this wuld be another vpn"

Alex, 2027-01-02: "this wuld be another vpn". The channel is on a VPN of its own.
It is not the estate's VPN.

Fact, read on Saga on 2027-01-02 (interface list only, nothing changed): the
estate's VPN interfaces `wg0` and `wg-ondemand` are WireGuard. WireGuard is a
layer 3 tunnel. It does not pass an Ethernet broadcast between stations. So the
estate's VPN alone does not meet the ruling "VPN with UDP broadcast", and Alex's
statement removes it from the design.

Skuld asked for a comparison of three ways to get the broadcast. Source: general
knowledge. Nothing was installed or tested. Check each statement before a
decision.

| Point | 1. Layer 2 tunnel inside WireGuard (VXLAN or GRETAP) | 2. A VPN with TAP | 3. The sender copies the packet to each station |
|---|---|---|---|
| True broadcast | Yes | Yes | No. The result at the receiver is the same |
| List of stations | At the central server, or at each station | None at the stations | Yes, at each station or at a relay |
| Station behind a home router | Makes one outgoing connection to the server. Needs Linux with root for the second tunnel | Makes one outgoing connection to the server | Makes one outgoing connection to the server |
| Central server down | The channel stops | The channel stops, if the VPN has one server. A mesh VPN with a layer 2 mode continues between stations that can reach each other | The channel stops, if the traffic goes through the server |
| Packet size | Smallest: two tunnels use space | Smaller than normal | Normal for the VPN |
| Parts to operate | Two layers | One VPN | One VPN and one copy program |
| Agrees with "another vpn" | Only as a new WireGuard network with the tunnel on it | Yes | Only on a new VPN |

In each case, when the channel stops, a call on it gets no answer and ALE goes
to a radio channel.

Conclusion (mine, not ruled on): option 2 is the direct reading of Alex's words
"VPN TAP", "udp broadcast" and "another vpn".

Not decided: who operates this VPN, and on which host its server is.
