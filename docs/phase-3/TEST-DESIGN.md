# Test Design

**Phase:** 3 — QA Strategy and Test Design
**Milestone:** M3.3
**Status:** Draft
**Requirements baseline:** [SPEC.md](SPEC.md)

## 1. Purpose

Define the test conditions, cases, expected results, pass/fail criteria and evidence required to verify the approved requirements.

This document reuses accepted Phase 1, Phase 2 and M3.2 work. Previously completed verification is not repeated.

## 2. Test Scope

Includes:
- MQTT power control and reporting.
- HTTP power control and diagnostics.
- GPIO25 state observation.
- Interface and state consistency.
- Telemetry and availability reporting.
- Restart, recovery and unavailable-device behaviour.
- Virtual Wi-Fi AP visibility.
- Performance and reliability.
- CI/CD and security requirements.

Physical hardware, BLE, thermal behaviour, temperature simulation, Home Assistant and custom firmware remain excluded.

## 3. Test Design Rules

- Every test references one or more approved requirement IDs.
- Existing verified behaviour reuses its accepted evidence.
- Future automated execution is planned for Phase 4.
- Expected results must be measurable and traceable to `SPEC.md`.
- Unspecified acceptance limits must be recorded as open design decisions.
- No new functionality or requirements are introduced.

## 4. Test Case Structure

Each test case defines:

- Test ID
- Related requirement ID(s)
- Test objective
- Preconditions
- Test steps
- Expected results
- Pass/fail criteria
- Required evidence
- Cleanup or postconditions

## 5. MQTT and Power-State Tests

### TC-FR-001 — MQTT Power ON

- **Requirements:** FR-01, FR-05, FR-06, FR-07
- **Objective:** Verify MQTT ON command processing and resulting device state.
- **Preconditions:** Device available; broker and GPIO observer ready; initial state OFF.
- **Steps:**
  1. Subscribe to RESULT and POWER topics.
  2. Publish `ON` to `cmnd/tasmota_000010/POWER`.
  3. Observe MQTT messages and GPIO25.
- **Expected results:** RESULT reports ON; POWER reports ON; GPIO25 becomes HIGH.
- **Pass/fail:** Pass only when all expected results are observed.
- **Evidence:** MQTT messages, GPIO observer output, timestamps and device logs.
- **Cleanup:** Return device to OFF.

### TC-FR-002 — MQTT Power OFF

- **Requirements:** FR-02, FR-05, FR-06, FR-07
- **Objective:** Verify MQTT OFF command processing and resulting device state.
- **Preconditions:** Device available; broker and GPIO observer ready; initial state ON.
- **Steps:**
  1. Subscribe to RESULT and POWER topics.
  2. Publish `OFF` to `cmnd/tasmota_000010/POWER`.
  3. Observe MQTT messages and GPIO25.
- **Expected results:** RESULT reports OFF; POWER reports OFF; GPIO25 becomes LOW.
- **Pass/fail:** Pass only when all expected results are observed.
- **Evidence:** MQTT messages, GPIO observer output, timestamps and device logs.
- **Cleanup:** Leave device OFF.

### TC-FR-003 — Cross-Interface State Consistency

- **Requirements:** FR-08
- **Objective:** Verify consistent power state across HTTP, MQTT and GPIO observation.
- **Preconditions:** Device available; HTTP, MQTT and GPIO observer ready.
- **Steps:**
  1. Set device ON using a supported control interface.
  2. Read HTTP state, MQTT POWER report and GPIO25.
  3. Repeat with device OFF.
- **Expected results:** All three interfaces indicate the same state in each scenario.
- **Pass/fail:** Pass only when all observed states agree.
- **Evidence:** HTTP responses, MQTT messages, GPIO observer output.
- **Cleanup:** Leave device OFF.

## 6. HTTP Control and Diagnostics

### TC-FR-004 — HTTP Power ON

- **Requirements:** FR-03
- **Objective:** Verify HTTP power ON control.
- **Preconditions:** Device available; initial state OFF.
- **Steps:**
  1. Send the approved HTTP ON command.
  2. Verify the HTTP response indicates success.
  3. Verify MQTT POWER reports ON.
  4. Verify GPIO25 is HIGH.
- **Expected results:** HTTP command succeeds; MQTT reports ON; GPIO25 is HIGH.
- **Pass/fail:** Pass only when all three observations confirm ON.
- **Evidence:** HTTP request/response, MQTT POWER report and GPIO observer output.
- **Cleanup:** Return device to OFF.

### TC-FR-005 — HTTP Power OFF

- **Requirements:** FR-04
- **Objective:** Verify HTTP power OFF control.
- **Preconditions:** Device available; initial state ON.
- **Steps:**
  1. Send the approved HTTP OFF command.
  2. Verify the HTTP response indicates success.
  3. Verify MQTT POWER reports OFF.
  4. Verify GPIO25 is LOW.
- **Expected results:** HTTP command succeeds; MQTT reports OFF; GPIO25 is LOW.
- **Pass/fail:** Pass only when all three observations confirm OFF.
- **Evidence:** HTTP request/response, MQTT POWER report and GPIO observer output.
- **Cleanup:** Leave device OFF.

### TC-FR-006 — HTTP Device Diagnostics

- **Requirements:** FR-17
- **Objective:** Verify HTTP Status 0 diagnostic response.
- **Preconditions:** Device available; HTTP interface reachable.
- **Steps:**
  1. Request HTTP Status 0.
  2. Verify HTTP status code is 200.
  3. Verify the response is valid JSON and contains the current POWER state.
- **Expected results:** HTTP 200 response with valid JSON and POWER reported as ON or OFF.
- **Pass/fail:** Pass only when all response checks succeed.
- **Evidence:** HTTP request and complete response.
- **Cleanup:** None.

## 7. State and Command Behaviour

### TC-FR-007 — Repeated Power Commands

- **Requirements:** FR-09
- **Objective:** Verify repeated commands do not produce an incorrect power state.
- **Preconditions:** Device available; MQTT and GPIO observer ready.
- **Steps:**
  1. Set power ON and publish ON again.
  2. Set power OFF and publish OFF again.
  3. Observe reported state and GPIO25 after each command.
- **Expected results:** After each ON command, MQTT POWER reports ON and GPIO25 is HIGH. After each OFF command, MQTT POWER reports OFF and GPIO25 is LOW.
- **Pass/fail:** Pass only when MQTT POWER and GPIO25 match the requested state after every command.
- **Evidence:** MQTT messages, GPIO observer output and timestamps.
- **Cleanup:** Leave device OFF.

### TC-FR-008 — Sequential Power Transitions

- **Requirements:** FR-10
- **Objective:** Verify sequential ON → OFF → ON transitions.
- **Preconditions:** Device available; initial state OFF; MQTT and GPIO observer ready.
- **Steps:**
  1. Publish ON.
  2. Publish OFF.
  3. Publish ON.
  4. Observe reported power state and GPIO25 after each transition.
- **Expected results:** Each transition is correctly reported; GPIO25 follows HIGH → LOW → HIGH.
- **Pass/fail:** Pass when all three transitions produce the expected state and output.
- **Evidence:** MQTT messages, GPIO observer output and timestamps.
- **Cleanup:** Leave device OFF.

## 8. Invalid Commands and Telemetry

### TC-FR-009 — Invalid MQTT Power Payload

- **Requirements:** FR-11
- **Objective:** Verify invalid MQTT payloads do not change power state or GPIO25.
- **Preconditions:** Device available; broker and GPIO observer ready.
- **Steps:**
  1. Establish OFF state and publish an invalid POWER payload.
  2. Verify reported state and GPIO25.
  3. Establish ON state and repeat with an invalid payload.
  4. Verify reported state and GPIO25.
- **Expected results:** From OFF, MQTT POWER remains OFF and GPIO25 remains LOW. From ON, MQTT POWER remains ON and GPIO25 remains HIGH.
- **Pass/fail:** Pass only when both invalid payloads leave the reported power state and GPIO25 unchanged.
- **Evidence:** Published payloads, MQTT messages and GPIO observer output.
- **Cleanup:** Leave device OFF.

### TC-FR-010 — Periodic STATE Telemetry

- **Requirements:** FR-12
- **Objective:** Verify periodic STATE telemetry at the configured interval.
- **Preconditions:** Device available; TelePeriod configured to 10 seconds; MQTT subscriber ready.
- **Steps:**
  1. Subscribe to `tele/tasmota_000010/STATE`.
  2. Capture consecutive STATE messages and timestamps.
  3. Compare observed intervals with the configured 10-second period.
- **Expected results:** Consecutive STATE messages are published at approximately 10-second intervals.
- **Pass/fail:** Timing assessment remains pending approval of an acceptable tolerance.
- **Evidence:** MQTT messages and timestamps.
- **Cleanup:** Stop subscriber.

### TC-FR-011 — TelePeriod Persistence

- **Requirements:** FR-13
- **Objective:** Verify the configured TelePeriod survives a Tasmota software restart.
- **Preconditions:** Device available; TelePeriod set to 10 seconds.
- **Steps:**
  1. Record the configured TelePeriod.
  2. Perform a Tasmota software restart.
  3. Inspect the configuration after startup.
  4. Observe subsequent STATE telemetry.
- **Expected results:** TelePeriod remains configured to 10 seconds after restart.
- **Pass/fail:** Pass when configuration and subsequent telemetry confirm the retained setting.
- **Evidence:** Before/after configuration and timestamped MQTT messages.
- **Cleanup:** Leave device operational.

## 9. Restart, Recovery and Availability

### TC-FR-012 — Power-State Restoration After Tasmota Restart

- **Requirements:** FR-14
- **Objective:** Verify the established power state is restored after a Tasmota software restart.
- **Preconditions:** Device available; MQTT and GPIO observer ready.
- **Steps:**
  1. Establish ON state and record it.
  2. Restart Tasmota.
  3. Wait for device availability and inspect the reported state and GPIO25.
  4. Repeat with OFF as the established state.
- **Expected results:** The previously established ON or OFF state is restored in both tested scenarios.
- **Pass/fail:** Pass when both scenarios restore the expected state and GPIO output.
- **Evidence:** Before/after MQTT reports, GPIO observer output and restart logs.
- **Cleanup:** Leave device OFF.

### TC-FR-013 — MQTT Broker Disconnection and Recovery

- **Requirements:** FR-15
- **Objective:** Verify MQTT communication recovers after broker disconnection and reconnection.
- **Preconditions:** Device and broker operational; MQTT subscriber ready.
- **Steps:**
  1. Confirm normal MQTT communication.
  2. Disconnect the broker.
  3. Restore the broker.
  4. Observe reconnection and subsequent MQTT communication.
- **Expected results:** After broker recovery, the device reconnects and resumes MQTT communication; subsequent power-state reporting is received.
- **Pass/fail:** Pass only when reconnection and subsequent MQTT reporting are observed.
- **Evidence:** Broker logs, MQTT messages, device logs and timestamps.
- **Cleanup:** Restore normal broker operation.

### TC-FR-014 — MQTT Last Will and Testament

- **Requirements:** FR-16
- **Objective:** Verify LWT reports device availability transitions.
- **Preconditions:** Device connected to broker; subscriber monitoring `tele/tasmota_000010/LWT`.
- **Steps:**
  1. Confirm the device reports `Online`.
  2. Terminate the device connection unexpectedly.
  3. Observe the broker-published LWT status.
  4. Restore the device connection and observe its availability report.
- **Expected results:** LWT reports `Offline` after unexpected disconnection and `Online` after reconnection.
- **Pass/fail:** Pass when both availability transitions are correctly reported.
- **Evidence:** Timestamped LWT messages and broker logs.
- **Cleanup:** Restore device and broker connectivity.

## 10. Startup and Observer Recovery

### TC-FR-015 — ESP-EMU Fresh Startup

- **Requirements:** FR-18
- **Objective:** Verify the device starts OFF after abrupt ESP-EMU process termination and a fresh start.
- **Preconditions:** Approved firmware, emulator configuration, MQTT broker and GPIO observer available.
- **Steps:**
  1. Set the device ON and confirm the reported state and GPIO25 HIGH.
  2. Terminate ESP-EMU using Ctrl+C or `kill`.
  3. Start ESP-EMU using the approved configuration.
  4. Wait for Tasmota startup and MQTT availability.
  5. Verify MQTT POWER reports OFF, HTTP Status 0 reports `POWER: OFF`, and GPIO25 is LOW.
- **Expected results:** The fresh ESP-EMU process starts the device OFF, with GPIO25 LOW.
- **Pass/fail:** Pass when startup completes and all three observations confirm OFF.
- **Evidence:** Emulator and Tasmota logs, MQTT POWER message, HTTP Status 0 response and GPIO observer output.
- **Cleanup:** Leave the environment operational with the device OFF.

This abrupt process-termination scenario is distinct from TC-FR-012, which verifies power-state retention after a Tasmota software restart.
### TC-FR-016 — MQTT Recovery After Tasmota Restart

- **Requirements:** FR-19
- **Objective:** Verify MQTT communication and device reporting recover after a Tasmota restart.
- **Preconditions:** Emulator, broker and observer operational.
- **Steps:**
  1. Confirm MQTT communication and record the current power state.
  2. Restart Tasmota.
  3. Confirm MQTT communication resumes.
  4. Verify the device's current availability state is `Online` and MQTT POWER reports the previously recorded power state.
- **Expected results:** MQTT communication resumes; the current availability state is `Online`; MQTT POWER reports the previously recorded state.
- **Pass/fail:** Pass only when communication, availability and power-state reporting are confirmed.
- **Evidence:** Tasmota and broker logs, availability state, POWER messages and timestamps.
- **Cleanup:** Leave device operational.

### TC-FR-017 — GPIO Observer Reconnection

- **Requirements:** FR-20
- **Objective:** Verify the GPIO observer recovers from connection loss without reporting incorrect output transitions.
- **Preconditions:** Device operational; GPIO25 observer connected.
- **Steps:**
  1. Record the current GPIO25 output.
  2. Disconnect the observer.
  3. Restore the observer connection and allow it to re-register.
  4. Compare the observed output with the actual device power state.
  5. Repeat with the opposite power state.
- **Expected results:** Observer reconnects and reports the correct GPIO25 output without false transitions.
- **Pass/fail:** Pass when both states are correctly observed after reconnection.
- **Evidence:** Observer logs, connection events and GPIO output records.
- **Cleanup:** Restore observer connection and leave device OFF.

## 11. Unavailable Device and Virtual Wi-Fi

### TC-FR-018 — MQTT Command While Device Unavailable

- **Requirements:** FR-21
- **Objective:** Verify commands published while the device is unavailable are not replayed after recovery.
- **Preconditions:** Broker operational; device unavailable; MQTT subscriber ready.
- **Steps:**
  1. Establish and confirm the device OFF state.
  2. Make the device unavailable while keeping the broker operational.
  3. Publish a non-retained ON command.
  4. Restore the device and wait for MQTT availability.
  5. Verify MQTT POWER and GPIO25.
- **Expected results:** The unavailable-period ON command is not replayed; MQTT POWER remains OFF and GPIO25 remains LOW.
- **Pass/fail:** Pass only when the device remains OFF after recovery.
- **Evidence:** Published command, MQTT messages, broker logs and device state.
- **Cleanup:** Leave device OFF.

### TC-FR-019 — HTTP Request While Device Unavailable

- **Requirements:** FR-22
- **Objective:** Verify HTTP requests do not falsely indicate successful device operation while the device is unavailable.
- **Preconditions:** Device unavailable; HTTP endpoint configured.
- **Steps:**
  1. Send an HTTP power-control request.
  2. Inspect the connection result and response.
  3. Confirm no successful device operation is reported.
- **Expected results:** The request fails appropriately and does not indicate successful device operation.
- **Pass/fail:** Pass when the unavailable device is not reported as successfully controlled.
- **Evidence:** HTTP request, response or connection error, timestamps.
- **Cleanup:** Restore device availability.

### TC-FR-020 — Invalid HTTP Commands and Unknown Endpoints

- **Requirements:** FR-23
- **Objective:** Verify invalid power commands and unknown endpoints do not cause unintended state changes.
- **Preconditions:** Device available; initial power state recorded.
- **Steps:**
  1. Send an invalid HTTP power command.
  2. Inspect the response and device state.
  3. Request an unknown endpoint.
  4. Inspect the response and device state again.
- **Expected results:** Requests are handled as invalid or unknown; power state remains unchanged.
- **Pass/fail:** Pass when neither request causes an unintended state change.
- **Evidence:** HTTP requests and responses, MQTT POWER reports and GPIO observer output.
- **Cleanup:** Leave device OFF.

### TC-FR-021 — Virtual Wi-Fi SSID Visibility

- **Requirements:** FR-24
- **Objective:** Verify the configured virtual Wi-Fi SSID is visible in scan results.
- **Preconditions:** ESP-EMU operational; virtual Wi-Fi AP configured with `mySSID`.
- **Steps:**
  1. Perform a Wi-Fi scan using the approved environment.
  2. Inspect the scan results.
- **Expected results:** The exact SSID `mySSID` is visible.
- **Pass/fail:** Pass when `mySSID` appears in the scan results with exact capitalization.
- **Evidence:** Scan command and complete scan output.
- **Cleanup:** None.

## 12. Non-Functional Tests

### TC-NFR-001 — Interface Performance

- **Requirements:** NFR-01
- **Objective:** Verify approved response-time targets.
- **Preconditions:** Environment ready; measurement method and timestamps available.
- **Steps:**
  1. Measure HTTP command response time.
  2. Measure MQTT RESULT response time.
  3. Measure MQTT POWER report response time.
  4. Measure GPIO25 transition time after command.
  5. Measure complete MQTT command-to-GPIO time.
- **Expected results:**
  - HTTP response: ≤2 seconds.
  - MQTT RESULT: ≤2 seconds.
  - MQTT POWER report: ≤3 seconds.
  - GPIO25 transition: ≤2 seconds.
  - MQTT command-to-GPIO: ≤3 seconds.
- **Pass/fail:** Pass when every measurement meets its respective target.
- **Evidence:** Timestamped requests, responses, MQTT messages and GPIO observations.
- **Cleanup:** Leave device OFF.

### TC-NFR-002 — Repeatability

- **Requirements:** NFR-02
- **Objective:** Assess consistency across equivalent test executions.
- **Preconditions:** Stable environment and documented test inputs.
- **Steps:**
  1. Execute selected test cases repeatedly under equivalent conditions.
  2. Compare outcomes and recorded measurements.
- **Expected results:** Results are consistent across equivalent executions.
- **Pass/fail:** Requires an approved run count and consistency criteria.
- **Evidence:** Test results, inputs, environment details and measurements.
- **Cleanup:** Restore baseline state.

### TC-NFR-003 — Recovery Timing

- **Requirements:** NFR-03
- **Objective:** Assess recovery time after supported interruptions.
- **Preconditions:** Recovery scenarios and timing measurement available.
- **Steps:**
  1. Execute the approved broker and device recovery scenarios.
  2. Measure time until normal communication and reporting resume.
- **Expected results:** Recovery completes within approved limits.
- **Pass/fail:** Pending definition of recovery-time limits.
- **Evidence:** Interruption and recovery timestamps, logs and MQTT messages.
- **Cleanup:** Restore normal operation.

### TC-NFR-004 — Environment Stability

- **Requirements:** NFR-04
- **Objective:** Assess environment stability during a defined test session.
- **Preconditions:** Environment operational; monitoring available.
- **Steps:**
  1. Run the approved test workload during the test session.
  2. Monitor emulator, broker, HTTP and observer availability.
  3. Record unexpected interruptions or failures.
- **Expected results:** Environment remains operational throughout the defined session.
- **Pass/fail:** Pending approval of test-session duration and stability criteria.
- **Evidence:** Service logs, process status and test results.
- **Cleanup:** Stop monitoring and restore baseline.

### TC-NFR-005 — Failure Observability

- **Requirements:** NFR-05
- **Objective:** Verify failures produce useful diagnostic evidence.
- **Preconditions:** Logging and evidence collection enabled.
- **Steps:**
  1. Execute selected negative and recovery scenarios.
  2. Inspect captured logs and diagnostics for each failure.
- **Expected results:** Evidence identifies the failure and supports investigation.
- **Pass/fail:** Pass when required diagnostic information is available.
- **Evidence:** Test output, emulator logs, broker logs and relevant interface records.
- **Cleanup:** Restore normal operation.

### TC-NFR-006 — Environment Reproducibility

- **Requirements:** NFR-06
- **Objective:** Verify the approved environment can be recreated consistently.
- **Preconditions:** Versioned configuration, firmware and environment instructions available.
- **Steps:**
  1. Recreate the environment using the approved configuration.
  2. Record component versions and configuration.
  3. Execute selected readiness and functional checks.
  4. Compare results with the accepted baseline.
- **Expected results:** Environment configuration and selected test outcomes match the approved baseline.
- **Pass/fail:** Pass when configuration and results are consistent.
- **Evidence:** Version records, configuration and test results.
- **Cleanup:** Restore the approved environment.

### TC-NFR-007 — Security Controls

- **Requirements:** NFR-07
- **Objective:** Verify approved security practices are maintained.
- **Preconditions:** Jenkins, repository and security-check configurations available.
- **Steps:**
  1. Review credential handling and secret exposure controls.
  2. Review dependency vulnerability-check results.
  3. Review secret-scan results.
  4. Review Jenkins controller/agent permissions.
- **Expected results:** Security controls meet the approved project requirements.
- **Pass/fail:** Pass when all applicable approved controls are satisfied.
- **Evidence:** Scan reports, configuration reviews and permission evidence.
- **Cleanup:** None.

## 13. CI/CD Verification

All cases below are design-only and planned for Phase 4. Jenkins implementation and execution have not yet been completed in this project.

| Test ID | Requirement | Verification |
|---|---|---|
| TC-CI-001 | CICD-01 | Verify the complete automated workflow is executable through Jenkins without manual intervention. |
| TC-CI-002 | CICD-02 | Review change-based triggering for documentation-only, code/configuration and mixed changes; verify manual execution remains available. |
| TC-CI-003 | CICD-03 | Verify approved test-suite selection is available and selects the intended tests. |
| TC-CI-004 | CICD-04 | Review separation of preparation, readiness, execution, reporting and cleanup stages. |
| TC-CI-005 | CICD-05 | Verify successful, failed and aborted executions are distinguished correctly. |
| TC-CI-006 | CICD-06 | Verify ESP-EMU, Mosquitto, HTTP and GPIO observer readiness checks before relevant tests. |
| TC-CI-007 | CICD-07 | Verify test execution controls residual state and prevents interference between runs. |
| TC-CI-008 | CICD-08 | Review version-controlled environment configuration and dependency management. |
| TC-CI-009 | CICD-09 | Verify unavailable services, timeouts and unexpected process termination are detected. |
| TC-CI-010 | CICD-10 | Verify cleanup covers processes, listeners and resources, including failure paths. |
| TC-CI-011 | CICD-11 | Verify JUnit and human-readable HTML reports are produced. |
| TC-CI-012 | CICD-12 | Verify relevant logs, diagnostics and test evidence are retained. |
| TC-CI-013 | CICD-13 | Verify test cases and results are traceable to approved requirements. |
| TC-CI-014 | CICD-14 | Verify failed tests provide useful diagnostic information. |
| TC-CI-015 | CICD-15 | Review build-history retention for failure investigation and trend analysis. |
| TC-CI-016 | CICD-16 | Review credential and sensitive-configuration protection in source control and logs. |
| TC-CI-017 | CICD-17 | Verify dependency vulnerability checks and their recorded results. |
| TC-CI-018 | CICD-18 | Verify secret scanning detects committed secrets. |
| TC-CI-019 | CICD-19 | Review static Python code-quality checks for automation. |
| TC-CI-020 | CICD-20 | Review Jenkins controller/agent permissions against least-privilege requirements. |
| TC-CI-021 | CICD-21 | Verify equivalent environment configurations and inputs can reproduce test conditions. |
| TC-CI-022 | CICD-22 | Verify each run records firmware, emulator, test-code revision and relevant dependency versions. |
| TC-CI-023 | CICD-23 | Review pipeline configuration and stages for clarity and maintainability. |

**Common verification record for each case:**

- **Objective:** Verify the corresponding CI/CD requirement.
- **Preconditions:** Relevant pipeline configuration, implementation or existing evidence available.
- **Steps:** Inspect the relevant configuration or execute the applicable pipeline scenario.
- **Expected results:** The requirement is demonstrably satisfied.
- **Pass/fail:** Pass only with supporting evidence; otherwise record the actual status.
- **Evidence:** Jenkins configuration, build logs, reports, scan results or review records.
- **Cleanup:** None unless execution creates temporary resources.

## 14. Open Design Decisions

The following criteria require explicit definition before their tests can receive definitive pass/fail thresholds:

| Reference | Open decision |
|---|---|
| FR-12 | Acceptable tolerance for the 10-second telemetry interval. |
| NFR-02 | Required repeat count and consistency criteria. |
| NFR-03 | Maximum acceptable recovery times. |
| NFR-04 | Defined test-session duration and stability criteria. |
| CICD-03 | Confirm approved test-suite choices against the actual pipeline configuration. |
| CICD-15 | Required build-history retention period or count. |
| CICD-17 | Vulnerability severity threshold and handling criteria. |
| CICD-19 | Required static-analysis checks and acceptance criteria. |

No values or behaviours are assumed. These decisions require confirmation against the project baseline or project-owner approval.
