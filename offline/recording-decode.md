# Off-line decoder contract

The off-line decoder decodes recordings after they are finished. It is not real-time signal processing. It replaces what was called the big brain. The name covers two things. Keep them apart.

* **A. The decode path on the cluster: built.** Run on synthetic and simulated signals only. No real recording has been decoded.
* **B. The new off-line decoder system: not built.** Only two decisions exist (see the end).

Source of A: [greybeard-pi-cluster](https://github.com/Alex-Pennington/greybeard-pi-cluster), commit 0467c88, folder `workloads/mars-suite/recording-decode/`. Where its README and its code differ, this contract follows the code.

## A. Input: recording-segment/1

One segment is two files with the same name.

* `NAME.wav`: 48 kHz, 16-bit, mono PCM. Nothing else in the file.
* `NAME.json`: exactly the keys below. [Schema](recording-segment.schema.json).

| Key | Value |
|---|---|
| `schema` | `recording-segment/1` |
| `receiver` | `serial`, `appc` or `appd` |
| `mode` | expected mode, 2 to 8 characters of A-Z and 0-9 (`600S`, `3200VL`, `D3S`), or null |
| `known` | null, or a non-empty list with one `{"generator": "conformance", "seed": N, "bytes": N}` per burst, in the order sent. `seed` is an integer of 0 or more, `bytes` an integer of 1 or more |
| `signal_s` | seconds of signal, a number from 0 up to but not including 1,000,000 |

Nothing in it says when, where or on which frequency. `conformance` data is `numpy.random.Generator(PCG64(seed)).bytes(bytes)`. `mode` is only recorded: each receiver finds the mode by itself. `receiver` tells a serial mode from an Appendix C mode of the same name.

The decoder refuses a description with other keys, a missing key or a value outside the table. It writes no record then and exits 2.

## A. Output: recording-decode/1

One text file per segment. `KEY VALUE` lines, no audio. It holds the received bits, so it is as private as the recording.

1. Head: `format`, `task_id`, `segment`, `input_sha256`, `receiver`, `receiver_sha256`, `modem_commit`, `machine`, `expected_mode`, `signal_s`, `length_s`, then the known data (`known none` or one `known N conformance seed S bytes B` line per burst).
2. Each `burst N`: `start_s`, `end_s`, `mode`, `eom`, the receiver's own lines behind `rx.`, and `bits COUNT HEX`. With known data also `known_burst`, `compared`, `wrong`, `missing`, `extra`. Without it the line `no error count`.
3. Each `lost N`: a burst sent and not received. All its bits are missing.
4. Each `unread N`: something the receiver detected and did not read as a burst.
5. `total`, then `cpu_s`, `peak_mib` and its source, then `end`.

Received bursts are matched to sent ones in order so that wrong, missing and extra bits are fewest. Counting is by position from the first bit. Exit 0 means a record was written, whatever was decoded. Exit 2 means none.

## A. Fixed names

Alex ruled that these keep their names because the registry and the receipts use them.

* Folder `workloads/mars-suite/recording-decode/`, with `decode_task.py`, `tools/cut.py` and `tools/pack.py`.
* Demonstration jobs `mars-suite/recording-decode-arm64` and `mars-suite/recording-decode-x86`.
* Packed jobs `mars-suite/recording-segments-{arm64,x86}-N`, N from 1 to 99, tasks `seg/000001` onward.

The modem commit in the record is the current value, not a fixed one. It changes with each bundle.

## A. Flow

By hand. A person runs each step.

1. `cut.py` cuts a recording into segments.
2. `pack.py` packs segments and the decoder bundle into jobs and prints the commands.
3. The cluster agent registers, stages and queues the jobs.
4. Records land in the job's `results/` on the controller.

Nothing finds recordings by itself. Nothing writes a result back beside a recording. Never put a recording into a public bundle, CI or Git.

## B. Not built. Not decided

Decided:

* It is the modified `tools/bigbrain.py` and `verification/bigbrain_queue.py` of mARScom-station.
* It stays private and local. Storage and reporting are in a work folder on the local NAS. Its recordings, results and reports do not go to GitHub.
* The public node map shows none of the off-line decoder until B is built and its contract is settled (Alex, 2026-12-24).

Not decided:

* Its input: whether the BIGBRAIN v3 manifest stays, changes or is turned into segments.
* Its output.
* Who finds closed recordings.
* Who queues them.
* Any write-back beside the recording.

Do not read A's flow as B's design.
