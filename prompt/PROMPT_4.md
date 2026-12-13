# MILESTONE 4 — Experimental PS Button and Remote Play Investigation

Read `AGENTS.md` before starting.

## Context

We are building a free, local PS5 dashboard.

The Python backend and web frontend already exist. Milestones 0–3 should have established PSN activity detection, a SQLite-backed API, the dashboard and PS5 power controls.

Inspect the repository and previous test reports before proceeding.

The reference console is the user's PS5.

The primary computer is a Mac M1. Windows may be used as an alternative Remote Play host.

The target browser is Chrome on Android 8/9.

## Objective

Investigate and, only if technically feasible, implement an experimental PS button action through Remote Play.

## Critical Questions

The following must be tested rather than assumed:

1. Can a Remote Play session be established while the user is already playing on the PS5?
2. Does establishing the session interrupt or disconnect the user's physical controller?
3. Can the PS button be sent without disrupting normal gameplay?
4. How long does it take to establish the Remote Play session?
5. Does the behavior differ between macOS Apple Silicon and Windows?
6. Are there documented limitations or known incompatibilities in the selected library?

Investigate the current documentation and behavior of the selected Remote Play library and relevant alternatives.

Do not invent undocumented API calls.

## Safety and Reliability

The experimental PS button must be clearly identified as experimental in the Italian interface.

Do not automatically start a Remote Play session without an explicit user action.

Do not silently disconnect an active session.

Implement suitable timeouts and error reporting.

If testing indicates that the operation risks disrupting gameplay or disconnecting the physical controller, do not enable it as a normal control.

Do not claim that the PS button works merely because a command can be sent.

## Verification

Provide a detailed test report containing:

- Hardware and operating system used.
- Library and version.
- Pairing/session procedure.
- Connection establishment time.
- Behavior during active gameplay.
- Physical controller behavior.
- PS button result.
- Failure modes.
- macOS versus Windows differences.

Clearly distinguish verified results from assumptions and untested behavior.

## Scope Restrictions

Do not add controller battery monitoring, game statistics, smart-home, Discord or OBS.

Do not rewrite the frontend or backend unnecessarily.

## Completion

Implement the PS button only if the tests support a reliable implementation.

Otherwise, leave the feature disabled and document why.

Stop after the report and wait for explicit approval before milestone 5.
