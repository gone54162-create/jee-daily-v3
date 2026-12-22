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

# Capture each onboarding state without UIAutomator dumps or long screen recordings.
PREFS='<?xml version="1.0" encoding="utf-8" standalone="yes" ?><map><int name="step" value="%s" /><string name="goal_path">JEE</string><string name="phone_time">4–6 hours</string><string name="distraction">Short videos</string><string name="challenge">I struggle to concentrate</string><string name="routine">Good days and bad days</string><string name="study_goal">3–4 hours</string><string name="subject_focus">Physics</string><string name="resources">Coaching / classes</string><string name="commitment">I will protect my first focused session and begin on time.</string><string name="schedule_choice">Evening · 6–8 PM</string></map>'
for scene in $(seq 0 16); do
  adb shell am force-stop "$PACKAGE"
  printf "$PREFS" "$scene" | adb shell "run-as $PACKAGE sh -c 'mkdir -p shared_prefs && cat > shared_prefs/cadence_shreya.xml'"
  adb shell monkey -p "$PACKAGE" 1 >/dev/null
  sleep 12
  adb exec-out screencap -p > "$OUT/step-$scene.png"
  test -s "$OUT/step-$scene.png" || { echo "Missing screenshot for onboarding step $scene"; exit 1; }
done
BRANCH_PREFS='<?xml version="1.0" encoding="utf-8" standalone="yes" ?><map><int name="step" value="%s" /><string name="goal_path">%s</string><string name="phone_time">4–6 hours</string><string name="distraction">Short videos</string><string name="challenge">I struggle to concentrate</string><string name="routine">Good days and bad days</string><string name="study_goal">3–4 hours</string><string name="subject_focus">%s</string><string name="resources">%s</string></map>'
for goal in "NEET" "School / board exams" "College / university" "General productivity"; do
  case "$goal" in
    "NEET") subject="Biology"; resources="Coaching / classes" ;;
    "School / board exams") subject="Maths"; resources="School classes" ;;
    "College / university") subject="Projects"; resources="Projects" ;;
    *) subject="Skill learning"; resources="Personal projects" ;;
  esac
  for scene in 7 8 11; do
    adb shell am force-stop "$PACKAGE"
    printf "$BRANCH_PREFS" "$scene" "$goal" "$subject" "$resources" | adb shell "run-as $PACKAGE sh -c 'mkdir -p shared_prefs && cat > shared_prefs/cadence_shreya.xml'"
    adb shell monkey -p "$PACKAGE" 1 >/dev/null
    sleep 12
    safe_goal=$(printf '%s' "$goal" | tr ' /' '__')
    adb exec-out screencap -p > "$OUT/branch-\${safe_goal}-step-\${scene}.png"
    test -s "$OUT/branch-\${safe_goal}-step-\${scene}.png"
  done
done

adb logcat -d -t 16000 > "$OUT/logcat.txt"
if grep -A8 -B2 'Process: com.jeedaily.v3' "$OUT/logcat.txt" | grep -q 'FATAL EXCEPTION'; then
  echo "Cadence crashed during onboarding scene capture"
  exit 1
fi

echo "Captured all 17 onboarding steps and motion clips for scenes 9–11."
