#!/bin/bash
# Sucht einen Startwert mit sauberem DRC: seeds.sh <von> <bis>
cd /home/claude
for s in $(seq $1 $2); do
  SEED=$s VARIANT=V5 OUT=out_V5 gen/build.sh > /tmp/b.log 2>&1 || { echo "$s Abbruch: $(tail -1 /tmp/b.log)"; continue; }
  echo "$s $(grep -E 'best|uncon|dangl|silk|court|clear|short|hole' /tmp/b.log | tr '\n' ' ')"
  if grep -q "Found 0 unconnected" /tmp/b.log && grep -q best=0 /tmp/b.log && ! grep -qE "dangling|clearance|courtyards|silk|short|hole" /tmp/b.log; then echo "OK seed $s"; exit 0; fi
done; exit 1
