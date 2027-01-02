# Plan: the VPN as one more radio for mARScom gateway stations

Written 2027-01-02. Rewritten the same day after Alex made the design simpler.
This is a plan for Alex to read. It is not final. Nothing in it is approved for
building. The research and its code references are in
`2027-01-02-ip-backhaul-layers-and-routing.md`, in this directory. The earlier
versions of this plan are in the history of this file.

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

## To examine before the plan is final

1. Two radios at the same time. The controller has one receive audio setting
   (`audio-card`, `audio-source`). Not read: if it can listen to the HF radio
   and to the VPN radio together, and if the ALE program and the 5066 node can
   run on each.
2. The station's own transmission. On a shared stream a station can hear its
   own audio. Not read: what the receivers do with that.
3. Two stations that transmit at the same moment. Not read: what the RTP reader
   does with two senders.
4. The frequency rules. The channel table accepts only a frequency from 1.5 MHz
   to 30 MHz, and the service table permits a transmission only in its bands.
   Most HF radios have that range. So a way is necessary to make sure that the
   controller selects the VPN radio, and only the VPN radio, for the VPN
   frequency.
5. "UDP broadcast". The audio setting accepts only a multicast group. On a TAP
   VPN, multicast arrives at all the stations as a broadcast does. Alex said
   broadcast. This difference needs his word.
6. The tuner, the list of permitted frequencies on Har's radio head, the scan
   plan and the station records must not take the VPN frequency as a frequency
   on the air.
7. A lower audio rate, to decrease the data.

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
- Items 4 and 5 of "To examine".

## Limits of this plan

- It comes from a read of the main branches on 2027-01-02: contracts 9d9e52e
  (checked again at 52d1a38; GitHub main d13e04c differs from that only in
  `v1/harness.md` and `v1/key-list.md`), network 38513ec, apps 6b40175, station
  8a2b7cd, link 91a129c. The pr1 repairs change network, link, station and
  apps. Read the new main before work starts.
- Nothing was built or run. The statements on VPN types are from general
  knowledge and were not tested.
