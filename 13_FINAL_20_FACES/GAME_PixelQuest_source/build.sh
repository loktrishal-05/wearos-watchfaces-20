#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export MSYS_NO_PATHCONV=1
export JAVA_HOME='C:/Program Files/Android/Android Studio/jbr'
export PATH="$JAVA_HOME/bin:$PATH"
python build.py
