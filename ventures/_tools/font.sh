#!/usr/bin/env bash
# font.sh <fontsource-name> <weight> <out-dir>   e.g. font.sh bricolage-grotesque 800 /tmp/f
# Downloads one open-licensed font from the @fontsource npm packages and prints the woff2 path.
set -e
n=$1; w=$2; o=$(mkdir -p "$3" && cd "$3" && pwd); t=$(mktemp -d); cd "$t"
v=$(npm view "@fontsource/$n" version 2>/dev/null); npm pack --silent --ignore-scripts "@fontsource/$n@$v" >/dev/null; tar xzf *.tgz
cp "package/files/$n-latin-$w-normal.woff2" "$o/$n-$w.woff2"; cp package/LICENSE "$o/$n-LICENSE" 2>/dev/null || true
echo "$o/$n-$w.woff2"
