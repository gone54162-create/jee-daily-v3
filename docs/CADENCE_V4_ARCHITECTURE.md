# Cadence — Android Discipline App Architecture (V4)

> Working product name: **Cadence**. This is a new product identity, built from the JDC V3 foundation. The name can be changed before the first public release.

## Product definition

Cadence is a native Android digital-discipline app. Its job is to help a user deliberately control distracting app usage, start protected focus sessions, and understand their consistency. It is not a generic task manager and it must not pretend to have OS-level powers Android does not grant to ordinary apps.

## Product principles

1. **Honest enforcement:** distinguish a restriction that is active from one that is merely configured. Show missing permissions and the exact Settings action required.
2. **User-owned controls:** explain every special access before requesting it; request it only when the related feature is enabled.
3. **Local-first:** core rules and usage history remain on-device. No account or cloud dependency for the first release.
4. **Fail visibly:** if monitoring stops, a permission is revoked, or Android kills a service, surface the degraded state instead of silently claiming protection.
5. **Preserve the V3 foundation:** retain the existing daily tracking and home-screen widget while the new discipline features are introduced.

## Core experience

- **Today:** current focus state, today's app limits, remaining allowance, and a concise daily progress view.
- **Focus:** dedicated destination for the focus dashboard, Pomodoro/timer modes, and a separate Ultra Focus settings screen.
- **Schedule:** dedicated destination to create and manage personal study schedules.
- **Blocks:** dedicated destination for per-app limits, YouTube Shorts controls, and restriction configuration.
- **Insights and Settings:** later dedicated destinations, introduced only when their underlying features are ready.
- **No group-study/social feature in V4 initial scope.**

## Technical architecture

Use a layered, testable Android architecture:

- **Presentation:** native Android Activities/Fragments and ViewModels. UI observes state; it does not implement enforcement logic.
- **Domain:** pure Kotlin/Java policy objects and use cases: `EvaluateUsagePolicy`, `StartFocusSession`, `EndFocusSession`, `GetPermissionHealth`, and `RollOverDailyUsage`.
- **Data:** local repository boundary. Persist rules, daily usage snapshots, focus sessions, and event history. Select Room/DataStore only after confirming the current Gradle/dependency baseline; do not add an unverified dependency blindly.
- **Platform adapters:** `UsageStatsManager` for usage totals; an explicitly enabled `AccessibilityService` only for foreground/UI-aware enforcement that cannot be achieved through usage totals alone; notification channels for visible service state; Android Settings intents for special-access setup.
- **Widget:** keep the existing AppWidgetProvider and shared repository contract. Widget and app must read the same source of truth.

### Main data models

- `AppLimit`: package name, daily allowance in milliseconds, enabled flag, schedule, and action.
- `UsageLedger`: local date, package name, observed foreground duration, and last reconciliation timestamp.
- `FocusSession`: start/end timestamps, selected profile, completion state, and interruption events.
- `RestrictionRule`: rule type, enabled state, schedule, configuration, and enforcement health.
- `PermissionHealth`: usage access, accessibility service, notification permission, and battery/background status.

## Enforcement design and Android limits

- **Daily app limit:** reconcile usage using UsageStatsManager and enforce the configured block when the allowance is exhausted. Usage totals are not perfectly real-time; foreground event monitoring can improve responsiveness but must be treated as a separate capability.
- **YouTube Shorts vs. regular videos:** detecting a specific surface inside another app requires UI-aware observation and is inherently brittle because YouTube can change its interface. This must be prototyped and tested across supported versions before being advertised as reliable.
- **Approved channels:** channel-level allowlisting inside YouTube is not a stable Android platform API. Do not promise a robust channel allowlist until a technically supportable approach is proven.
- **Strict Focus:** the app can make its own controls unavailable during a strict session and continuously enforce configured rules while its required permissions/services are healthy. A normal third-party app cannot make itself impossible to stop, uninstall, or bypass through Android Settings. True kiosk/device-owner controls require managed-device provisioning and are out of scope for a normal personal-device install.
- **Permission setup:** explain why access is needed, deep-link to the relevant Settings page where Android supports it, re-check on return, and display a verified ready/degraded state.
- **Battery optimization:** provide manufacturer-aware guidance where possible; never claim background monitoring is guaranteed on every device.

## Delivery phases

### Phase 0 — source and build baseline
- Extract and inspect the V3 source archive already committed in the repository.
- Verify Gradle, package name, min/target SDK, manifest, current widget, persistence, and existing CI build.
- Establish a reproducible debug APK build before feature work.

### Phase 1 — foundation
- Introduce the new product identity and three-destination navigation shell (Focus, Schedule, Blocks) without deleting V3 tracking/widget functionality. Preserve the existing launcher icon and widget assets.
- Define repository interfaces and local persistence for app limits, focus sessions, and permission state.
- Add a permission-health screen and contextual Settings handoffs.

### Phase 2 — app limits
- Implement per-app daily usage reconciliation and a YouTube daily allowance.
- Add midnight/day-boundary rollover and tests for timezone/date transitions.
- Add transparent enforcement status and recovery when permissions are revoked.

### Phase 3 — focus
- Implement normal and strict focus profiles, scheduled sessions, session history, and clear degraded-state behavior.
- Test lifecycle, reboot, process death, and permission revocation.

### Phase 4 — Shorts and allowlist research
- Prototype UI-aware Shorts detection separately.
- Validate regular-video access remains unaffected.
- Evaluate approved-channel navigation/allowlisting; ship only if it survives real-device tests.

### Phase 5 — quality and release
- Accessibility and permission disclosures, battery behavior, widget parity, migration tests, automated build, and manual device QA.

## Definition of done

A feature is complete only when it has: (1) a clear user-facing state, (2) persisted configuration, (3) permission/revocation handling, (4) unit or instrumentation tests for its policy, (5) real-device verification, and (6) a successful reproducible APK build.
