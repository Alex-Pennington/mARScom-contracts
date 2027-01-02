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

## How a reader knows them without the words (draft)

Read at web `77b5cc5`, index `6ea985d` and contracts `2ca3433`, the set of 2 January 2027 (mARScom-harness#51).

- The heard heading of MSG-VIEW is the first line of the reception block, drawn with the words of `view-heard-head`
  inside the one text of `view-pane`, on its `PROPS` tab (`src/screens/msg/rows.ts:299-314`,
  `src/screens/msg/View.tsx:356-359`, `:482`). `view-pane` carries `data-text-id="core"` for all its text
  (`View.tsx:482`). No promised tag, attribute or text id shows that the block is there, so today a reader knows it
  only by its words. The page would need an element of its own for the heading with `data-text-id="view-heard-head"`,
  or an attribute on `view-pane` that says the block is shown.
- `rxlog-mark` holds only the mark of its row: the words of `check.mark-whole` when the result is `real`,
  `check.mark-wrong` for `content wrong`, `check.mark-part` or `check.mark-other` for an unchecked row, and nothing
  else (`src/screens/rxlog/RxLog.tsx:235`, `src/screens/check.ts:183-191`). The cell carries no other attribute, so
  today a reader knows the mark only by its words. The page would need a `data-text-id` on `rxlog-mark` that names
  the mark's entry.
- COMPOSE asks its send question with the words of `send-question`, for a message and for a voice clip
  (`src/screens/Compose.tsx:580`, `:644`, `src/screens/msg/text.ts:7`). `ask-keywritten.question` and
  `resends-acts.send-question` have the same English words (`lang/en/new/msg.json:41`, `:339`,
  `lang/en/new/bbs.json:662`). So whether `confirm-question` names `send-question` depends on what the page drew
  before (see "Attributes a reader relies on"). Of the lines of the question, only `compose-ask-payload-mode` is a
  promised text id, and it is there only for a payload mode (`Compose.tsx:577`). No promised way shows the question
  today. The page would need `confirm-question` to carry the id of the entry the screen asked, not one found from
  its words.

## Attributes a reader relies on (draft)

Read at web `77b5cc5` (mARScom-harness#51).

- `view-pane` carries `data-tab`, the tab it shows: `TEXT`, `DECODED`, `EVENTS` or `PROPS`, in that order
  (`src/screens/msg/keys.ts:93`, `src/screens/msg/View.tsx:343`, `:482`). `msg-view.nextTab` shows the next tab, and
  after `PROPS` it shows `TEXT` (`View.tsx:332`). The values are the same in each language.
- `confirm-question` is the element that carries the `data-text-id` of the open question
  (`src/confirm/ConfirmPanel.tsx:122`). The page finds the id from the words: it is the entry that drew those exact
  words, and the attribute is absent when no entry drew them, or when two entries drew the same words in this page
  (`src/sheet.ts:298-308`, `:355-358`). A reader never takes a missing `data-text-id` as any one entry.

## The operator API on the page's port

The page dials `ws://127.0.0.1:4101/ws` for all calls, whatever the address it was loaded from. From candidate 14 on
(web `c92dc82`, mARScom-web#70) it also opens `ws://127.0.0.1:4101/ws?emcon`, a second connection to the same core that
carries only `emcon` on Y; that request goes on the first connection too (`src/core/client.ts`, `URGENT_QUERY`). 4101 is
the core's web port on a station (mARScom-apps `docs/api.md`, `--web-port`; mARScom-station `scripts/install.sh`). A reader checks a reply against [core-api.json](core-api.json) by
the rules of its doc, with a reader of its own. The web's checker is web source and is not published.

## Where a reader finds core-api.json (draft)

Read at index `6ea985d` and contracts `2ca3433` (mARScom-harness#51). In the assembled station tree, core-api.json is
at `apps/gale-web/src/core/core-api.json`, the copy that mARScom-web holds (index `station-files.txt:712`). The
assembly stops unless that copy and the core's `api/core-api.json` are each byte-equal to `v1/core-api.json` here
(index `station-assembly.sh:13`; `check.py:103-106`). The set places no file of this repo's `v1/` in the station tree
except `v1/G.layers.json`, as `tests/layers.json` (index `station-files.txt:423-424`). So a reader that reads no web
file has no copy of core-api.json in the assembled tree today. The set would need a line in the index's
`station-files.txt` that places `v1/core-api.json` in the station tree; mARScom#171 (a draft, not in the set) places
it at `tests/contract/core-api.json`.

## Not in this contract

How long COMPOSE may take to ask its send question after Ctrl+Enter. It is the reader's own limit, not a promise of the
page. The page sets no limit on the question; it waits on the write, 10 s for each unrecognised write poll and 60 s for
queued time (`src/confirm/controller.ts`). mARScom-harness#51 keeps its own number.
