#!/bin/sh
# Sampo Factory container entrypoint (T-10519): runs `sampo factory serve` on port 8080 with the state folder on the
# /data volume. It binds loopback, so a published port does not reach the hub; the notice below says so in the container
# log. Arguments given to the container are passed to serve first, then the pinned host, port and data folder follow:
# serve keeps the last value, so they always win.
set -eu
: "${SAMPO_FACTORY_DATA:=/data}"
export SAMPO_FACTORY_DATA
echo "sampo factory: listening on 127.0.0.1:8080 inside the container; a published port does not reach the hub" >&2
exec python3 /opt/sampo/plugin/bin/sampo factory serve "$@" --host 127.0.0.1 --port 8080 --data "$SAMPO_FACTORY_DATA"
