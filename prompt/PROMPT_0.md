# MILESTONE 0 — PSN Authentication and Current Game Detection

Read `AGENTS.md` before starting.

## Context

We are building a free, cross-platform PS5 standby dashboard hosted on a local computer (primary: Mac M1 running macOS; secondary: Windows).

An old Android 8/9 smartphone will display a locally hosted web dashboard. The smartphone does not connect directly to the console.

The backend will eventually use Python, SQLite and a local HTTP API.

The interface language will be Italian. Browser compatibility must include Chrome on Android 8/9. Use conservative JavaScript, no external CDNs, and no paid services.

## Objective

Create a minimal terminal script that authenticates with PlayStation Network using NPSSO and attempts to retrieve the currently played game.

The user currently has a PS4 available for this initial test. The future target is a PS5.

## Requirements

1. Investigate the current maintenance status and documentation of PSNAWP and relevant alternatives.
2. Verify that the chosen library currently supports the required authentication flow.
3. Check whether current gaming activity can actually be retrieved.
4. Check whether game metadata and cover artwork can be obtained.
5. Implement only the smallest practical terminal test.
6. Read NPSSO from a local `.env` file.
7. Never hardcode, print or expose NPSSO.
8. Add `.env` to `.gitignore`.
9. Provide `.env.example` with a placeholder only.
10. Document installation and execution on macOS and Windows.

Do not assume that an old tutorial or API example still works. Verify current documentation and versions.

## Verification

Run the script and report:

- Authentication success or failure.
- Whether current game activity is returned.
- Whether the game title is available.
- Whether cover artwork is available.
- Whether the test was performed on the PS4.
- Exact errors, if any.

If authentication succeeds but the console is idle, distinguish that from an authentication failure.

If the library cannot retrieve the required data, investigate alternatives before concluding that the milestone is blocked.

## Scope Restrictions

Do not build the server, database, web dashboard or Remote Play integration.

## Completion

Stop after the PSN test.

Report the selected library, its version, documentation references, installation steps, results and unresolved limitations.

Do not start milestone 1 without explicit user approval.
