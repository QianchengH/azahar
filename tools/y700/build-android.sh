#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
set -euo pipefail

root="$(cd "$(dirname "$0")/../.." && pwd)"
"$root/src/android/gradlew" -p "$root/src/android" "$@" :app:assembleVanillaRelease
