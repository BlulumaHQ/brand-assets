#!/usr/bin/env bash
# One-time setup in a cloud workspace. Pinned versions only.
set -e
pip install -q --break-system-packages fonttools==4.60.1 brotli==1.1.0 pillow playwright 2>/dev/null || pip install -q --break-system-packages fonttools brotli pillow playwright
echo ok
