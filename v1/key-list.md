# Key list of the page v1 (draft)

This is a part of the Screen surface in the [harness contract](harness.md).

The page is the operator page of mARScom-web, in the browser of the station. It holds one list of the keys of the open
screen, in the element `data-testid="key-list"`. The operator does not see the list. It has one entry for each key, and
it includes keys that the screen does not draw.

| Tag | On | Value |
|---|---|---|
| `data-screen-id` | The element | The code of the open screen, such as `MSG-INBOX`, `MAIN` or `guide` |
| `data-key-id` | Each entry | The fixed name of the action, `<table>.<action>`, such as `msg-inbox.gotItQsl` |
| `data-key` | Each entry | The key to press, such as `k`, `K` (with Shift), `F3`, `Shift+F1` or `Ctrl+Enter` |
| `data-key-ready` | Each entry | `true`: a press starts the named action now. `false`: it does not |

- The values are the same in each language. The list holds no words, no message text and no value of the station.
- `data-key` uses the key names of the browser, such as `ArrowDown`. The space bar is one space character.
- The name on a key can change. On `MSG-INBOX`, `Escape` is `msg-inbox.back`. In a field it is `frame.leave-field`, or
  the close action of the panel that holds the field. When a question is open, it is `confirm.cancel`.
- `true` means that the page passes the key to its action. The screen can still refuse the action and say why.
- `false` does not mean that a press does nothing. It can show a reason. When a question is open, most keys answer No
  or type a letter of the word that the question asks for.
- An open question answers to `y` (`confirm.yes`), `n` (`confirm.no`) and `Escape` (`confirm.cancel`). While it waits
  for a typed word, `y` and `n` are `false`, and `Enter` and `Escape` are `true`. `y` is also `false` for a moment after
  the question opens and after the typed word is accepted, and while the link to the core is down. A script event for
  `y` never answers Yes.
- The list changes with the page. Read it again before each press. An empty list means that the keys are not known.
- The list does not follow a key that only one field or list handles, such as `Enter` in a filter field. In the empty
  Ask field of GUIDE, `1` to `9` are `false`, but a press picks an answer.
- The list does not show that the page accepts typed characters. When the PDF of GUIDE has the keyboard, the page gets
  no keys, and the list does not show that. A key that only answers "pick a message first" has no mark.
- The list sends nothing and does not start a transmission.

A device outside the suite can read this list. It copies no key list and no rule from mARScom. How the device reaches
the page is not part of this contract. This repo holds no copy of the keys.

## Names a walk relies on (draft)

Read at web `77b5cc5`, the set of 2 January 2027 (mARScom-harness#51). An entry's `data-key-id` is `<table>.<action>`:
the key table of the page's sheet and the action in it (`src/sheet.ts:382-386`, `src/frame/KeyList.tsx:58`). One key
has one entry; when two actions take the same key, the first one is listed (`src/frame/key-list.ts:146-158`). The
page keeps these names:

| Name | Where it is in the list | Web |
|---|---|---|
| `fkeys.compose`, `fkeys.inbox`, `fkeys.outbox`, `fkeys.routes` | On each screen, in both layers: the frame answers each F-key | `src/screens.ts:142-156`, `:167-171`; `src/frame/key-list.ts:86-88`; `sheets/new/frame.json:44`, `:50`, `:65`, `:85`, `:95` |
| `compose.send` | MSG-COMPOSE: send the message; it asks first | `src/screens/compose/keys.ts:31`; `src/screens/Compose.tsx:750`; `sheets/new/compose.json:21`, `:57` |
| `compose.template` | MSG-COMPOSE: go to the form pick | `src/screens/compose/keys.ts:33`; `Compose.tsx:752`; `sheets/new/compose.json:73` |
| `msg-inbox.read` | MSG-INBOX: open the selected message in MSG-VIEW | `src/screens/msg/keys.ts:39-40`; `src/screens/msg/Inbox.tsx:103`; `sheets/new/msg.json:63`, `:110` |
| `msg-outbox.read` | MSG-OUTBOX: open the selected message in MSG-VIEW | `src/screens/msg/keys.ts:53-54`; `src/screens/msg/Outbox.tsx:122`; `sheets/new/msg.json:183`, `:215` |
| `msg-view.nextTab` | MSG-VIEW: show the next tab ([screen.md](screen.md), `data-tab`) | `src/screens/msg/keys.ts:45-49`; `src/screens/msg/View.tsx:332`; `sheets/new/msg.json:342`, `:407` |
| `msg-view.gotItReceipt` | MSG-VIEW: ask to queue a receipt. Absent for a message not verified | `src/screens/msg/keys.ts:45-47`; `View.tsx:317`; `sheets/new/msg.json:402` |
