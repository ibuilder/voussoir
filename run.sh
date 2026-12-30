#!/bin/sh
# Runs a script with Massing on the path. Set MASSING to your clone.
PYTHONPATH="${MASSING:-massing}/services/data/src:." exec python3 "$@"
