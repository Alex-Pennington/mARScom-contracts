# Harness contract v1 (draft)

The harness is the repo `mARScom-harness`, one child of the suite beside the others. It holds T6 and its steps.
It touches only the outside of the program. Its `RULES.md` says who can change what. This contract agrees with it.

## Layers

[H.layers.json](H.layers.json) gives each harness file one layer. A layer uses only the layers in its row.

| Layer | What it does | May use |
|---|---|---|
| MENU | Holds the list and order of the steps, the station lock, the run result and the end of the run | STEP, API, ACCESS, INSTALL, RECORD |
| STEP | Proves one thing | PAGE, API, ACCESS, RECORD |
| PAGE | Finds an element by its tag, presses its key and reads a tag | ACCESS |
| API | Reads the operator API | ACCESS |
| ACCESS | Reaches a station by SSH from one address | nothing |
| INSTALL | Runs the installer of the program | API, ACCESS, RECORD |
| RECORD | Writes and judges the results of a run | nothing |
| BENCH | Tests of one program part. They stay with the program and are not T6 steps | the program |

A lower layer holds common code. Only MENU, PAGE, API, ACCESS and RECORD can use a file of their own layer.

## Published interfaces

The harness uses these and no other part of the program.

| Surface | Definition | Use |
|---|---|---|
| Screen | Tags `data-testid` and `data-text-id`, and the [key list](#key-list). Keys go through the walk relay of the screen | PAGE presses and reads |
| Operator API | [core-api.json](core-api.json), loopback TCP 4100 or WebSocket `/ws` ([interfaces.json](interfaces.json)) | Commands of class `read` |
| Installer | `scripts/install.sh` of the station repo, run as a program | INSTALL |

Installer options: `--fresh`, `--verify`, `--dry-run`, `--station-files DIR`, `--screen monitor|none`, `--stage N`,
`--to N`, `--sdrplay-run FILE`, `--accept-sdrplay-licence`, `--melpe-source DIR`. It exits 0 for success, 1 for a
failure and 2 for a refusal or an unknown option.

The end of a run can send `emcon` off and `standing_off`, so that no station stays silent or answers calls. No
other harness code sends a command of class `change`. To do an act, a step presses the key that the screen shows.

The tag list and the walk relay protocol are not yet in this repo. Publish them here before a repair that needs them.
Until then, their import from the web repo is an exception. The page gives the keys in the key list below, and this
repo holds no copy of them. An import of a key table from the web repo stays an exception until a repair removes it.

### Key list

The page holds one list of the keys of the open screen, in the element `data-testid="key-list"`. The operator does not
see it. It has one entry for each key, and it includes keys that the screen does not draw.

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
- An open question answers to `y`, `n` and `Escape`. While it waits for a typed word, `y` and `n` are `false`, and
  `Enter` and `Escape` are `true`. `y` is also `false` for a moment after the question opens and after the typed word
  is accepted, and while the link to the core is down. A script event for `y` never answers Yes.
- The list changes with the page. Read it again before each press. An empty list means that the keys are not known.
- The list does not follow a key that only one field or list handles, such as `Enter` in a filter field. In the empty
  Ask field of GUIDE, `1` to `9` are `false`, but a press picks an answer.
- The list does not show that the page accepts typed characters. When the PDF of GUIDE has the keyboard, the page gets
  no keys, and the list does not show that. A key that only answers "pick a message first" has no mark.
- The list sends nothing and does not start a transmission.

A device outside the suite can read this list. It copies no key list and no rule from mARScom. How the device reaches
the page is not part of this contract.

## Address

The same test runs against a simulated station and a real one. The address is the only input that changes. No
station name, path or host is in the code.

## Exit codes

| Code | Meaning |
|---|---|
| 0 | Pass |
| 1 | Fail |
| 2 | Refused, or NOT RUN, before any change |
| 3 | The result is not known |
| 4 | The step does not apply to this station |
| 5 | Harness fault |

Only 0 is a pass. A step that cannot run is a failure. A run with a step that is not 0 does not exit 0.

## No step may

- Import another step.
- Open a database of the program.
- Import a module of the program, or read its source.
- Read or write a private file of the program.
- Use an internal socket, such as the controller, keyer or scanner socket.
- Start, stop or read a service unit of the program.
- Read the words of one language. It reads tags.
- Send an operator API command of class `change`.

## Check

`python3 check_harness.py ROOT [ROOT ...]` reads the harness files below each ROOT.

- A departure that is not in `allowed_external_includes` fails. A harness file without a layer fails.
- An exception that no longer applies fails. Each repair removes its exception.
- An exception names one file and one target, and gives the reason. Do not add one without the agreement of the owner.

The check reads literal names. It does not see a name that the code builds at run time.
