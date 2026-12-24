# Off-line decoder contract

The off-line decoder decodes a recording after the recording is complete. It does not decode a live signal. This contract is for the `gale-recorded-decode` worker on the compute server.

Source: mARScom-station, commit 16ee8b5c4f, `tools/recorded_decode.py`. The worker also uses `tools/gale_rx.py` and `tools/rx_events.py`.

The cluster has no role in the off-line decoder. Alex ruled that the cluster decode path is a wrong path. greybeard-pi-cluster removed it (main 7b9a1b8, ENGINEERING_LOG.md, 2026-12-24).

## Start

* A user timer on the compute server, `gale-recorded-decode@STORE.timer`, starts the worker 3 minutes after boot. It starts the worker again 2 minutes after each run stops.
* `~/recorded-decode/stores.list` gives one `STORE RADIODIR` pair on each line.
* The worker runs only when the station data store is mounted at `/mnt/greybeard-store/STORE`. If the store is not mounted, the worker does nothing.
* Only one worker runs on each station data store. Workers on different station data stores can run at the same time (Alex, 2026-12-11).

## Input

* Recordings: `RADIODIR/rec/YYYY-MM-DD/NAME.flac`. `NAME` starts with a letter or a digit. It contains only letters, digits, `.`, `_` and `-`.
* Sidecar: `NAME.json`, next to the recording. The station writes it.
* The worker decodes a recording only if the sidecar has `closed` set to `true` and `decode_pending` set to the SHA-256 of the recording. Refer to the [sidecar schema](recording-sidecar.schema.json).
* Live events: `modem-rx/`, next to `RADIODIR`. The worker compares the recording with these live decodes.

The worker refuses a recording in these conditions:

* The SHA-256 of the file does not agree with `decode_pending`.
* The file changes during the decode.
* The recording or the sidecar is a symbolic link.
* The file is on a different file system from the station data store.

## Decode

* The worker copies the recording into a private scratch folder on the compute server (mode 0700). The scratch folder must not be in `/tmp`, `/var/tmp` or `/dev/shm`.
* It uses the binaries `m110a_rx`, `m110d_rx`, `appc_rx` and `ale-rx`.
* It uses the profile `wide-110a-wid10-v2`. It tries the frequency offsets 0, then ±25 Hz to ±200 Hz in steps of 25 Hz.
* It decodes a 110A message for a maximum of 300 s. This is the default `m110a-max-message-s` of `tools/gale_rx.py`. The worker does not change it.
* Before it opens the queue, it tests the decoders on one second of silence.
* One decode can run for a maximum of one hour.

## Output

The worker writes into `RADIODIR/captures/`, on the same station data store:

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

## Cancelled

Alex cancelled the newer system (`tools/bigbrain.py` and `verification/bigbrain_queue.py` of mARScom-station), because it was not built to interface with the appliance (greybeard-pi-cluster ENGINEERING_LOG.md, 2026-12-24). This worker is the off-line decoder.
