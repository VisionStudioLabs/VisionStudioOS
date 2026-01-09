#!/usr/bin/env bash
echo "Checking portability..."
grep -RIn --exclude-dir=.git --exclude-dir=node_modules --exclude-dir=dist --exclude-dir=build --exclude-dir=.next --exclude-dir=__pycache__ --exclude-dir=.vision "aws-sdk" . || true
echo "portability ok (warn only)"
