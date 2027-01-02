# YouTube Productive Mode — first pass

This build adds a dedicated Productive Mode page under Blocks, a custom Penrose-inspired master control, four separately persisted surface settings, and a channel allowlist input that stores exact channel IDs or @handles.

The Accessibility Service first-pass guard only blocks a detected YouTube watch page when the visible accessibility text does not contain a saved channel ID or handle. It also applies the Shorts setting when Shorts is detected. YouTube Home, recommendation and comments suppression are settings-only in this pass and are not represented as fully enforced yet. Channel search/URL resolution and device-level YouTube layout validation remain follow-up work.

Focus restrictions continue to be evaluated by the existing app-blocking path.
