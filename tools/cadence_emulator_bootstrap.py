#!/usr/bin/env python3
"""Reliable single-process Android emulator bootstrap and Shreya acceptance run."""
import subprocess
import sys
import time

def run(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

deadline = time.time() + 180
while time.time() < deadline:
    boot = subprocess.run(["adb", "shell", "getprop", "sys.boot_completed"], text=True, capture_output=True)
    packages = subprocess.run(["adb", "shell", "cmd", "package", "list", "packages"], text=True, capture_output=True)
    if boot.returncode == 0 and boot.stdout.strip() == "1" and packages.returncode == 0:
        break
    time.sleep(3)
else:
    subprocess.run(["adb", "devices", "-l"])
    sys.exit("Android framework/package manager did not become ready within 180 seconds")

apk = "android-project/app/build/outputs/apk/debug/app-debug.apk"
run(["adb", "install", "--no-streaming", "-r", apk])
run([sys.executable, "tools/cadence_onboarding_acceptance.py"])
