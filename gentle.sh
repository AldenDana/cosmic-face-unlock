#!/bin/sh
# Runs one command at half a processor core, for laptops that do not cope well with full load.
exec systemd-run --user --quiet --collect --wait --pipe --same-dir -p CPUQuota=50% -p Nice=15 "$@"
