# Cadence 2.0 implementation status

## Shreya companion
- Approved generated Shreya artwork is bundled as an app resource.
- Local Cadence help, first-visit page guidance, speech output and speech recognition are included.
- Conversation history and user-entered memory notes are stored locally on the device and can be cleared independently.

## Cloud and AI services
Google sign-in, Firebase cloud sync, and open-ended online AI conversations are not enabled yet. They require project-specific Firebase configuration, OAuth client registration, backend credentials, privacy disclosures, and production security rules. Do not represent local storage as cloud backup or the built-in help responses as an online AI service.

## Release validation
A successful GitHub Actions build confirms compilation and artifact upload only. Device-level behavior still requires testing on supported Android phones.
