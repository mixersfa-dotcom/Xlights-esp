#!/bin/bash
# iterative rip-up: failed nets move to the front
PCB=$1; PLACED=$2; rm -f /tmp/order.txt; best=999
for i in 1 2 3 4 5 6 7 8; do
  rm -f /tmp/fails.txt /tmp/try.kicad_pcb; /usr/bin/python3 /home/claude/gen/autoroute.py /tmp/try.kicad_pcb /tmp/order.txt $PLACED > /tmp/ar.log 2>&1
  [ -f /tmp/fails.txt ] || { echo "router crashed"; tail -5 /tmp/ar.log; exit 1; }
  f=$(cat /tmp/fails.txt); n=$(echo $f | wc -w)
  echo "iter $i fails=$n : $f"
  if [ $n -lt $best ]; then best=$n; cp /tmp/try.kicad_pcb $PCB; fi
  [ $n -eq 0 ] && break
  { echo $f; for x in $(cat /tmp/order_used.txt); do echo "$f" | grep -qw -- "$x" || echo $x; done; } | tr '\n' ' ' > /tmp/order.txt
done
echo best=$best
