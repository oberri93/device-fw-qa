# Phase 3 — Progress

**Project:** Virtual Connected-Device Firmware QA  
**Branch:** `phase-3`

## Milestone 3.1 — Requirements Review, Clarification and Approval

### Work completed

- Reviewed accepted Phase 1 and Phase 2 evidence for reuse. Previously completed feasibility and environment-readiness work was not repeated.
- Reviewed and consolidated functional requirements:
  - FR-01 to FR-17: existing manually verified behaviour.
  - FR-18 to FR-24: additional approved requirements, pending verification.
- Covered MQTT and HTTP ON/OFF control, MQTT result and state reporting, GPIO25 output behaviour, command sequencing, invalid MQTT payload handling, telemetry, restart behaviour, broker recovery, LWT, HTTP diagnostics, unavailable-device behaviour, malformed HTTP requests and virtual Wi-Fi SSID visibility.
- Reviewed and approved NFR-01 to NFR-07, covering performance, reliability, recovery, stability, observability, reproducibility and security.
- Approved initial project-defined performance targets:
  - HTTP command response: <= 2 seconds.
  - MQTT RESULT response: <= 2 seconds.
  - MQTT POWER state report: <= 3 seconds.
  - GPIO25 transition after command: <= 2 seconds.
  - Complete MQTT command-to-GPIO verification: <= 3 seconds.
- Reviewed and approved CICD-01 to CICD-23, covering pipeline execution and triggers, test selection, environment readiness, execution control, reporting, traceability, security, quality gates, reproducibility and maintainability.
- Confirmed Jenkins controller and dedicated secured agent run locally with separate execution boundaries and least-privilege access.
- Confirmed documentation-only changes should not automatically trigger tests; relevant code and configuration changes should.
- Confirmed approved project exclusions remain unchanged.

### Environment configuration decision

- Increased ESP-EMU runtime timeout from 600 seconds to 3600 seconds.
- Confirmed ESP-EMU started successfully with the updated timeout and other approved startup arguments unchanged.
- Retained the configured 10-second TelePeriod for the QA environment.

### Current outcome

- M3.1 requirements baseline reviewed and approved by the project owner.
- `docs/phase-3/REQUIREMENTS.md` created with the approved functional, non-functional and CI/CD requirements.
- Existing verification evidence and pending requirements are distinguished in the requirements specification.

### Stopping point

M3.1 requirements review and approval are complete. The initial requirements and progress documentation was committed and pushed to `origin/phase-3` in commit `ad60909001383fc715b6336343be7de1ca63ae0c`.

M3.2 — QA Strategy and Test Architecture has not started.

No Phase 4 automated test implementation has started.
