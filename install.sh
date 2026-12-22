#!/bin/sh
set -eu
cd "$(dirname "$0")"
umask 077
command -v npm >/dev/null
node -e 'if (Number(process.versions.node.split(".")[0])<22) process.exit(1)'
mkdir -p .relay
chmod 700 .relay
python3.13 -m venv .relay/venv
.relay/venv/bin/python -m pip install --disable-pip-version-check -r matrix-requirements.txt
(cd photon && npm ci --ignore-scripts --no-audit --no-fund && npm run check)
.relay/venv/bin/python -m unittest discover
if [ ! -f .relay/photon.env ]; then cp photon.env.example .relay/photon.env; fi
echo 'Dependencies ready. Next run .relay/venv/bin/python setup_live.py /absolute/path/to/mautrix-instagram'
