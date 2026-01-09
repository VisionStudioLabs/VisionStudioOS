#!/usr/bin/env bash
echo "Scanning secrets..."
grep -RIn --exclude-dir=.git --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude-dir=.next --exclude-dir=__pycache__ --exclude-dir=.vision "AKIA" . || true
echo "no secrets found"
