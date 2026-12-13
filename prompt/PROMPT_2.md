# MILESTONE 2 — Web Dashboard

Read `AGENTS.md` before starting.

## Context

We are building a free, local-network dashboard for a future PS5.

The backend was developed in milestone 1 using Python, SQLite and a local HTTP API. Inspect the existing repository and use its actual API rather than assuming endpoint behavior.

The display is an old Huawei P20 Lite or Mate 20 Lite running Android 8/9 and updated Chrome.

The primary development environment is a Mac M1. Windows must remain supported.

## Objective

Build the first complete web dashboard with two horizontally navigable pages.

## Page 1: Ora

Display:

- Large digital clock.
- Current game cover.
- Game title.
- Gaming session timer.

If the console is idle, sleeping or switched off, display only the clock when the available information reliably supports that decision.

If PSN data is unavailable or authentication has expired, display a clear Italian status message instead of misleading information.

## Page 2: Controlli

Display:

- Console status, using only verified backend information.
- Accendi command.
- Riposo command.
- PS button placeholder or clearly disabled experimental control.

Do not pretend that unsupported commands work.

## Design

- Landscape layout.
- Black background.
- Large, readable widgets.
- Large touch-friendly controls.
- Safe-area support for display cutouts.
- Swipe navigation.
- Navigation dots at the bottom.
- Italian interface text.

## Architecture

The layout must be driven by a JSON configuration file defining pages and widget positions and dimensions.

Each widget must be a separate module.

Keep widget rendering independent from backend communication.

Structure the implementation so a future editing mode can reposition and resize widgets without redesigning the application.

Do not implement editing mode now.

## Compatibility

- Conservative JavaScript for Chrome on Android 8/9.
- No external CDN dependencies.
- All assets served locally.
- Avoid unsupported modern browser APIs.
- Use appropriate CSS fallbacks for safe areas.

## Verification

Test first on a desktop browser.

Then test on the Android phone if available.

Report:

- Layout behavior.
- Swipe navigation.
- Widget rendering.
- API connectivity.
- Error states.
- Safe-area behavior.
- Browser compatibility issues.

Do not invent Android test results if the phone is unavailable.

## Scope Restrictions

Do not implement the Android wrapper.

Do not implement new PS5 Remote Play functionality.

Do not add controller battery, statistics, smart-home, Discord or OBS features.

## Completion

Stop after the dashboard is implemented and tested.

Provide screenshots or a description of the results, test evidence and remaining issues.

Wait for approval before milestone 3.
