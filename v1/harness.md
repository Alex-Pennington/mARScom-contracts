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
| Screen | Tags `data-testid` and `data-text-id`, the [key list](key-list.md) and the [screen rules](screen.md). Keys go through the walk relay of the screen | PAGE presses and reads |
| Operator API | [core-api.json](core-api.json), loopback TCP 4100 or WebSocket `/ws` on port 4101 ([interfaces.json](interfaces.json), [screen.md](screen.md)) | Commands of class `read` |
| Installer | `scripts/install.sh` of the station repo, run as a program | INSTALL |

Installer options: `--fresh`, `--verify`, `--dry-run`, `--station-files DIR`, `--screen monitor|none`, `--stage N`,
`--to N`, `--sdrplay-run FILE`, `--accept-sdrplay-licence`, `--melpe-source DIR`. It exits 0 for success, 1 for a
failure and 2 for a refusal or an unknown option.

The end of a run can send `emcon` off and `standing_off`, so that no station stays silent or answers calls. No
other harness code sends a command of class `change`. To do an act, a step presses the key that the screen shows.

The tags a reader may use are in [screen.md](screen.md). Publish the walk relay protocol here before a repair needs it.
Until a repair removes it, an import of these or of a key table from the web repo is an exception.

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
