# MILESTONE 5 — Android WebView Wrapper and Future Extensions

Read `AGENTS.md` before starting.

## Context

The project is a free, local-network PS5 standby dashboard.

Milestones 0–4 should have established:

- PSN activity retrieval.
- Python backend.
- SQLite session storage.
- Local HTTP API.
- Two-page web dashboard.
- PS5 controls where verified.
- An experimental PS button, if proven reliable.

Inspect the actual repository and previous reports. Do not assume every optional feature succeeded.

The primary development computer is a Mac M1.

The target smartphone is a Huawei P20 Lite or Mate 20 Lite running Android 8/9.

The web dashboard must remain the primary presentation layer.

## Objective A — Android Wrapper

Build a small Android application using WebView to display the existing local web dashboard.

Requirements:

1. Open the dashboard using a configurable local-network HTTP address.
2. Display in landscape orientation.
3. Use immersive full-screen mode.
4. Keep the display awake while the dashboard is open.
5. Support the Android 8/9 target.
6. Handle network disconnection and reconnection.
7. Display a useful Italian error message if the server is unavailable.
8. Avoid duplicating frontend logic in native Android code.
9. Keep the HTML/CSS layout editable without recompiling the Android application.
10. Document how to change the server address.

Investigate current Android SDK and Gradle requirements and select versions compatible with the target devices.

Use only free development tools.

Document the build process on macOS and Windows.

## Objective B — Future Extension Architecture

Review the existing modular architecture and document how future modules could be added.

Potential future features:

- Game statistics.
- Additional dashboard widgets.
- Widget editing and repositioning.
- Additional integrations.

Do not implement these features unless explicitly approved.

Controller battery readings remain excluded because they cannot be reliably obtained from the PS5 through the proposed architecture.

Discord, OBS and home automation remain outside the scope of this milestone.

## Verification

Test:

- Android application build.
- WebView loading.
- Landscape orientation.
- Immersive display.
- Screen-awake behavior.
- HTTP connection over the local network.
- Recovery after network interruption.
- Compatibility with Android 8/9.

If physical hardware is unavailable, report which tests were performed using an emulator and which remain unverified.

## Completion

Provide installation, build and deployment instructions.

Explain how to update the dashboard design without rebuilding the Android wrapper.

Provide a final architecture summary and list of known limitations.

Stop after milestone 5 and wait for approval before implementing any further features.
