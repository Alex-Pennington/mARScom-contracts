# Screen surface v1 (draft)

This is a part of the Screen surface in the [harness contract](harness.md), beside the [key list](key-list.md). It says
what the operator page of mARScom-web promises to a reader outside it, so that the reader imports no web source.
Read at web `ff135f8` (main) and `c92dc82` (candidate 14). Each rule names the web file that holds it today. A change to a rule here is a contract change.

## Tags

The page keeps these `data-testid` names. The page draws more; only these are promised. `<screen>` is the code of a
screen, such as `MSG-INBOX`. `<n>` is a row number from 0.

- `bbs-standing`, `book-ale-link`, `book-ale-pick`, `compose-error`, `compose-send-voice-clip`, `confirm`,
  `confirm-line`, `confirm-question`, `confirm-typed`, `f-payload-mode`, `f-template`, `f-text`, `f-to_station`, `f-tx-to`, `f-voice-clip`,
  `f-voice-profile`, `f-rule-ale`, `f-rule-match`, `f-rule-route`, `ff-to`, `form-gate`, `forms-list`, `frame`,
  `guide-topic-screen`, `help-line`, `inbox`, `layer`, `rail`, `routes-routing`, `routes-standing`, `rxlog-list`, `rxlog-mark`,
  `screen-id`, `shown`, `shown-caption`, `st-core`, `st-counts`, `st-emcon`, `st-idle-cpu`, `station`, `status-strip`, `steps`,
  `view-from`, `view-mark-receipt`, `view-pane`, `view-title`, `view-voice`
- `action-<key>` for an act key on a row, such as `action-a`; `bbs-row-<field>` and `bbs-val-<field>`, such as
  `bbs-row-ack`; `routes-row-<n>`; `radio-audio-<radio>-card`, `radio-audio-<radio>-capture` and `radio-audio-<radio>-playback`, one set for each radio of
  the radio table
- `screen-<screen>` on the open screen, and `rail-<screen>` on its entry in the rail
- Rows whose name begins `outbox-row-`, `resends-row-` or `book-row-`, and status items whose name begins `st-`

## Values the page shows

- A list row's `data-state` is its `core_state` in lower case. When `core_state` is absent or null, it is its `state` in
  lower case, and when that is absent or null too, it is empty. An empty `core_state` gives an empty `data-state`
  (`src/screens/msg/keys.ts`).
- A service is shown by its `display_name` as given, when that is not empty and its lower case differs from the id
  trimmed and put in lower case; else by its id as given. The `display_name` is not trimmed (`src/core/services.ts`).
- A voice clip is sent as a file named `source-clip` plus the suffix of its profile: `.c2` for `codec2-700c`, `.melpe`
  for `melpe-600`, `melpe-1200` and `melpe-2400` (`src/core/voice.ts`; mARScom-apps `apps/voice/docs/gale-voice.md`).

## Text ids

A `data-text-id` names one entry of the page's sheet. The name is the same in each language; only the words change,
and `new` is the one profile (`src/sheet.ts`, `lang/<code>/<profile>/<group>.json`). The page keeps these names. A reader takes an
output's meaning from its name and the entry's slots, not from its words:

- `act.emcon.off.ask`, `bbs-acts.mm-question`, `bbs-acts.remove-question`, `bbs-acts.ron-question`,
  `bbs-acts.ron-refused`, `bbs-acts.rule-ale`, `bbs-acts.save-done`, `bbs-acts.save-question`, `bbs-field.ack.auto`,
  `bbs-field.ack.off`, `bbs-value.off`, `bbs-value.on`, `book-ale-call.ask`, `book-ale-end.ask`, `check.mark-whole`,
  `compose-ask-payload-mode`, `compose-note-queued`, `compose-say-form-loading`, `compose-say-lists-loading`,
  `compose-say-mixed`, `compose-say-not-sent`, `compose-send-voice-clip-named`, `compose-voice-clip-label`,
  `compose-voice-too-big`, `confirm.id-goes`, `confirm.id-none`, `confirm.keys-line`, `confirm.not-keyed-moved`,
  `confirm.station-id`, `confirm.typed-ask`, `confirm.wait-not-confirmed`, `keying.grant`, `keying.none`,
  `layer.operate`, `layer.station`, `mode.ale`, `mode.auto_qsl`, `mode.machine`, `mode.routing`, `out-state`,
  `out-state-delivered`, `out-state-sent`, `receipt-question`, `send-question`, `shown-caption`,
  `shown-caption-title`, `step.granted-in`, `strip.core-up`, `strip.emcon-off`, `strip.emcon-on`, `strip.idle-cpu`,
  `view-heard-head`, `view-title.from`, `view-title.to`, `view-voice-name`, `view-voice-play`,
  `view-voice-play.stop`, `view-voice.no-sound`

## Outputs with no text tag

These have no `data-text-id` of their own. Until a repair in web gives them one, a reader reads them by their words,
and each such read is an exception in [H.layers.json](H.layers.json):

- The heard heading of MSG-VIEW: the first line of the reception block in `view-pane`.
- The mark in `rxlog-mark`: it has a `data-testid` and no `data-text-id`.
- The send question "Send it?": the same English words under three text ids, so the page records no one id for it.

## The operator API on the page's port

The page dials `ws://127.0.0.1:4101/ws` for all calls, whatever the address it was loaded from. From candidate 14 on
(web `c92dc82`, mARScom-web#70) it also opens `ws://127.0.0.1:4101/ws?emcon`, a second connection to the same core that
carries only `emcon` on Y; that request goes on the first connection too (`src/core/client.ts`, `URGENT_QUERY`). 4101 is
the core's web port on a station (mARScom-apps `docs/api.md`, `--web-port`; mARScom-station `scripts/install.sh`). A reader checks a reply against [core-api.json](core-api.json) by
the rules of its doc, with a reader of its own. The web's checker is web source and is not published.

## Not in this contract

How long COMPOSE may take to ask its send question after Ctrl+Enter. It is the reader's own limit, not a promise of the
page. The page sets no limit on the question; it waits on the write, 10 s for each unrecognised write poll and 60 s for
queued time (`src/confirm/controller.ts`). mARScom-harness#51 keeps its own number.
