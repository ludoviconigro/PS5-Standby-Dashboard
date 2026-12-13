# AGENTS.md — PS5 Standby Dashboard

## 1. Project Overview

Build a local-network dashboard inspired by the iPhone StandBy interface, using an old Android smartphone as a landscape display for a PlayStation 5.

The dashboard is hosted by a computer on the local network. The smartphone opens the dashboard through its browser. It does not communicate directly with the PlayStation.

Primary development computer:

- Mac with Apple Silicon M1.
- macOS.
- Only free tools, libraries and resources may be used.

Secondary supported computer:

- Windows PC.

The application must be cross-platform. Avoid OS-specific paths, assumptions and commands wherever possible. Document separate installation and execution instructions for macOS and Windows.

Target smartphone:

- Huawei P20 Lite or Huawei Mate 20 Lite.
- Android 8/9.
- Updated Chrome browser from Google Play Store.

The initial deliverable is a responsive web application. A native Android WebView wrapper will be developed only in a later milestone.

## 2. Development Philosophy

Work incrementally.

Each milestone must:

1. Have a clearly defined objective.
2. Implement only what belongs to that milestone.
3. Include reproducible verification steps.
4. Report successful and unsuccessful tests.
5. Identify known limitations and unresolved questions.
6. Stop when the milestone is complete.

Never start the next milestone without explicit user approval.

Do not implement speculative features merely because the architecture could support them.

Do not claim that a feature works unless it has actually been tested.

## 3. Proposed Architecture

Use a modular architecture based on a single Python server unless technical investigation demonstrates that another solution is significantly more reliable.

Expected components:

- Python backend.
- SQLite database.
- Local HTTP API.
- PSN integration module.
- Remote Play integration module.
- Static HTML/CSS/JavaScript frontend.
- JSON dashboard layout configuration.

The frontend must communicate with the backend through HTTP API endpoints.

Keep the frontend independent of the PlayStation integration libraries.

The same HTTP API must work regardless of whether the backend runs on macOS or Windows.

Potential backend responsibilities:

- Retrieve PSN activity.
- Identify the currently played game.
- Retrieve available game metadata and cover artwork.
- Record gaming sessions.
- Expose console status.
- Send supported console commands.
- Report integration errors.

Investigate the suitability of candidate libraries before choosing them:

- PSNAWP.
- psn-api.
- pyremoteplay.
- playdirector.
- playactor.
- chiaki-py.

Check current maintenance, supported Python/Node versions, PS5 compatibility, installation requirements and documented limitations.

Do not assume that documentation for PS4 also applies to PS5.

Prefer the simplest reliable free solution.

Document the selected libraries and rejected alternatives, including the reasons for each decision.

## 4. Security

NPSSO is a secret equivalent to a password.

Mandatory rules:

- Never hardcode NPSSO.
- Never commit NPSSO.
- Never print NPSSO in logs.
- Store secrets in a local `.env` file.
- Include `.env` in `.gitignore`.
- Provide a `.env.example` containing placeholders only.
- Never expose NPSSO through the frontend or HTTP API.

The server must listen only on the local network interface required for LAN access.

Do not expose the service to the public Internet.

Validate incoming API requests.

Avoid arbitrary command execution through API endpoints.

Document the security implications of unofficial Sony APIs and authentication tokens.

If credentials expire, report the issue clearly and explain how to renew them.

## 5. Browser Compatibility

The dashboard must work on Chrome running on Android 8/9.

Use conservative JavaScript and CSS.

Avoid relying on recent browser APIs unless compatibility has been verified.

Do not use external CDNs.

All frontend assets and dependencies must be served locally.

Prefer vanilla JavaScript, HTML and CSS.

The interface must remain usable without JavaScript errors on the target browser.

Test on:

- Desktop browser.
- Android Chrome when available.

The interface must be landscape-oriented.

Use a black background and large touch-friendly interface elements.

Account for display cutouts and safe areas using CSS environment variables where supported, with appropriate fallbacks.

## 6. Frontend Design

The interface language is Italian.

Initial pages:

### Page: Ora

Display:

- Large digital clock.
- Current game cover.
- Game title.
- Gaming session timer.

If the console is sleeping or switched off, show only the clock.

If PSN data is unavailable, expired or invalid, show a clear status message. Never display stale information as if it were current.

### Page: Controlli

Display:

- Console status.
- Power-on command.
- Rest mode command.
- Experimental PS button, only when implemented and verified.

Navigation:

- Horizontal swipe between pages.
- Page indicator dots at the bottom.
- Landscape layout.

## 7. Widget Architecture

The dashboard layout must be described by a JSON configuration file.

The configuration must define:

- Pages.
- Widgets belonging to each page.
- Widget identifiers.
- Widget types.
- Widget positions.
- Widget dimensions.

Each widget must be an independent module.

Separate:

- Widget rendering.
- Widget configuration.
- Data retrieval.
- Interaction handling.

Design the architecture so that a future editing mode can reposition and resize widgets without rewriting the dashboard.

Do not implement the editing mode in the initial milestones.

Do not hardcode the dashboard layout in individual widget modules.

## 8. Backend and Database

Use SQLite for persistent session history.

A gaming session should contain, at minimum:

- Game identifier, when available.
- Game title.
- Session start time.
- Session end time.
- Relevant metadata when available.

Avoid creating duplicate sessions during repeated polling.

Use timestamps consistently and document the timezone strategy.

The PSN poller should normally operate every 30–60 seconds.

Handle:

- Network failures.
- Authentication failures.
- Missing activity.
- Incomplete game metadata.
- Service interruptions.
- Application restarts.

Do not confuse missing PSN data with a confirmed console shutdown.

## 9. API Design

Use a documented local HTTP API.

Candidate endpoints include:

- `/stato`
- `/ps5/accendi`
- `/ps5/riposo`

These are proposed endpoint names, not mandatory library APIs.

Document request methods, parameters, responses and error conditions.

The API must not expose internal authentication credentials.

Keep the API stable when changing the operating system or Remote Play implementation.

## 10. Explicitly Excluded Features

Do not implement these features in the initial project:

- Controller battery readings.
- Game statistics.
- Home automation.
- Discord integration.
- OBS integration.

Controller battery readings are excluded because they cannot be reliably obtained from the PS5 through the proposed architecture.

The architecture may allow future modules, but these features must not consume time in the initial milestones.

## 11. Unverified Technical Assumptions

The following must be tested rather than assumed:

1. Current NPSSO authentication compatibility and retrieval of current PSN activity.
2. Availability of current game information and cover artwork.
3. Remote Play PS button behavior during active gameplay.
4. Whether a physical controller disconnects when a Remote Play session starts.
5. Remote Play connection establishment time.
6. pyremoteplay/playdirector compatibility with Apple Silicon and macOS.
7. PS5 support and maintenance status of all candidate libraries.

If Remote Play does not work reliably on macOS, investigate:

- Running only the Remote Play module on Windows.
- Running the entire backend on Windows.
- Other maintained and documented alternatives.

The browser API must remain unchanged if the backend moves to Windows.

Never fabricate test results.

## 12. Documentation

Maintain clear documentation including:

- Project structure.
- Installation on macOS.
- Installation on Windows.
- Environment variables.
- Starting and stopping the server.
- Network configuration.
- API documentation.
- Troubleshooting.
- Known limitations.

Use OS-independent relative paths.

Prefer standard Python tooling and free dependencies.

Do not introduce paid services or subscriptions.

## 13. Testing and Reporting

For every milestone, report:

- What was implemented.
- Files created or modified.
- Dependencies selected.
- Tests performed.
- Exact test results.
- Tests that could not be performed.
- Known limitations.
- Manual actions required from the user.
- Whether the milestone acceptance criteria were met.

Distinguish clearly between:

- Verified working.
- Implemented but not tested.
- Not working.
- Not yet implemented.

Do not mark a milestone complete if its acceptance criteria are not satisfied.

## 14. Git and Project Hygiene

Maintain a clean project structure.

Use meaningful module names.

Keep configuration separate from application code.

Never commit:

- `.env`.
- Authentication tokens.
- Passwords.
- Personal credentials.
- Local database files containing personal data.

Provide an appropriate `.gitignore`.

Avoid unnecessary dependencies.

## 15. Final Rule

The user is not asking for a speculative prototype that merely looks functional.

Reliability, honest verification, compatibility with old Android browsers, security and maintainability take priority over adding features quickly.

Complete one milestone at a time and wait for explicit approval before proceeding.
