#!/usr/bin/env bash
set -euo pipefail

OUT="${1:-/tmp/cadence-emulator-preview}"
PACKAGE="com.jeedaily.v3"
mkdir -p "$OUT"

adb wait-for-device
test "$(adb shell getprop sys.boot_completed | tr -d '\r')" = "1"
adb install -r app/build/outputs/apk/debug/app-debug.apk
# Capture a clean, package-specific runtime trace immediately after first launch.
adb logcat -c
adb shell monkey -p "$PACKAGE" 1
sleep 12
# Dismiss Android 14+ one-time immersive-mode confirmation before any screenshots.
adb shell input tap 925 480 || true
sleep 1
adb logcat -d -v threadtime > "$OUT/logcat-initial-launch.txt"
if grep -q "FATAL EXCEPTION" "$OUT/logcat-initial-launch.txt" && grep -q "Process: $PACKAGE" "$OUT/logcat-initial-launch.txt"; then
  echo "Cadence crashed on its first launch; AndroidRuntime trace follows:"
  grep -A45 -B8 -E "FATAL EXCEPTION|Process: $PACKAGE" "$OUT/logcat-initial-launch.txt" | tail -100
  exit 1
fi
# pidof can return non-zero on a fresh emulator while the Activity is visible.
adb shell pidof "$PACKAGE" || true
adb exec-out screencap -p > "$OUT/cadence-home.png"
test -s "$OUT/cadence-home.png"

# Capture each onboarding state without UIAutomator dumps or long screen recordings.
PREFS='<?xml version="1.0" encoding="utf-8" standalone="yes" ?><map><int name="step" value="%s" /><string name="goal_path">JEE</string><string name="phone_time">4–6 hours</string><string name="distraction">Short videos</string><string name="challenge">I struggle to concentrate</string><string name="routine">Good days and bad days</string><string name="study_goal">3–4 hours</string><string name="subject_focus">Physics</string><string name="resources">Coaching / classes</string><string name="commitment">I will protect my first focused session and begin on time.</string><string name="schedule_choice">Evening · 6–8 PM</string></map>'
for scene in $(seq 0 16); do
  adb shell am force-stop "$PACKAGE"
  printf "$PREFS" "$scene" | adb shell "run-as $PACKAGE sh -c 'mkdir -p shared_prefs && cat > shared_prefs/cadence_shreya.xml'"
  adb logcat -c
  adb shell monkey -p "$PACKAGE" 1 >/dev/null
  sleep 12
  adb logcat -d -v threadtime > "$OUT/logcat-step-$scene.txt"
  if grep -q "FATAL EXCEPTION" "$OUT/logcat-step-$scene.txt" && grep -q "Process: $PACKAGE" "$OUT/logcat-step-$scene.txt"; then
    echo "Cadence crashed at onboarding step $scene; AndroidRuntime trace follows:"
    grep -A45 -B8 -E "FATAL EXCEPTION|Process: $PACKAGE" "$OUT/logcat-step-$scene.txt" | tail -100
    exit 1
  fi
  adb exec-out screencap -p > "$OUT/step-$scene.png" || {
    echo "ADB screenshot failed at onboarding step $scene"
    adb devices -l || true
    exit 1
  }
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
    adb exec-out screencap -p > "$OUT/branch-${safe_goal}-step-${scene}.png"
    test -s "$OUT/branch-${safe_goal}-step-${scene}.png"
  done
done

adb logcat -d -t 16000 > "$OUT/logcat.txt"
if grep -A8 -B2 'Process: com.jeedaily.v3' "$OUT/logcat.txt" | grep -q 'FATAL EXCEPTION'; then
  echo "Cadence crashed during onboarding scene capture"
  exit 1
fi

echo "Captured all 17 onboarding steps and all alternate goal branches."
