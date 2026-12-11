#!/bin/bash
# Render all plates for "She Fell From the Sky". Usage: OUT=<dir> [PW=.. PH=..] ./plates_jk.sh [name ...]
cd "$(dirname "$0")"
OUT=${OUT:-../../01_PROJECTS/short_fell_from_sky/renders/plates}
mkdir -p "$OUT"
JOBS="seatfall:dark:bg:seat_bg seatfall:dark:fg:seat_fg seatfall:lit:bg:seat_lit_bg seatfall:lit:fg:seat_lit_fg
storm:dark:all:storm_dark storm:lit:all:storm_lit plane:dark:all:plane_dark plane:lit:all:plane_lit
cabin:night:bg:cabin_bg cabin:night:fg:cabin_fg cabin:flash:bg:cabin_flash_bg canopy:dawn:all:canopy_dawn
canopy:day:all:canopy_day jungle:bank:bg:jungle_bank_bg jungle:bank:fg:jungle_bank_fg jungle:mid:all:jungle_mid
river:dusk:all:river_dusk station:day:all:station_day"
for j in $JOBS; do
  IFS=: read -r st var layer name <<< "$j"
  if [ $# -gt 0 ] && [[ ! " $* " =~ " $name " ]]; then continue; fi
  if [ -f "$OUT/$name.png" ] && [ -z "$FORCE" ]; then echo "skip $name"; continue; fi
  t0=$(date +%s)
  blender -b -P sets_jk.py -- "$st" "$var" "$layer" "$OUT/$name.png" "$OUT/$name.json" > "$OUT/$name.log" 2>&1
  echo "$name exit=$? $(( $(date +%s) - t0 ))s $(grep -m1 -iE 'error|traceback' "$OUT/$name.log")"
done
