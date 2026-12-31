# Shreya onboarding visual correction

The isolated onboarding rebuild preserves the existing 17-question answer model, saved preferences and all non-onboarding app pages. Chapter 1's placeholder cutscene is removed; after its questions, onboarding proceeds directly to Chapter 2 questions. Later chapter transitions remain unchanged.

Visual acceptance requirements:
- Five distinct, original 1080x1920 portrait environments generated at native resolution.
- No artificial background enlargement, camera zoom or pan.
- Shreya uses one approved pose per question and remains grounded; no looping bob, tilt or floating animation.
- Questions are small, scene-integrated dialogue with no opaque QA card.
- Answer choices are transparent text rows with subtle separators, not rounded app cards.
- Shreya is positioned immediately above the answer area based on its measured height.

The workflow validates image dimensions, file size, image decoding, Java patch anchors and APK integrity before publishing an APK. A successful build is not considered visual sign-off; emulator screenshots must still be inspected.


## Final onboarding hand-off

After the last interpretation chapter, Shreya appears on the sunrise environment with the message “Your journey begins.” and the line “Small steps. Better days. A stronger you.” The dashboard opens only after the user selects “Enter Cadence”. The dedicated bridge patch is applied after all other onboarding/UI patch scripts and before Gradle setup.
