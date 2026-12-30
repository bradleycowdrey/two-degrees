#!/usr/bin/env bash
# CI (finish-release.yml): makes sure the latest release has the Android app, TwoDegrees.apk, which
# https://github.com/bradleycowdrey/two-degrees/releases/latest/download/TwoDegrees.apk serves.
#
# android.yml attaches the APK itself when the release already exists. When the Android build finishes
# before the release is published, this attaches it instead: the APK that build kept as an artifact.
# android.yml keeps the artifact before it looks for the release, so one side always sees the other.
#
# Like android.yml, it takes the newest build on main of the release's VERSION: normally the released
# commit's, or a later one if main moved on while Apple had the Mac app. Only an APK signed with the key
# pinned in android/signing-sha256.txt is attached; the artifact is kept before android.yml checks that.
# Needs the whole git history, gh with GH_TOKEN, and the Android build tools.
set -euo pipefail
REPO="$GITHUB_REPOSITORY"
WORK="$(mktemp -d "${RUNNER_TEMP:-${TMPDIR:-/tmp}}/attach-apk.XXXXXX")"

# An upload that broke off leaves an asset that isn't "uploaded"; it doesn't count.
has_apk() {
  [[ "$(gh api "repos/$REPO/releases/tags/$TAG" -q 'any(.assets[]; .name == "TwoDegrees.apk" and .state == "uploaded")')" == true ]]
}

TAG="$(gh api "repos/$REPO/releases/latest" -q .tag_name)"
if has_apk; then echo "$TAG already has TwoDegrees.apk."; exit 0; fi

PIN="$(tr -d '[:space:]:' < android/signing-sha256.txt | tr 'A-F' 'a-f')"
[[ "$PIN" =~ ^[0-9a-f]{64}$ ]] || { echo "::error::No signing key pinned in android/signing-sha256.txt; not attaching an APK."; exit 1; }
APKSIGNER="$(ls -d "$ANDROID_HOME"/build-tools/* | sort -V | tail -1)/apksigner"

# Pushes and builds run by hand only: a pull request from a fork's own "main" also says branch main.
RUNS="$(gh api "repos/$REPO/actions/workflows/android.yml/runs?branch=main&per_page=100" \
  -q '.workflow_runs[] | select(.event == "push" or .event == "workflow_dispatch") | "\(.id) \(.head_sha) \(.status)"')"
BUILDING=""
while read -r RUN SHA STATUS; do
  [[ -n "$RUN" && "$(git show "$SHA:VERSION" 2>/dev/null | tr -d '[:space:]')" == "${TAG#v}" ]] || continue
  ARTIFACT="$(gh api "repos/$REPO/actions/runs/$RUN/artifacts?name=two-degrees-android" \
    -q '[.artifacts[] | select(.expired | not)] | max_by(.created_at) | .id // empty')"
  if [[ -z "$ARTIFACT" ]]; then
    [[ "$STATUS" == completed ]] || BUILDING="$RUN"
    continue
  fi
  gh api "repos/$REPO/actions/artifacts/$ARTIFACT/zip" > "$WORK/artifact.zip"
  unzip -p "$WORK/artifact.zip" apk/release/app-release.apk > "$WORK/TwoDegrees.apk"
  # Every signer must be the pinned key, and the signature itself must verify.
  if ! CERTS="$("$APKSIGNER" verify --print-certs "$WORK/TwoDegrees.apk")"; then
    echo "::warning::The APK from Android run $RUN has no valid signature; not attaching it."; continue
  fi
  SIGNERS="$(sed -n 's/.*certificate SHA-256 digest: //p' <<< "$CERTS" | sort -u)"
  if [[ "$SIGNERS" != "$PIN" ]]; then
    echo "::warning::The APK from Android run $RUN is signed with ${SIGNERS:-an unknown key}, not the pinned key in android/signing-sha256.txt; not attaching it."; continue
  fi
  # android.yml may have attached it in the meantime.
  if has_apk; then echo "$TAG has TwoDegrees.apk now."; exit 0; fi
  if ! gh release upload "$TAG" "$WORK/TwoDegrees.apk" --repo "$REPO" --clobber; then
    has_apk || { echo "::error::Couldn't attach TwoDegrees.apk to $TAG."; exit 1; }
  fi
  echo "::notice::TwoDegrees.apk attached to $TAG, from Android run $RUN ($SHA)"
  exit 0
done <<< "$RUNS"

if [[ -n "$BUILDING" ]]; then
  echo "::notice::Android run $BUILDING is still building; it attaches TwoDegrees.apk to $TAG itself."
else
  echo "::warning::$TAG has no TwoDegrees.apk, and no Android build of it on main can be attached. Run the Android workflow on main."
fi
