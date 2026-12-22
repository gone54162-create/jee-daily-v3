#!/usr/bin/env bash
set -euo pipefail

OUT="${1:-/tmp/cadence-emulator-preview}"
PACKAGE="com.jeedaily.v3"
mkdir -p "$OUT"

adb wait-for-device
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = "1"
adb install -r app/build/outputs/apk/debug/app-debug.apk
adb shell monkey -p "$PACKAGE" 1
sleep 12
adb shell pidof "$PACKAGE"
adb shell screencap -p /sdcard/cadence-home.png
adb pull /sdcard/cadence-home.png "$OUT/cadence-home.png"
test -s "$OUT/cadence-home.png"

# Exercise personalised story scenes. Keep the loop in a host-side script:
# android-emulator-runner executes each line of its inline script independently.
PREFS='<?xml version="1.0" encoding="utf-8" standalone="yes" ?><map><int name="step" value="%s" /><string name="goal_path">JEE</string><string name="phone_time">4–6 hours</string><string name="distraction">Short videos</string><string name="challenge">I struggle to concentrate</string><string name="routine">Good days and bad days</string><string name="study_goal">3–4 hours</string><string name="subject_focus">Physics</string><string name="resources">Coaching / classes</string></map>'

for scene in 9 10 11; do
  adb shell am force-stop "$PACKAGE"
  printf "$PREFS" "$scene" | adb shell run-as "$PACKAGE" sh -c 'cat > shared_prefs/cadence_shreya.xml'
  adb shell monkey -p "$PACKAGE" 1
  sleep 1
  adb shell screencap -p "/sdcard/cadence-scene-$scene-transition.png"
  adb pull "/sdcard/cadence-scene-$scene-transition.png" "$OUT/scene-$scene-transition.png"
  sleep 4
  adb shell screencap -p "/sdcard/cadence-scene-$scene.png"
  adb pull "/sdcard/cadence-scene-$scene.png" "$OUT/scene-$scene.png"
  adb shell uiautomator dump /sdcard/cadence-window.xml >/dev/null
  adb pull /sdcard/cadence-window.xml "$OUT/scene-$scene.xml"
  test -s "$OUT/scene-$scene.png"
  test -s "$OUT/scene-$scene-transition.png"
  test -s "$OUT/scene-$scene.xml"
  case "$scene" in
    9) grep -Fq "Let's put your time in perspective" "$OUT/scene-$scene.xml" ;;
    10) grep -Fq "The distraction has a pattern" "$OUT/scene-$scene.xml" ;;
    11) grep -Fq "Your goal deserves a plan" "$OUT/scene-$scene.xml" ;;
  esac
done

adb logcat -d -t 12000 > "$OUT/logcat.txt"
if grep -A8 -B2 'Process: com.jeedaily.v3' "$OUT/logcat.txt" | grep -q 'FATAL EXCEPTION'; then
  echo "Cadence crashed during onboarding scene capture"
  exit 1
fi

echo "Captured and asserted onboarding scenes 9, 10, and 11."
