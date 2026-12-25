# Phase 3 — Progress

**Project:** Virtual Connected-Device Firmware QA  
**Branch:** `phase-3`

## Milestone 3.1 — Requirements Review, Clarification and Approval

### Work completed

- Reviewed accepted Phase 1 and Phase 2 evidence for reuse. Previously completed feasibility and environment-readiness work was not repeated.
- Reviewed and approved functional requirements FR-01 to FR-24.
- Reviewed and approved NFR-01 to NFR-07, covering performance, reliability, recovery, stability, observability, reproducibility and security.
- Reviewed and approved CICD-01 to CICD-23, covering pipeline execution and triggers, test selection, environment readiness, execution control, reporting, traceability, security, quality gates, reproducibility and maintainability.
- Approved project-defined performance targets:
  - HTTP command response: <= 2 seconds.
  - MQTT RESULT response: <= 2 seconds.
  - MQTT POWER state report: <= 3 seconds.
  - GPIO25 transition after command: <= 2 seconds.
  - Complete MQTT command-to-GPIO verification: <= 3 seconds.
- Confirmed Jenkins controller and dedicated secured agent run locally with separate execution boundaries and least-privilege access.
- Confirmed documentation-only changes should not automatically trigger tests; relevant code and configuration changes should.
- Confirmed approved project exclusions remain unchanged.

### Environment configuration decision

- Increased ESP-EMU runtime timeout from 600 seconds to 3600 seconds.
- Confirmed ESP-EMU started successfully with the updated timeout and other approved startup arguments unchanged.
- Retained the configured 10-second TelePeriod for the QA environment.

### Outcome

- M3.1 requirements review and approval completed.
- The initial requirements baseline was documented in `REQUIREMENTS.md`.
- Initial requirements and progress documentation was committed and pushed to `origin/phase-3`.

## Milestone 3.2 — QA Strategy and Test Architecture

### Work completed

- Established the QA strategy from the approved functional, non-functional and CI/CD requirements.
- Defined test priorities:
  - **P0:** Core device control, state reporting, command handling and GPIO behaviour.
  - **P1:** Restart, recovery, availability and error-handling behaviour.
  - **P2:** Telemetry, persistence, diagnostics and virtual Wi-Fi visibility.
- Defined the testing approach across positive, negative, recovery and integration scenarios.
- Established the intended automated test architecture using Python and pytest, covering interactions with:
  - Tasmota firmware running in ESP-EMU.
  - MQTT broker and MQTT topics.
  - HTTP command and diagnostic endpoints.
  - GPIO25 observation through the Python co-simulation observer.
- Defined test execution and reporting considerations for local execution and Jenkins, including test selection, results, diagnostics and traceability.
- Addressed test isolation, execution preconditions, cleanup and reproducibility.
- Established the approach for evaluating the approved response-time and performance targets.
- Reviewed project risks and accepted the emulator-fidelity limitation:
  - Tests execute official Tasmota firmware 16.1.0 on ESP-EMU 1.6.0, not physical ESP32 hardware.
  - Passing emulator tests do not establish identical physical-hardware behaviour.
  - Results must be identified as emulator-based and conclusions limited to behaviour supported by the emulator.
  - Physical hardware validation remains outside project scope.
- Preserved the approved project exclusions, including physical relay/electrical testing, thermal behaviour, physical Wi-Fi performance and BLE.

### Requirements verification and baseline closure

- Completed verification of FR-01 to FR-24 using the project's available emulator-based environment and recorded evidence.
- Confirmed MQTT and HTTP control, MQTT acknowledgements and state reporting, GPIO25 behaviour, command sequencing, invalid-command handling, telemetry, persistence, restart and recovery behaviour, LWT, diagnostics and virtual Wi-Fi SSID visibility.
- Confirmed the configured TelePeriod is permanently set to 10 seconds and persists across a Tasmota software restart.
- Confirmed the virtual Wi-Fi SSID capitalization is `mySSID`.
- Consolidated the technical specification and requirements into the single authoritative `SPEC.md`.
- Froze the approved requirements and specification baseline. No further requirement changes are planned without formal change control.

### Current outcome

- M3.2 QA Strategy and Test Architecture completed.
- QA strategy, test architecture, priorities, risk treatment and verification approach documented in the Phase 3 specification.
- FR-01 to FR-24 verification status closed as Verified.
- `SPEC.md` is the authoritative project specification and requirements baseline.
- Superseded `SPECIFICATIONS.md` and `REQUIREMENTS.md` retired after consolidation.

## Current Phase 3 Status

- M3.1 — Requirements Review, Clarification and Approval: **Complete**.
- M3.2 — QA Strategy and Test Architecture: **Complete**.
- M3.3 — Test Design, Traceability and Phase 3 Acceptance: **Not started**.
- Phase 4 — Automated Test Execution: **Not started**.

No Phase 4 automated test implementation has started. The project remains within the approved Phase 3 roadmap.
