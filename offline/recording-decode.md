# Off-line decoder contract

The off-line decoder decodes a recording after the recording is complete. It does not decode a live signal. It replaces the system that had the name "big brain". The name "off-line decoder" identifies two different things. Do not mix them.

* **A. The decode path on the cluster.** This path is built. It decoded only synthetic and simulated signals. It did not decode a real recording.
* **B. The new off-line decoder system.** This system is not built. Only two decisions are made. Refer to the last section.

The source of A is [greybeard-pi-cluster](https://github.com/Alex-Pennington/greybeard-pi-cluster), commit 0467c88, folder `workloads/mars-suite/recording-decode/`. If the README and the code are different, this contract follows the code.

## A. Input: recording-segment/1

One segment has two files. The two files have the same name.

* `NAME.wav`: 48 kHz, 16-bit, mono PCM. The file contains only this audio.
* `NAME.json`: the keys in the table below, and no other keys. Refer to the [schema](recording-segment.schema.json).

| Key | Value |
|---|---|
| `schema` | `recording-segment/1` |
| `receiver` | `serial`, `appc` or `appd` |
| `mode` | The expected mode: 2 to 8 characters, A-Z and 0-9 only (for example `600S`, `3200VL`, `D3S`). Or null |
| `known` | Null, or a list with one or more items. Each item is `{"generator": "conformance", "seed": N, "bytes": N}`. The list has one item for each burst, in the sequence of transmission. `seed` is an integer, 0 or more. `bytes` is an integer, 1 or more |
| `signal_s` | The duration of the signal in seconds. A number, 0 or more and less than 1,000,000 |

The description does not contain a time, a location or a frequency. The `conformance` data is `numpy.random.Generator(PCG64(seed)).bytes(bytes)`. The decoder only records `mode`. Each receiver finds the mode itself. Some serial modes and Appendix C modes have the same name. `receiver` identifies which one it is.

The decoder refuses a description that has a different key, a missing key or an incorrect value. In that condition, the decoder writes no record and exits with code 2.

## A. Output: recording-decode/1

The decoder writes one text file for each segment. Each line is `KEY VALUE`. The file contains no audio. The file contains the received bits. Thus the file is as private as the recording.

1. Head: `format`, `task_id`, `segment`, `input_sha256`, `receiver`, `receiver_sha256`, `modem_commit`, `machine`, `expected_mode`, `signal_s`, `length_s`. Then the known data: `known none`, or one `known N conformance seed S bytes B` line for each burst.
2. For each received burst, `burst N`: `start_s`, `end_s`, `mode`, `eom`, the lines of the receiver after `rx.`, and `bits COUNT HEX`. If there is known data, also `known_burst`, `compared`, `wrong`, `missing` and `extra`. If there is no known data, the line `no error count`.
3. For each `lost N`: a burst that was transmitted but not received. All bits of this burst are missing.
4. For each `unread N`: a signal that the receiver found but did not read as a burst.
5. `total`, then `cpu_s`, then `peak_mib` and its source, then `end`.

The decoder matches the received bursts to the transmitted bursts in sequence. It selects the match that gives the smallest total of wrong, missing and extra bits. It counts each bit by its position from the first bit. Exit code 0 means that the decoder wrote a record. This is true for all decode results. Exit code 2 means that the decoder wrote no record.

## A. Fixed names

Alex ruled that these names do not change. The registry and the receipts use them.

* The folder `workloads/mars-suite/recording-decode/`, with `decode_task.py`, `tools/cut.py` and `tools/pack.py`.
* The demonstration jobs `mars-suite/recording-decode-arm64` and `mars-suite/recording-decode-x86`.
* The packed jobs `mars-suite/recording-segments-{arm64,x86}-N`. N is 1 to 99. The tasks are `seg/000001` and higher.

The modem commit in the record is the current value. It is not a fixed value. It changes with each bundle.

## A. Flow

A person does each step manually.

1. Use `cut.py` to cut a recording into segments.
2. Use `pack.py` to put segments and the decoder bundle into jobs. `pack.py` shows the commands.
3. The cluster agent registers, stages and queues the jobs.
4. The records go into the `results/` folder of the job on the controller.

No program finds recordings automatically. No program writes a result next to a recording. Do not put a recording into a public bundle, into CI or into Git.

## B. Not built and not decided

Decided:

* B is the modified `tools/bigbrain.py` and `verification/bigbrain_queue.py` of mARScom-station.
* B is private and local. It keeps its data and its reports in a work folder on the local NAS. Its recordings, results and reports do not go to GitHub.
* The public node map does not show the off-line decoder until B is built and its contract is complete (Alex, 2026-12-24).

Not decided:

* The input of B. The BIGBRAIN v3 manifest can stay, change or become segments.
* The output of B.
* Which program finds the closed recordings.
* Which program queues them.
* If B writes a result next to the recording.

The flow of A is not the design of B.
