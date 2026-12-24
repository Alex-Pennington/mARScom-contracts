# Off-line decoder contract: the big brain

The off-line decoder decodes a recording after the recording is complete. It does not decode a live signal. This contract is for the big brain: the `gale-recorded-decode` worker on munin.

Source: mARScom-station, commit 16ee8b5c4f, `tools/recorded_decode.py`. The worker also uses `tools/gale_rx.py` and `tools/rx_events.py`.

The cluster decode path in greybeard-pi-cluster is not the off-line decoder. Alex ruled that it is a wrong path. It is being rolled back.

## Start

* A user timer on munin, `gale-recorded-decode@STORE.timer`, starts the worker 3 minutes after boot. It starts the worker again 2 minutes after each run stops.
* `~/recorded-decode/stores.list` gives one `STORE RADIODIR` pair on each line.
* The worker runs only when the store is mounted at `/mnt/greybeard-store/STORE`. If the store is not mounted, the worker does nothing.
* Only one worker runs on each store. Workers on different stores can run at the same time (Alex, 2026-12-11).

## Input

* Recordings: `RADIODIR/rec/YYYY-MM-DD/NAME.flac`. `NAME` starts with a letter or a digit. It contains only letters, digits, `.`, `_` and `-`.
* Sidecar: `NAME.json`, next to the recording. The station writes it.
* The worker decodes a recording only if the sidecar has `closed` set to `true` and `decode_pending` set to the SHA-256 of the recording. Refer to the [sidecar schema](recording-sidecar.schema.json).
* Live events: `modem-rx/`, next to `RADIODIR`. The worker compares the recording with these live decodes.

The worker refuses a recording in these conditions:

* The SHA-256 of the file does not agree with `decode_pending`.
* The file changes during the decode.
* The recording or the sidecar is a symbolic link.
* The file is on a different file system from the store.

## Decode

* The worker copies the recording into a private scratch folder on munin (mode 0700). The scratch folder must not be in `/tmp`, `/var/tmp` or `/dev/shm`.
* It uses the binaries `m110a_rx`, `m110d_rx`, `appc_rx` and `ale-rx`.
* It uses the profile `wide-110a-wid10-v2`. It tries the frequency offsets 0, then ±25 Hz to ±200 Hz in steps of 25 Hz.
* Before it opens the queue, it tests the decoders on one second of silence.
* One decode can run for a maximum of one hour.

## Output

The worker writes into `RADIODIR/captures/`, on the same store:

* `NAME.modems.json`: the listing. It contains `recording_sha256`, `profile`, the verdicts, `artifacts`, `live_only` and `modem_binary_sha256`.
* `NAME.recorded.results.json`, `NAME.recorded.ale-hard.jsonl` and `NAME.recorded.ale-soft.jsonl`. The worker copies each file and checks its SHA-256. The listing gives the SHA-256 and the size of each file in `artifacts`.

Each verdict has the source `recording`. If a live observation has the same waveform, mode and SHA-256, the verdict also has the source `live`. Live observations with no match go into `live_only`.

* An empty recording gets a listing with no decodes and the note `no audio was written`.
* If a listing exists with the same SHA-256 and the profile `wide-110a-v1` or `wide-110a-wid10-v2`, the worker skips the recording.
* If a different listing exists, the worker does not write. It defers the recording.

## Exit codes

* 0: the worker did all recordings.
* 1: the worker deferred one or more recordings, or it stopped.
* If a decoder binary fails, the worker stops the queue. It tells the operator to deploy the binary again with `scripts/deploy_recorded_decode.sh`.

## Not decided

Alex decided that the new off-line decoder uses the modified `tools/bigbrain.py` and `verification/bigbrain_queue.py` of mARScom-station. It is private and local, on the NAS. It is not built. When it is built, write its contract here.

The public node map does not show the off-line decoder until the new system is built and its contract is complete (Alex, 2026-12-24).
