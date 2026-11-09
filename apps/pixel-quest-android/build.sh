#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export MSYS_NO_PATHCONV=1
: "${JAVA_HOME:?Set JAVA_HOME to your JDK directory}"
export PATH="$JAVA_HOME/bin:$PATH"
python build.py
