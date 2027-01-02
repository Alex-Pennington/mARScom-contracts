# Plan: a VPN channel between mARScom gateway stations

Written 2027-01-02. This is a plan for Alex to read. Nothing in it is approved
for building. The research and its code references are in
`2027-01-02-ip-backhaul-layers-and-routing.md`, in this directory.

## Goal

Gateway stations exchange messages on the internet, as the last link in the
chain. The system uses that link as it uses a radio channel.

## Alex's rulings (2027-01-02, his words)

1. "it must start at as an ALE channel"
2. "i agree with te model minus the actual audio demod": all stations use one
   channel as an ALE channel, and the channel carries bytes, not audio.
3. "VPN TAP or TUN no addresses use udp", then "ok lets stick with vpn upd
   broadcast"
4. "give vpn a freqwuency and a 'radio'"
5. "plan on using a frequency like an ipaddress or somehting the like."
6. "this wuld be another vpn"
7. "use a vpn with tap in the plan"

## The design

- A VPN with TAP connects the gateway stations. It is a VPN of its own. It is
  not the estate's VPN.
- On that VPN, a station sends a UDP broadcast. All the stations receive it. A
  station uses no IP address for a different station.
- The channel table of a service has one row for the VPN channel. Its frequency
  field holds a value like an IP address. No real radio can accept that value.
- The radio table has one entry for the VPN. It is the 'radio' of the VPN
  channel.
- A station calls a different station on the VPN channel by its ALE address.
  ALE makes the link with no tones. The ALE frames go as bytes in UDP.
- The message then goes on the link through the 5066 node, as bytes in UDP.
- If a call on the VPN channel gets no answer, ALE goes to a radio channel.

## What does not change

- The messaging core and its one link to the station controller.
- The forwarding rules. The other gateway is an ALE address.
- The service check. The VPN channel belongs to one service.
- The modems, the radios and the keying of a real transmitter.

## The work, by part

Each item names the part that assumes a radio today. The research file gives the
file and the line.

1. The VPN (new, no repository yet)
   - A VPN with TAP, with a server that all the gateway stations can reach.
   - A test that one UDP broadcast from one station reaches all the others.
2. The channel table and the service tables (mARScom-station)
   - Permit a frequency value outside HF for the VPN row.
   - Permit a transmission on that value in the service table.
   - Keep the VPN row out of the tuner, the radio head's frequency list and the
     scan plan of a real receiver.
3. The VPN 'radio' (mARScom-station)
   - A third kind of radio entry. It accepts a tune to the VPN value and reports
     the same value. It keys nothing.
   - The controller selects it for the VPN row only, by the frequency range.
4. The ALE link with no tones (mARScom-link, mARScom-station)
   - A link program that uses the ALE protocol code with bytes in UDP in place
     of audio. It has the same control commands as the 2G link program.
   - A flag in the channel row that permits this link kind on the row.
   - A quality value for the VPN channel, so that ALE selects it first.
5. The traffic path (mARScom-station)
   - The controller selects the path for 5066 frames by the channel of the ALE
     link: the radio, or UDP broadcast on the VPN.
   - A path for a message that does not use ARQ.
6. The contracts (mARScom-contracts)
   - The controller operations and the layer lists change with items 2 to 5.
   - The operator API changes only if the operator must see the VPN channel in
     a new field.

## Sequence

1. The VPN and the broadcast test. It needs no change to mARScom.
2. Two stations on the test stand with the VPN channel, no real radio.
3. The guards against a real transmitter, with tests that try to key a radio
   through the VPN channel and must fail.
4. Three stations, then a message that is forwarded from a radio channel to the
   VPN channel.
5. Two real gateway stations.

## Alex's decisions (2027-01-02, from the question dialog)

1. Services. Question: does the rule "no route between services, ever" permit
   the VPN channel as a channel of one service? Answer: "Yes, one channel per
   service".
2. Radio silence. Question: must EMCON also stop a send on the VPN channel?
   Answer: "Yes, it stops VPN sends". The code does this today.
3. Which stations can be on the channel. Answer: "this is not a distinction
   that the softweare makes, thats in the setup fiels and config, and needs to
   stay that way". So the software has no rule for gateway or user station.
   Membership is only setup and configuration.
4. Guards between the VPN channel and a real radio. The dialog gave "Two
   guards" as its first option and "One guard" as its second. Answer: "2 it
   could even start with VPN10.10.10.10:255.255.255.254 etc". Then, in the
   chat: "option 2, one guard". So there is one guard: the value in the
   frequency field. An earlier version of this file read the "2" as two guards.
   That was an error of the writer.

What the answer suggests (mine, not ruled on): the value in the frequency field
of the VPN row is text that starts with `VPN`, then an address and a mask. Text
that starts with `VPN` is not a number of Hz. Code for a real radio cannot read
it as a frequency. So this one value keeps the VPN channel apart from a real
radio, and it does not depend on the range in a radio table. The frequency
field is a whole number of Hz in each format today. A text value is a change to
the channel table format, to the core's copy of the plan, and to each place that
reads the field.

## The VPN operator and its server

Question: who operates the VPN, and which host has its server? Alex,
2027-01-02: "its set in the setup files.  but i wil". The message stopped
there. So the software has no rule for this. The VPN server and its address are
values in the setup files, as the membership is. The second part of his answer
is not known.

## Risks

- The work is in the code that keys the transmitter. An error there can key a
  radio without a grant.
- With no addresses, the VPN proves only that a station is a member. A member
  can send with the ALE address of a different member.
- The VPN has one server. If it stops, the VPN channel stops. Radio stays.
- If the VPN value is a number, a value that starts with 10 as an IP address is
  168 MHz to 185 MHz as a frequency, and a radio with VHF can accept it. A text
  value that starts with `VPN` does not have this risk.
- A message that arrives on the VPN can go out on an amateur band at the far
  gateway. The third-party rules apply there.
- The station records must not show a radio frequency for a send on the VPN.

## Limits of this plan

- It comes from a read of the main branches on 2027-01-02: contracts 9d9e52e
  (checked again at 52d1a38; GitHub main d13e04c differs from that only in
  `v1/harness.md` and `v1/key-list.md`), network 38513ec, apps 6b40175, station
  8a2b7cd, link 91a129c. The pr1 repairs
  change network, link and station. Read the new main before work starts.
- Not read: how a station answers a call, how the scanner treats a row that no
  radio scans, and the path of a message without ARQ.
- Nothing was built or run. The statements on VPN types are from general
  knowledge and were not tested.
