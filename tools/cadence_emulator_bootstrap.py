#!/usr/bin/env python3
"""Wait for the Android framework to be genuinely ready, then run Shreya acceptance."""
import subprocess
import sys
import time

def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

def probe(args):
    return subprocess.run(args, text=True, capture_output=True)

run(["adb", "wait-for-device"])
deadline = time.time() + 300
stable = 0
last = {}
while time.time() < deadline:
    checks = {
        "boot": probe(["adb", "shell", "getprop", "sys.boot_completed"]),
        "bootanim": probe(["adb", "shell", "getprop", "init.svc.bootanim"]),
        "packages": probe(["adb", "shell", "pm", "list", "packages"]),
        "android": probe(["adb", "shell", "pm", "path", "android"]),
    }
    last = {k: (v.returncode, v.stdout.strip()[-500:], v.stderr.strip()[-300:]) for k, v in checks.items()}
    package_output = checks["packages"].stdout
    ready = (
        checks["boot"].returncode == 0 and checks["boot"].stdout.strip() == "1"
        and checks["bootanim"].returncode == 0 and checks["bootanim"].stdout.strip() in ("", "stopped")
        and checks["packages"].returncode == 0 and "package:android" in package_output
        and checks["android"].returncode == 0 and "package:" in checks["android"].stdout
    )
    stable = stable + 1 if ready else 0
    # Require several consecutive healthy framework probes, not a single stale property.
    if stable >= 8:
        break
    time.sleep(4)
else:
    subprocess.run(["adb", "devices", "-l"])
    print("ANDROID_FRAMEWORK_NOT_READY", last)
    sys.exit("Android package manager did not remain healthy for eight consecutive probes")

apk = "android-project/app/build/outputs/apk/debug/app-debug.apk"
install_deadline = time.time() + 120
while True:
    result = probe(["adb", "install", "--no-streaming", "-r", apk])
    if result.returncode == 0:
        print(result.stdout)
        break
    print("APK_INSTALL_RETRY", result.stdout[-1000:], result.stderr[-1000:])
    if time.time() >= install_deadline:
        sys.exit("APK installation failed after framework readiness checks")
    time.sleep(8)

run([sys.executable, "tools/cadence_onboarding_acceptance.py"])
