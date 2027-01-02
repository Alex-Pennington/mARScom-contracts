# Screen surface v1 (draft)

This is a part of the Screen surface in the [harness contract](harness.md), beside the [key list](key-list.md). It says
what the operator page of mARScom-web promises to a reader outside it, so that the reader imports no web source.
Read at web `ff135f8`. Each rule names the web file that holds it today. A change to a rule here is a contract change.

## Tags

The page keeps these `data-testid` names. The page draws more; only these are promised. `<screen>` is the code of a
screen, such as `MSG-INBOX`. `<n>` is a row number from 0.

- `bbs-standing`, `book-ale-link`, `book-ale-pick`, `compose-send-voice-clip`, `confirm`, `confirm-line`,
  `confirm-typed`, `f-payload-mode`, `f-template`, `f-text`, `f-to_station`, `f-tx-to`, `f-voice-clip`,
  `f-voice-profile`, `f-rule-ale`, `f-rule-match`, `f-rule-route`, `ff-to`, `form-gate`, `forms-list`, `frame`,
  `guide-topic-screen`, `help-line`, `inbox`, `rail`, `routes-routing`, `routes-standing`, `rxlog-list`, `rxlog-mark`,
  `screen-id`, `shown`, `st-core`, `st-counts`, `st-emcon`, `st-idle-cpu`, `station`, `status-strip`, `steps`,
  `view-from`, `view-pane`, `view-title`, `view-voice`
- `action-<key>` for an act key on a row, such as `action-a`; `bbs-row-<field>` and `bbs-val-<field>`, such as
  `bbs-row-ack`; `routes-row-<n>`; `radio-audio-<radio>-card`, one for each radio of the radio table
- `screen-<screen>` on the open screen, and `rail-<screen>` on its entry in the rail
- Rows whose name begins `outbox-row-`, `resends-row-` or `book-row-`, and status items whose name begins `st-`

## Values the page shows

- A list row's `data-state` is its `core_state` in lower case, else its `state` in lower case, else empty
  (`src/screens/msg/keys.ts`).
- A service is shown by its `display_name` as given, when that is not empty and differs from the id after both are
  trimmed and put in lower case; else by its id (`src/core/services.ts`).
- A voice clip is sent as a file named `source-clip` plus the suffix of its profile: `.c2` for `codec2-700c`, `.melpe`
  for `melpe-600`, `melpe-1200` and `melpe-2400` (`src/core/voice.ts`; mARScom-apps `apps/voice/docs/gale-voice.md`).

## Outputs with no text tag

These have no `data-text-id` of their own. Until a repair in web gives them one, a reader reads them by their words,
and each such read is an exception in [H.layers.json](H.layers.json):

- The heard heading of MSG-VIEW: the first line of the reception block in `view-pane`.
- The mark in `rxlog-mark`: it has a `data-testid` and no `data-text-id`.
- The send question "Send it?": the same English words under three text ids, so the page records no one id for it.

## The operator API on the page's port

The page reaches the core by WebSocket `/ws` on the core's web port, 4101 on a station (mARScom-apps `docs/api.md`,
`--web-port`; mARScom-station `scripts/install.sh`). A reader checks a reply against [core-api.json](core-api.json) by
the rules of its doc, with a reader of its own. The web's checker is web source and is not published.

## Not in this contract

How long COMPOSE may take to ask its send question after Ctrl+Enter. The page sets no limit on the question. It waits on
the write, 10 s for each unrecognised write poll and 60 s for queued time (`src/confirm/controller.ts`), and no
document sets a send time limit. This stays open in mARScom-harness#51.
