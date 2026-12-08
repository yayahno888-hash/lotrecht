#!/bin/sh
# Neue Cache-Version in allen Seiten und Modulen: ?v=<zeitstempel>
cd "$(dirname "$0")/.." || exit 1
NV=$(date +%s)
sed -i -E "s/\?v=([0-9]+|V)/?v=$NV/g" ./*.html js/*.js
echo "v=$NV"
