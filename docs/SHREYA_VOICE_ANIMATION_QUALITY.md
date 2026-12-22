# Shreya voice and animation quality gate

## Priority

Voice acting and character animation are the primary acceptance criteria for the onboarding experience. Questionnaire layout and decorative polish are secondary.

## Automated loop

The `Shreya Voice and Animation Quality Loop` workflow runs on relevant onboarding/voice changes in `v4/**`, or manually through GitHub Actions.

It currently:
- Compiles the onboarding, voice, and motion patch scripts.
- Checks that the expected mood states and animation primitives remain present.
- Checks that the Android client declares and stores the hosted WAV response consistently.
- Checks the hosted voice service health.
- Generates five separate audition lines (welcome, excited, concerned, disappointed, reflective), validates WAV integrity/duration, and uploads them as an audition artifact.

The existing `Build Cadence V4 APK` workflow remains responsible for applying the Android patch chain, compiling the APK, launching it in the Android emulator, and uploading its preview artifact.

## Important limitation

The hosted `en_US-amy-medium` Piper service currently accepts text only. Sending different emotional lines to it does **not** create distinct acting styles. The five files are audition material, not proof of emotional range. A future expressive voice backend must accept an explicit, validated emotion/style parameter and return genuinely differentiated prosody. Do not label the voice expressive until listening tests confirm it.

Static source checks cannot judge the quality of facial animation, gesture timing, lip synchronisation, scene pacing, or acting. Those require reviewing the uploaded audio and emulator recording on a device or by a human reviewer.

## Human review scorecard

Score each item 1–5, with 1 = clearly poor and 5 = convincing:
- Emotional intent is audible without overacting.
- Pauses, emphasis, pitch movement, and pace feel conversational.
- The five emotional deliveries are recognisably different.
- Pronunciation and intelligibility remain clear.
- Facial expression matches the spoken emotion.
- Gestures and body movement feel intentional, not like a looping bob.
- Mouth/face movement is synchronised with speech where applicable.
- Music ducks under dialogue; silence and sound effects are intentional.
- The scene still feels coherent when sound is muted.

A release candidate should average at least 4/5 on the first seven items, with no score below 3. Any mismatch between the voice and Shreya's visible emotion is a fail.

## Protected scope

This quality gate is for Shreya onboarding, her voice service, and character animation only. Do not use it as permission to redesign or modify Focus, Dashboard, blocking, statistics, Schedule, or Settings.
