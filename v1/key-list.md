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
