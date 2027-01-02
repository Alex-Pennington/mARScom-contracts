# Plan: the VPN as one more radio for mARScom gateway stations

Written 2027-01-02. Rewritten the same day after Alex made the design simpler.
This is a plan for Alex to read. It is not final. Nothing in it is approved for
building. The research and its code references are in
`2027-01-02-ip-backhaul-layers-and-routing.md`, in this directory. The earlier
versions of this plan are in the history of this file.

## Status: stopped by Alex, 2027-01-02

Question in the dialog: "What do I do with the plan now?" Alex: "none of this is
worth moving forward on.  if we truly wanted to route messages we should do it
at the messaging core layer and make the METRIC for the route have a higher
priority".

- This plan does not go forward. No part of it is approved. The text below is a
  record of the examination and of why it stopped.
- The direction that Alex names is routing in the messaging core, with a metric
  for each route, and the better metric goes first. That is not designed here.
  Alex has not given it as a task.
- The handoff of 2027-01-01 has a design in the core (its design 1), and
  `2027-01-02-ip-backhaul-contract-findings.md` has the contract items for it.
  Neither has a route metric.

## Goal

Gateway stations exchange messages on the internet, as the last link in the
chain.

## The design in one sentence

The VPN is one more radio with one plain frequency, and it carries audio as the
radio of Har gets it; nothing above the radio changes.

## Alex's rulings (2027-01-02, his words, in sequence)

1. "it must start at as an ALE channel"
2. "i agree with te model minus the actual audio demod" (see ruling 12)
3. "VPN TAP or TUN no addresses use udp", then "ok lets stick with vpn upd
   broadcast"
4. "give vpn a freqwuency and a 'radio'"
5. "plan on using a frequency like an ipaddress or somehting the like." (see
   ruling 10)
6. "this wuld be another vpn"
7. "use a vpn with tap in the plan"
8. Question dialog: services, "Yes, one channel per service". Radio silence,
   "Yes, it stops VPN sends". Which stations can be on the channel: "this is
   not a distinction that the softweare makes, thats in the setup fiels and
   config, and needs to stay that way".
9. One guard between the VPN channel and a real radio: "option 2, one guard".
10. "note the vpn should be a plain frequencty not an ALE", then "channel", then
    "any mode coudl operate on it. it would then respect the antire stack".
11. Asked to confirm "the VPN is only one more radio with one plain frequency;
    nothing above the radio is special, so every mode works on it and the whole
    stack stays as it is": "Yes, that is it".
12. On what the VPN radio carries: "contenc, ahh this is the rub, this is the
    layer breaker right?" Then: "right and it we keep it like har does it then
    we still exersize the appliance at the lowest level possible at this link at
    the expence of wasted proccessor and ip bandwidthg". Asked to confirm "the
    VPN radio carries the audio, as Har's radio gets it, and the far station
    demodulates it": "Yes, audio like Har". This replaces ruling 2.
13. The VPN server and its operator: "its set in the setup files.  but i wil".
    The message stopped there. Asked for the second part: "I will tell you
    later".

## The design

- A VPN with TAP connects the stations. It is a VPN of its own, not the
  estate's VPN. Its server, its addresses and its members are in the setup
  files.
- The radio table of a station gets one more radio: the VPN radio.
- The channel table of a service gets one more channel with a plain frequency.
  The VPN radio is the radio for that frequency. Each service has its own VPN
  channel.
- Transmit: the station makes the audio of a transmission as it does today. The
  VPN radio sends that audio on the VPN to all the stations.
- Receive: the audio from the VPN is the receive audio of the VPN radio. The
  modems of the station demodulate it.
- Every mode works on the VPN channel, because a radio does not know the mode.
- The grants, radio silence, the service rules, the ALE link, the 5066 node, the
  core and the forwarding rules do their work as on a radio channel.

## Why the VPN carries audio and not content

A radio carries audio and does not know what is in it. If the VPN radio carried
content, it would have to take the content from each mode before the modem, and
give it back after the modem. Each mode would need its own work, and the radio
would have to know the modes. That breaks the layers. With audio, the link uses
the appliance down to the lowest level, and only the radio is different.

The cost, accepted by Alex: processor work and IP data.

## What is there today (mARScom-station main 8a2b7cd)

- "Every radio is an RTP L16 source": `tools/rtp_send.py` sends the receive
  audio of a radio as a multicast RTP stream, 48 kHz, one channel.
- The controller reads such a stream as its receive audio:
  `audio-source = rtp:GROUP:PORT[:IFACE]` (`tools/gale_rx.py:2886-2915`). A gap
  in the stream is filled with silence. The setting takes the name of a network
  interface.
- Har gets each transmission as one audio file. The controller copies the file
  to the Pi, and the Pi plays it (`tools/radio_head.py`).
- The T1 test stand has an air that sends each keyed transmission as RTP to the
  far station (`tests/rt_air.py`). It is test code for one host.
- The controller selects a radio for a channel by the frequency of the channel
  (`tools/gale_rx.py:4715`, `pick_radio`).

## The work

1. The VPN (setup, no change to mARScom)
   - A VPN with TAP.
   - A test that a multicast RTP stream from one station on the VPN arrives at
     all the other stations.
2. The VPN radio (mARScom-station)
   - One more kind of radio entry. It accepts a tune to its frequency and
     reports the same value.
   - Transmit: it sends the audio of the transmission as RTP on the VPN
     interface. It keys no transmitter.
   - Receive: its receive audio is the RTP stream from the VPN interface.
3. The setup files
   - The radio entry and its frequency range.
   - The channel row for each service, and the service table entry that permits
     a transmission on that frequency.
   - The VPN server, the addresses and the members.
4. The contracts (mARScom-contracts)
   - The controller operations and the layer lists change only if item 2 adds a
     file or an operation. The operator API does not change.

## The seven points, examined (2027-01-02)

Alex: "examine the seven points and identify gaps". Read at mARScom-station main
8a2b7cd: `tools/gale_rx.py`, `tools/rtp_send.py`, `tools/gale_key.py`,
`tools/channels.py`, `tools/services.py` and `docs/station-controller.md`. Not
read: `tools/live_110a.py`, the program that reads the audio stream. It is in
mARScom-modem, and that repository is not in the approved read.

### 1. Two radios at the same time

Result: not possible today. This is the largest gap.

- The radio table loader refuses a table with two radios that transmit: "the
  controller keys one radio" (`gale_rx.py:2208-2210`).
- The controller drives one radio for its receive schedule, the one that
  transmits (`gale_rx.py:2215-2219`).
- It has one receive audio setting and one recorder, for that radio
  (`station-controller.md`, "Each radio's recordings folder").
- One ALE program runs for each radio that the controller keys, so today one.

So a station can have the HF radio or the VPN radio as its transmitter. A
gateway needs the two.

### 2. The station's own transmission

Result: partly solved.

- For messages, the controller drops a burst that it heard while its own key was
  on: "its air time overlaps our key's" (`station-controller.md:1443`).
- The RTP sender sets multicast loop on (`rtp_send.py:236`), so a station gets
  its own audio back.
- Not read: what the ALE program does when it hears its own frame. On a real
  radio the receiver is silent while the transmitter is keyed.
- A firewall can drop the station's own multicast. On Gangleri this was measured
  on `eno1` (`station-controller.md`, "Why `lo` on Gangleri").

### 3. Two stations that transmit at the same moment

Result: a gap, and it is larger than the question.

- The reader expects one continuous stream from one sender. "With no packet for
  2 s ... the child exits", and the controller then reports the capture as
  ended. A new stream is taken as "a restarted sender" and filled with silence
  (`station-controller.md`, "The recorder on a stream").
- So a sender that sends only during a transmission looks like a dead radio
  between transmissions.
- And each station that sends a continuous stream to one group gives the reader
  many senders at all times. Not read: what the reader does then.
- A real radio adds the signals of all the stations. Nothing in the station does
  that for RTP streams. The test stand's air does it for one sender only.

### 4. The frequency rules

Result: a gap. No setup value passes all the rules and is safe.

- The channel table accepts a frequency only from 1.5 MHz to 30 MHz
  (`channels.py:97`).
- The service table accepts bands only in the same range (`services.py:164`),
  and a transmission must be inside a band (`services.py:449-462`).
- The controller takes the first radio, by name, whose range contains the
  frequency (`gale_rx.py:4715-4727`). An HF radio contains each HF frequency.
- So a VPN frequency that the tables accept is also a frequency that the HF
  radio can get. The one guard "by value" then does not hold.

### 5. Broadcast or multicast

Result: a gap in words, not in function.

- The controller accepts only a multicast group for its receive audio
  (`gale_rx.py:2886`).
- The RTP sender sends to a multicast group and can name the interface
  (`rtp_send.py:235-250`). Its default keeps the stream on the host (TTL 0).
- On a VPN with TAP, multicast arrives at all the stations. No code for
  broadcast is there.

### 6. The tuner, Har's frequency list, the scan plan and the records

- The tuner. After each tune, for each service, the controller tells the tuner
  the frequency. "A dial outside the daemon's 1.8 to 54 MHz is not sent"
  (`station-controller.md`, "The tuner"). So a VPN frequency in HF moves the
  antenna tuner. A gap.
- Har's frequency list. It takes each USB row that the service table permits
  (`channels.py`, `draws-list`). So a VPN row in HF goes to Har's radio as a
  permitted frequency. A gap.
- The scan plan. The scanner takes its channels from the scan plan of each
  service, and each line is checked against the channel table. The VPN channel
  is scanned only if a person puts it in a scan plan. Setup, no gap.
- The records. The logs do not carry a frequency. They carry the channel label.
  No gap, if the label shows that the channel is the VPN.

### 7. A lower audio rate

Result: possible only on the VPN wire.

- The rate is fixed at 48 kHz in the controller, the recorder and the RTP sender
  (`gale_rx.py:130`, `rtp_send.py:49`).
- The VPN radio can send a lower rate on the VPN and give 48 kHz to the station.
  Not tested: the effect on the modems.

## Gaps that the seven points did not name

A. The key. A transmission is keyed by gale-key or by the radio head. gale-key
   needs the steps that prove a real transmitter: the PTT line, the first
   transmission on the air, the dummy load. The VPN radio needs an owner of the
   key that has none of these.
B. CAT. A radio that the controller drives needs a data file and a CAT
   connection (`gale_rx.py:2195-2204`). The VPN radio has no CAT. The test stand
   uses a false radio on a test port.
C. The tune must select the stream. Each service has its own VPN channel. If all
   the VPN channels are on one stream, each station hears the other services.
   So the frequency of the VPN channel must select the stream. This is Alex's
   ruling 5 again: a frequency that is like an address.
D. The reader of the stream is in mARScom-modem. It was not read.

## What the gaps show (mine, not ruled on)

Points 2, 3, 5 and 7 and gap C have one cause: an RTP stream is not a radio
channel. One part can close them all. It is the part that a real radio and the
air do together:

- it sends the station's audio to the VPN only during a transmission,
- it adds the audio of all the other stations and leaves out its own,
- it gives the station one continuous stream on the host, as a sound card does,
- it selects the VPN stream by the frequency of the channel.

This part is the VPN radio. The station then reads it as it reads each radio
today.

Point 4 and the tuner and Har's list in point 6 have one cause too: the VPN
frequency must be in HF for the tables, and then a real radio can get it. A
value outside HF closes all three, but the two tables must permit it.

Point 1 and gaps A and B are in the controller itself: one transmitter, one
key owner, one CAT radio. They are not closed by setup.

## No mixing: a collision is dropped

Alex, 2027-01-02: "what if we dont mix the audio and collisions just get
dropped". It is a question, not a ruling. Nothing was tested.

Result (mine): it works, and it is simpler. The VPN radio then does not add
audio. It lets one sender through at a time.

How it can work: each RTP sender has its own number in each packet. The VPN
radio gives the station the audio of the first sender that starts. It drops the
packets of each other sender until the first sender stops.

Why the stack accepts it:

- On a real radio a collision destroys the two transmissions. Here the first
  one arrives. So this is not worse than radio.
- The ALE program listens before it transmits. It hears the first sender, so it
  waits.
- A call that is lost gets no answer, and ALE calls again after a random time.
- ARQ sends again what was lost. A message with no acknowledgement can be lost,
  as on radio.
- No mode that was read needs two signals at the same time.

What it does not remove. The VPN radio must still:

- give the station one continuous stream, with silence when no station
  transmits,
- leave out the station's own audio,
- select the stream by the frequency of the channel.

New points to decide:

1. Which sender is dropped: the second one (the first wins), or the two. "The
   first wins" is simpler and loses less. "The two" is nearer to radio, but the
   start of the first transmission is already in the modem when the second one
   starts.
2. Two stations can select different senders, because the packets arrive at
   different times. Radio has the same effect.
3. A sender that does not stop holds the channel for all the stations. A limit
   on the length of one transmission is necessary.
4. The end of a transmission. The VPN radio must know it quickly: by a short
   time with no packet, or by a mark in the last packet.

This does not change the three large gaps: one radio for each controller, the
frequency in HF, and the key and CAT.

## The part that selects the sender is on the VPN host

Alex, 2027-01-02: "so the 'mixer' would live on the vpn host". Nothing was
tested.

Result (mine): yes, and it is the better place.

How it can work: each station sends its transmission to the VPN host. The host
lets one sender through at a time. The host sends the result to all the
stations.

What this gives:

- Each station gets one stream from one sender, the host. The station's reader
  expects that today. So the receive side of the station needs no new part.
- All the stations hear the same sender. The point "two stations can select
  different senders" is gone.
- The limit on the length of one transmission is in one place.
- The VPN already stops when its host stops. So there is no new point of
  failure.

What it costs:

- If the station reads the host's stream directly, the stream must be
  continuous, because the reader stops after 2 s with no packet. At 48 kHz that
  is about 8 GB for each station for each day. A small part at the station that
  fills the silence removes this cost, and then the station has a new part
  again.
- The host sends a station its own transmission back, unless it sends a
  separate stream to each station. The test stand's air sends a separate stream
  to each station (`tests/rt_air.py`).
- The audio goes through the host, so each transmission is later by two network
  delays. The ALE reply times are about one second. Not measured.

A pattern that is there already: for Har, the controller does not key a radio.
It gives each transmission as a file to a remote unit, it sends a tune command
to that unit, and it gets its receive audio as a stream from that unit
(`tools/radio_head.py`). The VPN host can be such a unit, for all the stations
together. The controller has this radio kind today (`draws-unit`). Not
verified: if that radio kind can be used with no change. It also has its own
proof of a dummy load and its own meters, which a VPN host does not have.

This does not change the largest gap: one radio for each controller.

## First: a station with two radios

Alex, 2027-01-02: "ok, so this design really bears on addin the abilityo to have
two radios first". Then: "two tx/rx". So the first step of this plan is not
the VPN. It is a station controller with two radios, and each one transmits and
receives.

What the controller has for more than one radio today (mARScom-station main
8a2b7cd; the design text says "nothing assumes there is only one"):

- The radio table has one row for each radio.
- The controller selects the radio for a channel (`gale_rx.py:4715`).
- Claims and priority are for each radio.
- Each radio has its own folder for recordings.
- A second radio that only receives is permitted.

What is for one radio only today:

- One radio that transmits. The loader refuses a second one
  (`gale_rx.py:2208`).
- One key owner. "gale-key keys one radio" (`station-controller.md`, "The radio
  table").
- One receive audio setting and one recorder, for the radio that transmits.
- One ALE program, for the radio that the controller keys.
- One radio for the receive schedule (`gale_rx.py:2215`).
- The tuner gets the frequency of each tune, for each radio.
- In the core: one "on air" state, so one send at a time. This does not prevent
  two radios. It only prevents two sends together.

Not read: the 5066 node with two radios, the live receivers with two streams,
and each place in the 11000 lines of the controller that uses "the radio".

This step has a use with no VPN: a station with two HF radios.

## What two radios that transmit and receive need in the controller

Alex, 2027-01-02: "examine what two tx/rx radios needs in the controller". Read
at mARScom-station main 8a2b7cd (`tools/gale_rx.py`, `tools/ale_ctl.py`,
`tools/arq_ctl.py`, `tools/gale_key.py`, `docs/station-controller.md`) and
mARScom-apps main 6b40175 (`appliance/src/main.cpp`). Nothing was built or run.
The numbers below are counts of places in `gale_rx.py` that use a name. They
show the size of the search, not the size of the work.

### How the controller is made today

The controller is one object (`Runner`, `gale_rx.py:3298`, about 7000 lines). It
has one main radio and a list of other radios.

- The main radio is the radio that transmits (`cat_radio_of`,
  `gale_rx.py:2215`). All the machinery is for this radio.
- The other radios (`self.others`, `gale_rx.py:4469`) are CAT radios that only
  receive. The controller opens them and tunes them only for a claim.

### What is for the main radio only

| Part | In the code | Uses |
|---|---|---|
| The CAT connection, the last tune, the CAT errors | `self.cat`, `self.tuned`, `self.cat_stopped` | 48 |
| "The radio the controller drives" | `self.cat_radio()` | 26 |
| "This station is a radio head station" (one answer for the station) | `self.unit()`, `gale_rx.py:4610` | 32 |
| The receive schedule, the park channel, the net that it follows | `self.sched`, `self.target`, `self.park`, `self.following` | not counted |
| The recorder, its audio and the open recording | `self.rec`, `self.seg`, `audio-card`, `audio-source` | 20 and 22 |
| ALE link control: one manager, and it takes the main radio | `self.ale`; `ale_ctl.py`, `radio()` | 90 |
| The 5066 node and its air: one manager, fixed ports | `self.arq`; `arq_ctl.py:348` | 30 |
| The tuner: one command that waits, one child | `self.tuner_pending`, `self.tuner_child` | 4 |
| The dummy load proof of a radio head | `self.gate`, `self.gate_drv` | 5 |
| The key program: one PTT port, one sound card | `gale_key.py:1707`, `:1719` | - |
| The radio table rule: one radio that transmits | `gale_rx.py:2208` | 1 |

### What is for each radio already

- Claims and priority (`self.claims`, by radio name).
- The selection of a radio for a channel (`pick_radio`).
- The time of a key, for "our own transmission" (`key_state`, by radio name).
- The folder for recordings (the `recordings_dir` column).
- The core's folder for each radio (`--radio-recordings`).
- The control socket and the SIS socket folder are settings, not fixed paths
  (`control-socket`; the core's `--controller-sis-dir`).

### Two ways to get two radios (mine, not ruled on)

Way A: one controller with two main radios.

- Each part in the table above becomes one for each radio.
- The key program must key two radios, or two key programs must run.
- The core stays as it is: one controller, and the controller selects the radio
  by the channel.
- All of this work is in the code that keys a transmitter. The rule "the
  controller keys one radio" goes away, and each check that depends on it must
  be found.

Way B: two controllers, one for each radio.

- Each controller stays as it is. The rule "the controller keys one radio" stays
  true. The code that keys a transmitter does not change.
- The two controllers can run on one host: the control socket and the SIS socket
  folder are settings.
- The core must then use two controllers. Today it has one controller socket,
  one SIS socket folder and one link (`main.cpp:585`, `:114`; mARScom-network
  `host/src/core.h:638`). It must select the controller for each message.
- The API guide already puts this function in the core: "link selection (which
  link controller carries the traffic)" (mARScom-apps `appliance/docs/api.md`,
  "Services").
- Radio silence, the grants, the status and the recordings then have two
  sources in the core.

The difference: Way A puts the work where the transmitter is keyed. Way B puts
it in the core and leaves the key path as it is.

### Not examined

- How the core selects between two controllers for one service and one
  destination. ALE selects a channel inside one controller today.
- The live receivers with two audio streams.
- The contract items. Way B changes the operator API (status, and the items in
  `2027-01-02-ip-backhaul-contract-findings.md`). Way A changes the controller
  operations.
- The pr1 repairs. They change this code.

## Way A and Way B compared

Alex, 2027-01-02: "compare and contrast the two options". From the same read.
Nothing was built or run.

| Point | Way A: one controller, two main radios | Way B: two controllers, one for each radio |
|---|---|---|
| The code that keys a transmitter | Changes | Does not change |
| The rule "the controller keys one radio" | Goes away | Stays true |
| Where the work is | The station controller, one object of about 7000 lines | The core: two controller links in place of one |
| Who selects the radio for a message | The controller, by the channel. ALE can go from the VPN channel to a radio channel | The core. ALE in one controller cannot go to a channel of the other controller |
| Alex's model "the system selects the VPN as it selects a channel" | Kept fully | Kept inside each controller. Between the two radios, the core selects |
| Change to the core | None found | One link becomes two: the send state, radio silence, the grants, the status, the wait for a link, the acknowledgement on the correct link |
| Change to the contracts | The controller operations | The operator API, which has a closed status reply |
| Two sends at the same moment | No: the core has one send state | Possible, if the core has a send state for each link |
| A failure of one radio's software | Stops the two radios | Stops one radio |
| First step that can be tested | After the controller is changed | A station with only the VPN radio, with no change for two radios |
| Use with no VPN | Two HF radios under one ALE | Two HF radios, each with its own ALE |
| Parts to install and operate at a station | One controller | Two controllers, two sets of settings |
| Agreement with the API guide | The guide does not forbid it | The guide gives "link selection (which link controller carries the traffic)" to the core |

Where they are the same: the VPN radio kind, the VPN host, the setup files and
the frequency rule are necessary in the two ways. The pr1 repairs change the
station controller and the core, so each way starts from the new main.

The main contrast: Way A keeps the design that Alex described, where ALE selects
the VPN as one more channel, and it pays with changes in the code that keys a
transmitter. Way B keeps that code as it is, and it pays with the selection
between the radios in the core. That is the first design of the handoff again,
one level lower.

Recommendation (mine, not ruled on): start with the step that the two ways
share, a station with only the VPN radio. It proves the VPN radio and the VPN
host, and it needs no decision between A and B. Then decide. If the fallback
from the VPN to radio by ALE is the important property, Way A gives it. If the
safety of the key path is the important property, Way B gives it.

## Alex's decision: Way B

Alex, 2027-01-02, in the question dialog. Question: "For a gateway with an HF
radio and the VPN radio: which way goes in the plan?" Answer: "Way B".

So the plan is:

- Each radio has its own station controller. A gateway has two controllers: one
  for the HF radio and one for the VPN radio.
- A controller stays as it is. The rule "the controller keys one radio" stays
  true. The code that keys a transmitter does not change.
- The core uses two controllers and selects the controller for each message.

What follows (mine, not ruled on):

- ALE does not go from the VPN channel to a radio channel, because the two
  channels are in different controllers. The core must do that step. Not
  designed: how the core tries the VPN first and the radio second. The
  forwarding rules try their addresses in sequence today, but they do not name
  a controller.
- The core work is the list in "Gaps for design 1" of the handoff of
  2027-01-01, for two controller links in place of one link and one internet
  driver: a send state for each link, radio silence and the grants for each
  controller, the status of each, the wait for a link, and the acknowledgement
  on the link that the message came in on.
- The contract items in `2027-01-02-ip-backhaul-contract-findings.md` apply
  again: the closed status reply, the `Message` type, and the layer lists.

The sequence is then:

1. The VPN with TAP and the VPN host.
2. The VPN radio kind in the station controller, and a station with only the
   VPN radio. Two such stations exchange a message.
3. The core with two controllers.
4. A gateway with the HF controller and the VPN controller. A message goes from
   a radio channel to the VPN and back.

## Two points from the pr1 work, for two controllers

From Skuld, 2027-01-02, as information. Not verified in the code: the pr1
branches are not in the Saga bare repositories.

1. Radio silence (F11) must stop the two controllers. The screen must not show
   "nothing is keyed" when one controller does not answer.
2. pr1 refuses a message for a different station while a link is up (web#11, in
   network, link and station). With two links at the same time, this check must
   hold for each controller separately.

## How the core selects between two controllers, and a rethink

Alex, 2027-01-02: "examine how the core selects between two controllers AND
RETHINK". Read at mARScom-network main 38513ec and mARScom-apps main 6b40175.
Nothing was built or run.

### The examination: the core has no selection

The core is made for one controller. Its own text says: the station controller
"is the link controller for the one radio" (mARScom-network
`src/gale_key.h:6-7`).

The link to the controller is four objects, and the core has one of each:

| Object | What it does | Where |
|---|---|---|
| `modem_` (`GreybeardModem`) | Writes each frame to the outbox, reads the received bursts | `host/src/core.h:638`; apps `main.cpp:1036` |
| `gk_` (`GaleKey`) | The controller socket: status, prepare, grant, key, revoke | `core.h:730`; `main.cpp:1053` |
| The SIS link | One SIS connection for each service, in one folder | `main.cpp:1044-1055`, `:114` |
| `link_` (`LinkMonitor`) | Which stations have a link | `core.h:684` |

A message row has no field for a controller or a radio. It has `channel`, and
that is empty for most sends: the controller selects the channel
(`host/dispatch.inc:368`). A forwarding rule has no field for a channel or a
controller (apps `appliance/src/bbs.h:95-106`).

So for Way B the core needs a second set of the four objects, and a rule that
selects a set for each message. No such rule is there. Four rules are possible,
and each is new design:

1. By channel: the message names a channel, and the channel belongs to one
   controller. Most messages name no channel today.
2. By destination: the address book says which controller reaches a station.
3. By sequence: try the VPN controller, then the radio controller. The
   forwarding rules try addresses in this way, but not controllers.
4. By link: send on the controller that has a link to the destination.

In each case the core, not ALE, decides between the VPN and the radio. Skuld's
two pr1 points apply: radio silence for the two controllers, and one message on
one link for each controller.

Conclusion of the examination: Way B keeps the key code safe, but it makes the
core do a task that it does not do today. It is the largest work of all the ways
in this plan.

### The rethink: one radio, and the VPN is one of its frequencies

The need for two radios came from one thought: the VPN is a second radio. A
different thought removes it: the VPN is a second frequency of the one radio.

How it works: the station has one radio unit. The controller sends the unit a
tune command and a transmission, and gets the receive audio from the unit. This
is how the controller works with Har's radio head today
(`tools/radio_head.py`). The unit does this:

- tune to an HF frequency: it sets the transceiver, as today;
- tune to the VPN frequency: it selects the VPN and does not touch the
  transceiver;
- a transmission: it goes to the transceiver with the key, or to the VPN with no
  key, as the last tune selected;
- the receive audio: from the transceiver or from the VPN, as the last tune
  selected.

What this gives:

- One controller, one radio, one core link. No work for two radios. The rule
  "the controller keys one radio" stays true.
- The core does not change. The forwarding rules do not change.
- ALE selects the VPN channel as it selects each channel, and ALE goes to a
  radio channel when the VPN gives no answer. This is the first model of Alex:
  "it must start at as an ALE channel", "any mode coudl operate on it".
- The switch between the transceiver and the VPN is in one place, the unit,
  below the controller. On Har that is where the transmitter is keyed today:
  "only the Pi writes to the radio".
- The VPN frequency can be a plain frequency that the service table permits. If
  the unit has an error and sends it to the transceiver, the result is a
  transmission on a permitted frequency.

What it costs:

- The station is on one channel at a time. While it is on an HF channel it does
  not hear the VPN, and the reverse. A caller must make a scanning call, as for
  a station that scans. A call can take up to 50 seconds to start.
- The HF radio and the VPN cannot work at the same moment.
- It fits a station with a radio head, as Har. Gangleri keys through the key
  program on the station computer, with CAT from the controller. There the
  switch is a change to the key program and the CAT driver, in the key path.
- Not examined: the unit's permitted frequency list, its dummy load proof and
  its meters with a VPN frequency.

### The three ways now

| Point | Way A: one controller, two main radios | Way B: two controllers (ruled) | Way C: one radio, the VPN is a frequency |
|---|---|---|---|
| Work for two radios | Large, in the controller | Large, in the core | None |
| The key code | Changes | Does not change | Changes only in the radio unit |
| The core | No change | A second link and a selection rule | No change |
| ALE goes from the VPN to radio | Yes | No | Yes |
| HF and VPN at the same moment | Receive yes, send no | Yes | No |
| Hears a call on the VPN while on HF | Yes | Yes | No, only when the scan is on the VPN channel |
| Fits Har | Yes | Yes | Yes, directly |
| Fits Gangleri | Yes | Yes | Only with a change to its key path |

Way B is Alex's ruling. Way C is the writer's rethink. Alex has not ruled on it.

## Alex: the one radio is a primitive with several paths

Question in the dialog: "After the rethink, which way is the base of the plan?"
Alex, 2027-01-02: "or... so the one radio is really a primitive that has several
'tx/rx' paths one for each frequency".

The reading of the writer (Alex has not confirmed it):

- The controller has one radio. That radio is a primitive: a simple part with a
  fixed, small interface.
- The interface is three things: a tune command with a frequency, a transmission
  to send, and a stream of receive audio. The controller uses these three with
  Har's radio head today.
- Behind the interface there are several paths. Each path transmits and
  receives. A table gives the path for each frequency.
- A path can be a transceiver, the VPN, or a second transceiver.
- A tune command selects the path. One path is active at a time.

This is Way C in a general form. The VPN is not a special case. It is one path,
and an HF transceiver is one path.

What it adds to Way C:

- A second transceiver is only one more path. So "two tx/rx" is possible with no
  work for two radios in the controller, if the two do not work at the same
  moment.
- The items that belong to one transmitter go with its path: the key, the proof
  of the dummy load, the antenna tuner, the meters and the frequency limits.
- A new kind of link later (a different network, a second VPN) is a new path and
  a line in the table. The controller and the core do not change.

What stays true from Way C:

- One path is active at a time. The station does not hear the VPN while it is on
  an HF frequency.
- The controller, ALE, the 5066 node, the core and the forwarding rules do not
  change. ALE selects a channel, and the channel gives the frequency, and the
  frequency gives the path.

Where the primitive can be (not decided):

1. Below the controller, as the radio unit. The controller has this radio kind
   today for Har. Each station then has such a unit, also Gangleri.
2. In the controller, as one layer under "the main radio". The CAT connection,
   the key owner and the audio source then come from the active path. This
   changes the controller, but it does not make two main radios.

## How the radio is written now, and what the change costs

Alex, 2027-01-02, in the dialog: "how is it wqritten now and what woudl that
change cost", and "where is it now?". Read at mARScom-station main 8a2b7cd.
Nothing was built or run. The cost is given as places in the code, not as time.

### Where the radio is now

The radio is not in one place. Its three functions are in three places.

1. Tune. This is one object, `self.cat`, made in one place
   (`gale_rx.py:3678-3694`). It is a CAT driver for a transceiver on a serial
   port (`radio_drivers.py`, class `Driver`), or the driver of a radio head
   (`radio_head.py`, class `DrawsUnit`). The two have the same `tune` and
   `read`. The controller calls `tune` in one place. So this part is a primitive
   already.
2. Transmit. This is two separate families of code in the controller.
   - A station with the key program: the controller sends an order to gale-key
     on its socket (`gale_rx.py:4326`). gale-key plays the audio on the sound
     card and keys the PTT line.
   - A station with a radio head: about 30 functions with the name `unit_...`
     (`gale_rx.py:5588-6411`, `:7863-7961`). They do the gates, the dummy load
     proof, the ALE frames and the 5066 transmissions for the unit.
   - The controller decides between the two once for the station: `self.unit()`
     (`gale_rx.py:4610`). 28 functions in `gale_rx.py` and 7 places in
     `ale_ctl.py` ask it.
3. Receive. This is one setting, `audio-source`, and one recorder. For a radio
   head the stream comes from the unit's settings (`gale_rx.py:5698`).

So the answer to "where is it now": the tune part is in the driver object. The
transmit part is spread through the controller in two families. The receive part
is a setting.

### What the change costs, for three places

Place 1: below the controller, as a radio unit.

- The controller does not change, if the unit has the same commands as Har's
  radio head: a tune command, a send command, a receive stream.
- The work is in the unit's helper programs. They are in a different
  repository (phoenix_nest_mars, `stations/draws-pi`). It was not read.
- Har gets the VPN path in its unit. Gangleri must become a station with a
  unit. Then Gangleri does not use gale-key, which is the path that pr1 tests
  tonight.

Place 2: in the controller.

- Tune: small. One object, one call.
- Transmit: large. The decision `self.unit()` is for the station. It must be for
  the active path. Each of the 35 places must be examined, and gale-key knows
  one radio. This is the code that keys a transmitter.
- Receive: the recorder and the ALE program read one stream. The source must
  change with the tune.

Place 3: at the hardware edge, below the key program and CAT.

- A small program is between the station and the hardware. It gives the station
  one CAT port, one sound card and one PTT line. It sends each of them to the
  transceiver or to the VPN, as the last frequency selected.
- The controller, gale-key and the unit code do not change. It is the same for
  Gangleri and for Har.
- The cost is a new part in the PTT line and the CAT line of a real
  transmitter. It is small, but it is safety work. It must read the frequency
  from the CAT commands of each radio family (the controller has six).
- The test stand has parts of this kind as test fakes: a false radio on a CAT
  port and a false audio player (`tests/rt_stand.py`).

| Point | Place 1: radio unit | Place 2: in the controller | Place 3: hardware edge |
|---|---|---|---|
| Change to the controller | None | Large, in the key path | None |
| Change to gale-key | Not used | Yes | None |
| New part | Unit helpers | None | A switch for CAT, audio and PTT |
| Fits Har | Yes | Yes | Yes |
| Fits Gangleri | Only as a unit station | Yes | Yes |
| Where the safety work is | The unit | The controller | The switch |

## Alex: this is too much for what the idea started as

Question in the dialog: "Which place for it goes in the plan?" Alex, 2027-01-02:
"Place 2 sound like the mose surgical place to place this but still... this is
way to much for what the idea started as".

So Place 2 (in the controller) is his preference between the three places, and
it is not a decision to do the work.

Where the size came from (the writer's reading, not ruled on):

- The idea at the start was small: the VPN is a radio with one plain frequency,
  and nothing above the radio changes.
- The size came from one added need: one station that has an HF radio and the
  VPN. Way A, Way B, Way C and the three places are all answers to that one
  need.
- Without that need, the idea is: a station whose one radio is the VPN. It
  needs the VPN with TAP, the VPN host, and the VPN radio kind in the
  controller. It needs no work for two radios and no change to the core.
- Not examined: how large the VPN radio kind is by itself. The gaps in "The
  seven points, examined" and "Gaps that the seven points did not name" apply
  to it.

## The cost in numbers (estimates, not measured)

- About 770 kbit/s during a transmission. A short message is about 1 MB to
  2 MB of audio. Its content is about 1 kB.
- A message takes as long as on the air.
- A lost UDP packet is a short gap in the audio. ARQ repairs that. A message
  without ARQ can fail, as on a radio with a bad signal.

## Risks

- The VPN radio is in the controller, near the code that keys a transmitter. An
  error in the radio selection can key a real radio on the VPN frequency, or
  send a radio transmission to the VPN.
- With no addresses, the VPN proves only that a station is a member. A member
  can send with the call of a different member, as on a radio channel.
- The VPN has one server. If it stops, the VPN channel stops. Radio stays.
- A message that arrives on the VPN can go out on an amateur band at the far
  gateway. The third-party rules apply there.
- On a connection that is paid for by data, the audio is a large cost.

## Open for Alex

- The second part of ruling 13.
- How the core selects the VPN controller first and the radio controller second.
- Point 4: a VPN frequency in HF, or a value outside HF that the tables permit.
- Point 5: multicast on the VPN in place of broadcast.
- If mARScom-modem can be read, for the reader of the stream.

## Limits of this plan

- It comes from a read of the main branches on 2027-01-02: contracts 9d9e52e
  (checked again at 52d1a38; GitHub main d13e04c differs from that only in
  `v1/harness.md` and `v1/key-list.md`), network 38513ec, apps 6b40175, station
  8a2b7cd, link 91a129c. The pr1 repairs change network, link, station and
  apps. Read the new main before work starts.
- Nothing was built or run. The statements on VPN types are from general
  knowledge and were not tested.
