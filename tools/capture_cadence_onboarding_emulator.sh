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

# Run all 17 onboarding steps independently, preserving a real app process per step.
# This host-side script is invoked as one command because emulator-runner executes
# each line of its inline script in a separate shell process.
PREFS='<?xml version="1.0" encoding="utf-8" standalone="yes" ?><map><int name="step" value="%s" /><string name="goal_path">JEE</string><string name="phone_time">4–6 hours</string><string name="distraction">Short videos</string><string name="challenge">I struggle to concentrate</string><string name="routine">Good days and bad days</string><string name="study_goal">3–4 hours</string><string name="subject_focus">Physics</string><string name="resources">Coaching / classes</string><string name="commitment">I will protect my first focused session and begin on time.</string><string name="schedule_choice">Evening · 6–8 PM</string></map>'

for scene in $(seq 0 16); do
  adb shell am force-stop "$PACKAGE"
  adb shell run-as "$PACKAGE" sh -c 'mkdir -p /data/user/0/com.jeedaily.v3/shared_prefs'
  printf "$PREFS" "$scene" | adb shell run-as "$PACKAGE" sh -c 'cat > /data/user/0/com.jeedaily.v3/shared_prefs/cadence_shreya.xml'
  adb shell monkey -p "$PACKAGE" 1
  sleep 2
  adb shell screencap -p "/sdcard/cadence-step-$scene.png"
  adb pull "/sdcard/cadence-step-$scene.png" "$OUT/step-$scene.png"
  adb shell uiautomator dump /sdcard/cadence-step.xml >/dev/null
  adb pull /sdcard/cadence-step.xml "$OUT/step-$scene.xml"
  test -s "$OUT/step-$scene.png"
  test -s "$OUT/step-$scene.xml"
  case "$scene" in
    0) heading="A different kind of study companion" ;;
    1) heading="What brings you to Cadence?" ;;
    2) heading="Let's understand your phone habits" ;;
    3) heading="The biggest pull" ;;
    4) heading="What does it cost you?" ;;
    5) heading="Your current rhythm" ;;
    6) heading="A realistic daily target" ;;
    7) heading="Your preparation style" ;;
    8) heading="Where should your effort go?" ;;
    9) heading="Let's put your time in perspective" ;;
    10) heading="The distraction has a pattern" ;;
    11) heading="Your goal deserves a plan" ;;
    12) heading="A plan that starts where you are" ;;
    13) heading="Make a commitment you can keep" ;;
    14) heading="When should your plan happen?" ;;
    15) heading="Let's connect Cadence to Android" ;;
    16) heading="Your next chapter starts here" ;;
  esac
  grep -Fq "$heading" "$OUT/step-$scene.xml" || { echo "Missing onboarding heading at step $scene: $heading"; exit 1; }
  if [ "$scene" -ge 9 ] && [ "$scene" -le 11 ]; then
    adb shell screenrecord --time-limit 6 "/sdcard/cadence-step-$scene.mp4"
    adb pull "/sdcard/cadence-step-$scene.mp4" "$OUT/step-$scene.mp4"
    test -s "$OUT/step-$scene.mp4"
  fi
done


# Exercise the conditional interview copy and choices for every supported goal family.
BRANCH_PREFS='<?xml version="1.0" encoding="utf-8" standalone="yes" ?><map><int name="step" value="%s" /><string name="goal_path">%s</string><string name="phone_time">4–6 hours</string><string name="distraction">Short videos</string><string name="challenge">I struggle to concentrate</string><string name="routine">Good days and bad days</string><string name="study_goal">3–4 hours</string><string name="subject_focus">%s</string><string name="resources">%s</string><string name="commitment">I will protect my first focused session and begin on time.</string><string name="schedule_choice">Evening · 6–8 PM</string></map>'
for goal in "NEET" "School / board exams" "College / university" "General productivity"; do
  case "$goal" in
    "NEET") subject="Biology"; resources="Coaching / classes" ;;
    "School / board exams") subject="Maths"; resources="School classes" ;;
    "College / university") subject="Projects"; resources="Projects" ;;
    *) subject="Skill learning"; resources="Personal projects" ;;
  esac
  for scene in 1 7 8 11 12; do
    adb shell am force-stop "$PACKAGE"
    adb shell run-as "$PACKAGE" sh -c 'mkdir -p /data/user/0/com.jeedaily.v3/shared_prefs'
    printf "$BRANCH_PREFS" "$scene" "$goal" "$subject" "$resources" | adb shell run-as "$PACKAGE" sh -c 'cat > /data/user/0/com.jeedaily.v3/shared_prefs/cadence_shreya.xml'
    adb shell monkey -p "$PACKAGE" 1
    sleep 2
    safe_goal=$(printf '%s' "$goal" | tr ' /' '__')
    adb shell screencap -p "/sdcard/cadence-branch-${safe_goal}-step-${scene}.png"
    adb pull "/sdcard/cadence-branch-${safe_goal}-step-${scene}.png" "$OUT/branch-${safe_goal}-step-${scene}.png"
    adb shell uiautomator dump /sdcard/cadence-branch.xml >/dev/null
    adb pull /sdcard/cadence-branch.xml "$OUT/branch-${safe_goal}-step-${scene}.xml"
    test -s "$OUT/branch-${safe_goal}-step-${scene}.png"
    test -s "$OUT/branch-${safe_goal}-step-${scene}.xml"
    grep -Fq "YOUR JOURNEY" "$OUT/branch-${safe_goal}-step-${scene}.xml" || { echo "Missing journey progress for $goal step $scene"; exit 1; }
    if [ "$scene" = "7" ]; then
      case "$goal" in
        "NEET"|"School / board exams") grep -Fq "How are you preparing right now?" "$OUT/branch-${safe_goal}-step-${scene}.xml" ;;
        *) grep -Fq "What kind of work do you want to make more consistent?" "$OUT/branch-${safe_goal}-step-${scene}.xml" ;;
      esac || { echo "Wrong conditional preparation question for $goal"; exit 1; }
    fi
  done
done

# Check the most visually dense narrative scene at compact and large viewport sizes.
for viewport in 720x1600 1080x2400; do
  adb shell wm size "$viewport"
  adb shell am force-stop "$PACKAGE"
  adb shell run-as "$PACKAGE" sh -c 'mkdir -p /data/user/0/com.jeedaily.v3/shared_prefs'
  printf "$PREFS" "10" | adb shell run-as "$PACKAGE" sh -c 'cat > /data/user/0/com.jeedaily.v3/shared_prefs/cadence_shreya.xml'
  adb shell monkey -p "$PACKAGE" 1
  sleep 3
  adb shell screencap -p "/sdcard/cadence-viewport-$viewport.png"
  adb pull "/sdcard/cadence-viewport-$viewport.png" "$OUT/viewport-$viewport.png"
  test -s "$OUT/viewport-$viewport.png"
done
adb shell wm size reset

adb logcat -d -t 16000 > "$OUT/logcat.txt"
if grep -A8 -B2 'Process: com.jeedaily.v3' "$OUT/logcat.txt" | grep -q 'FATAL EXCEPTION'; then
  echo "Cadence crashed during onboarding scene capture"
  exit 1
fi

echo "Captured all 17 onboarding steps and motion clips for scenes 9–11."
