# MILESTONE 1 — Python Server, SQLite and Local API

Read `AGENTS.md` before starting.

## Context

This project is a free, cross-platform local PS5 dashboard.

The primary development computer is a Mac M1 running macOS. Windows is also supported.

The target display is an old Android 8/9 phone running Chrome. The eventual frontend must use conservative JavaScript, local assets and no external CDNs. All interface text must be Italian.

Milestone 0 was intended to verify PSN authentication and current game detection using the existing PS4. Check the actual repository and its test report before relying on its results.

## Objective

Build the initial Python backend with:

- Local HTTP server.
- SQLite database.
- PSN polling module.
- Session tracking.
- Documented JSON API.

## Requirements

1. Reuse the verified PSN integration from milestone 0, or document why it must be changed.
2. Implement a poller with a configurable interval, defaulting to approximately 30–60 seconds.
3. Store gaming sessions in SQLite.
4. Avoid duplicate sessions caused by repeated polling.
5. Handle missing activity, expired authentication, network failures and incomplete metadata.
6. Expose a status endpoint such as `/stato`.
7. Keep console-control endpoints separate; they may return an explicit not-yet-implemented response.
8. Listen only on the local network interface required for LAN access.
9. Keep NPSSO in `.env`, never in the API, source code or logs.
10. Provide clear installation and startup instructions for macOS and Windows.
11. Keep operating-system-specific logic isolated.
12. Use only free dependencies.

The backend must distinguish between unavailable PSN data, an idle console and a confirmed console state.

Do not invent a console power state from missing PSN activity.

## Verification

Test:

- Server startup.
- API responses.
- Database creation.
- Session insertion.
- Repeated polling without duplicate sessions.
- Missing PSN data.
- Invalid or expired credentials.
- Server restart and persistence.
- LAN access.
- macOS and Windows installation instructions.

If Windows testing is unavailable, state that explicitly.

## Scope Restrictions

Do not build the dashboard frontend.

Do not implement Remote Play or the PS button.

## Completion

Provide API documentation, database structure, test results and operating-system installation instructions.

Stop after milestone 1 and wait for explicit approval before milestone 2.
