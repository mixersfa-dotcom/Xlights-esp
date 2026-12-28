#!/bin/bash
# usage: run.sh <u8g2-Ordner> <Ausgabeordner>
set -e
S=$(cd "$(dirname "$0")" && pwd); U=$(cd "$1" && pwd); mkdir -p "$2"; cd "$2"
[ -f libu8g2.a ] || { mkdir -p o; (cd o; gcc -O1 -ffunction-sections -fdata-sections -c "$U"/csrc/*.c); ar rcs libu8g2.a o/*.o; rm -r o; }
g++ -Wall -Wextra -Wno-missing-field-initializers -O1 -I"$U/csrc" "$S/render.cpp" libu8g2.a -Wl,--gc-sections -o render; ./render
