#!/usr/bin/env bash
# WVLRP emergency overnight evidence recorder.
# Runs on a temporary GitHub-hosted Linux runner and stores all recorded videos
# in a PRIVATE repository release, never in the public WVLRP repository.
set -euo pipefail

: "${GITHUB_REPOSITORY:?Missing repository}"
: "${GITHUB_SHA:?Missing commit}"
: "${GITHUB_RUN_ID:?Missing run ID}"
: "${GH_TOKEN:?Missing Actions token}"

HLS='https://158-101-120-6.sslip.io/roost/index.m3u8?cookieCheck=1'
TAG="roost-private-20261026-run-${GITHUB_RUN_ID}"
DIR="${RUNNER_TEMP:-/tmp}/roost-private-videos"
mkdir -p "$DIR/uploaded"
export TZ=UTC

echo "Roost capture: private repo ${GITHUB_REPOSITORY}; 20-minute MKV clips; no camera/cloud subscription."
echo "No footage will be committed to git. Video assets stay in a prerelease in this private repository."
command -v ffmpeg >/dev/null
command -v gh >/dev/null

# Verify that the real stream, not just a master playlist, is delivering actual media.
echo "Probing live camera video for 10 seconds..."
ffmpeg -hide_banner -nostdin -loglevel warning -rw_timeout 15000000 \
  -i "$HLS" -map 0:v:0 -map 0:a:0? -t 10 -c copy -y "$DIR/roost-smoke.mkv"
bytes="$(stat -c%s "$DIR/roost-smoke.mkv")"
echo "Initial stream probe: $bytes bytes"
if (( bytes < 30000 )); then
  echo "::error::Roost stream didn't produce sufficient media; recording not verified."
  exit 1
fi

gh release create "$TAG" --repo "$GITHUB_REPOSITORY" \
  --target "$GITHUB_SHA" \
  --title "PRIVATE Roost evidence — 26 Oct 2026 — run ${GITHUB_RUN_ID}" \
  --notes "Private continuous 20-minute evidence clips for WVLRP Roost. Intended overnight recording. UTC filenames; MKV with optional audio. Captures only while live HLS is available. Owner should verify timestamps and completeness. Do not publish, tag publicly, or copy to the public WVLRP repository." \
  --prerelease

gh release upload "$TAG" "$DIR/roost-smoke.mkv" --repo "$GITHUB_REPOSITORY"
mv "$DIR/roost-smoke.mkv" "$DIR/uploaded/roost-smoke.mkv"
echo "CONFIRMED: live camera produced video and 10-second test uploaded to private GitHub release $TAG."

# Upload completed files while FFmpeg is writing the next one.
# The current/newest segment must NEVER be uploaded before FFmpeg closes it.
upload_ready() {
  local active="$1" all f size
  mapfile -t all < <(find "$DIR" -maxdepth 1 -type f -name 'roost_UTC_*.mkv' -printf '%T@ %p\n' | sort -nr | cut -d' ' -f2-)
  for f in "${all[@]}"; do
    if [[ "$active" == yes && "$f" == "${all[0]}" ]]; then
      continue
    fi
    size="$(stat -c%s "$f" || echo 0)"
    if (( size < 30000 )); then
      echo "Ignoring unfinished/empty clip: $f"
      continue
    fi
    echo "Uploading completed 20-min recording $(basename "$f") ($size bytes)"
    if timeout 300 gh release upload "$TAG" "$f" --repo "$GITHUB_REPOSITORY"; then
      mv "$f" "$DIR/uploaded/$(basename "$f")"
      echo "SAVED PRIVATE: $(basename "$f")"
    else
      echo "::warning::Upload unsuccessful, will retry: $(basename "$f")"
    fi
  done
}

stop=0
capture_pid=""
cleanup() {
  stop=1
  if [[ -n "$capture_pid" ]]; then kill -INT "$capture_pid" 2>/dev/null || true; fi
}
trap cleanup INT TERM
deadline=$(( $(date +%s) + 18000 ))  # 5-hour maximum, below GitHub job limit
echo "Recording window runs up to $(date -u -d "@$deadline" '+%Y-%m-%d %H:%M:%S UTC')."
while (( $(date +%s) < deadline )) && (( stop == 0 )); do
  remaining=$(( deadline - $(date +%s) ))
  echo "Opening Roost HLS for recording, remaining ${remaining}s."
  # Do not use any direct ONVIF/RTSP credentials. Existing public HLS only.
  ffmpeg -hide_banner -nostdin -loglevel warning -rw_timeout 15000000 \
    -i "$HLS" -t "$remaining" -map 0:v:0 -map 0:a:0? \
    -vf "fps=10,scale=854:480" \
    -c:v libx264 -preset veryfast -b:v 1000k -maxrate 1200k -bufsize 2400k \
    -c:a aac -b:a 48k -ar 32000 -ac 1 \
    -f segment -segment_time 1200 -segment_atclocktime 1 \
    -reset_timestamps 1 -strftime 1 -segment_format matroska \
    "$DIR/roost_UTC_%Y-%m-%d_%H-%M-%S.mkv" &
  capture_pid=$!
  while kill -0 "$capture_pid" 2>/dev/null && (( stop == 0 )); do
    upload_ready yes
    sleep 25
  done
  wait "$capture_pid" || true
  capture_pid=""
  upload_ready no
  if (( stop != 0 )); then break; fi
  if (( $(date +%s) < deadline )); then
    echo "FFmpeg stopped, retrying stream in 10 seconds."
    sleep 10
  fi
done
upload_ready no
echo "Roost private recording window ended. Evidence release: $TAG"
