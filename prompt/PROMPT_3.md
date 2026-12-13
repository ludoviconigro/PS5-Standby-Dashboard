# MILESTONE 3 — PS5 Remote Play Controls

Read `AGENTS.md` before starting.

## Context

We are building a free, cross-platform PS5 standby dashboard hosted on a local computer.

The primary computer is a Mac M1 running macOS. Windows is an alternative.

The frontend was developed in milestone 2 and communicates with the Python backend through its local HTTP API.

The target display is an Android 8/9 phone using Chrome.

The PS5 is now available and is the reference console for all control-related tests.

The user will manually:

- Enable Remote Play on the PS5.
- Enable Internet connectivity while in Rest Mode.
- Enable network-based console startup.

## Objective

Implement and verify:

- PS5 power-on.
- PS5 Rest Mode.
- Console status.

Use a one-time Remote Play pairing process where required.

## Technical Investigation

Investigate the current documentation, maintenance and PS5 compatibility of:

- pyremoteplay.
- playdirector.
- playactor.
- chiaki-py.

Do not assume that these libraries have identical features.

Check their current requirements and documented support for macOS Apple Silicon.

In particular, investigate whether pyremoteplay or playdirector actually works on an M1 Mac. Documentation stating that macOS is untested must not be interpreted as confirmed compatibility.

Select the most reliable free solution and explain why.

If Remote Play is not reliable on macOS, investigate running only the Remote Play component on Windows or moving the complete backend to Windows.

Keep the browser-facing API unchanged.

## Requirements

1. Implement console commands behind independent backend modules.
2. Do not expose Remote Play credentials or pairing data to the frontend.
3. Handle connection failures and timeouts.
4. Report actual console state only when reliably available.
5. Keep the existing web dashboard functional.
6. Document pairing and recovery procedures.
7. Never claim a command succeeded without confirmation from the underlying integration.

## Verification

Test on the actual PS5:

- Initial pairing.
- Power-on from Rest Mode.
- Rest Mode command.
- Console status detection.
- Connection failures.
- Connection establishment time.

If Windows testing is unavailable, state that explicitly.

Record actual results, including unsuccessful tests.

Distinguish documented library support from functionality verified on the user's hardware.

## Scope Restrictions

Do not implement the experimental PS button yet.

Do not add unrelated integrations.

## Completion

Provide the chosen library, version, reasons for selection, pairing instructions, test results and known limitations.

Stop and wait for approval before milestone 4.
