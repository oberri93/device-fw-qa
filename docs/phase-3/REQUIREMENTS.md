# Phase 3 — Requirements Specification

**Project:** Virtual Connected-Device Firmware QA  
**Phase:** 3 — Requirements, QA Strategy and Test Design  
**Milestone:** 3.1 — Requirements Review, Clarification and Approval  
**Status:** Project-owner approved baseline; documentation pending  
**Branch:** `phase-3`

---

## 1. Purpose

This document defines the approved functional, non-functional and QA automation requirements for the Virtual Connected-Device Firmware QA project.

It establishes what the system and QA solution must achieve. Test architecture and detailed test procedures are defined separately in M3.2 and M3.3.

Existing Phase 1 and Phase 2 evidence is reused. Previously accepted feasibility and environment-readiness activities are not repeated.

## 2. System and Environment Baseline

| Item | Approved configuration |
|---|---|
| Firmware | Official, unmodified Tasmota32 16.1.0 |
| Emulator | ESP-EMU 1.6.0 |
| Target | ESP32 Xtensa LX6 |
| Device scenario | Generic ON/OFF virtual connected device |
| MQTT broker | Eclipse Mosquitto |
| GPIO mapping | Relay1 → GPIO25 |
| GPIO observation | Python observer through ESP-EMU co-simulation |
| OFF output | GPIO25 LOW |
| ON output | GPIO25 HIGH |
| MQTT host | 127.0.0.1:1883 |
| Guest MQTT endpoint | 10.0.2.1:1883 |
| HTTP host endpoint | 127.0.0.1:18080 |
| UART TCP | 127.0.0.1:5555 |
| Co-simulation TCP | 127.0.0.1:5590 |
| ESP-EMU timeout | 3600 seconds |
| TelePeriod | 10 seconds |
| Virtual Wi-Fi SSID | mySSID |

The approved architecture and configuration remain unchanged.

## 3. Functional Requirements

### 3.1 Device control and state reporting

| ID | Requirement | Verification status |
|---|---|---|
| FR-01 | The device shall accept a valid MQTT ON command. | Manually verified |
| FR-02 | The device shall accept a valid MQTT OFF command. | Manually verified |
| FR-03 | The device shall support HTTP ON control. | Manually verified |
| FR-04 | The device shall support HTTP OFF control. | Manually verified |
| FR-05 | The device shall publish the MQTT RESULT response to a processed power command. | Manually verified |
| FR-06 | The device shall publish its reported power state through the MQTT POWER topic. | Manually verified |
| FR-07 | GPIO25 shall be HIGH when the device is ON and LOW when OFF. | Manually verified |
| FR-08 | Reported device state shall remain consistent across HTTP, MQTT and GPIO observation. | Manually verified |
| FR-09 | Repeated ON commands while ON and repeated OFF commands while OFF shall not cause an incorrect state. | Manually verified |
| FR-10 | Sequential ON → OFF → ON commands shall produce the corresponding reported states and GPIO outputs. | Manually verified |
| FR-11 | An invalid MQTT POWER payload shall not change the current reported state or GPIO25 output. | Manually verified from both starting states |
| FR-12 | The device shall publish periodic STATE telemetry at the configured 10-second interval. | Manually verified |
| FR-13 | The configured TelePeriod value shall persist across a Tasmota software restart. | Manually verified |
| FR-14 | A Tasmota software restart shall restore the previously established ON or OFF state in the tested scenarios. | Manually verified |
| FR-15 | MQTT communication shall recover after broker disconnection and reconnection. | Manually verified |
| FR-16 | MQTT LWT shall indicate device availability transitions. | Manually verified |
| FR-17 | HTTP Status 0 shall provide device diagnostic information. | Manually verified |

### 3.2 Additional functional requirements

These requirements are approved for inclusion, but their verification remains pending unless existing evidence is identified.

| ID | Requirement | Verification status |
|---|---|---|
| FR-18 | Following ESP-EMU process termination and a fresh start, Tasmota shall boot and establish the expected initial device state. | Pending |
| FR-19 | After a Tasmota restart, MQTT communication shall recover and the device shall report its availability and power state. | Pending |
| FR-20 | The GPIO observer shall handle disconnection and reconnection without reporting incorrect output transitions. | Pending |
| FR-21 | Behaviour of MQTT power commands published while the device is unavailable shall be defined and verified. | Pending |
| FR-22 | HTTP requests made while the device is unavailable shall not falsely indicate successful device operation. | Pending |
| FR-23 | Invalid or malformed HTTP requests shall be handled without unintended device-state changes. | Pending |
| FR-24 | The configured virtual Wi-Fi access point SSID `mySSID` shall be visible in Wi-Fi scanning results. | Pending |

**FR-24 limitation:** This requirement concerns emulated access-point visibility only. It does not establish physical RF performance, physical Wi-Fi hardware behaviour or real-world network coverage.

## 4. Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | HTTP, MQTT and GPIO response times shall meet the approved initial targets below. |
| NFR-02 | Reliability | Repeated test execution shall produce consistent results under equivalent conditions. |
| NFR-03 | Recovery | Device and broker recovery shall complete within defined limits. |
| NFR-04 | Stability | The test environment shall remain operational throughout the defined test session. |
| NFR-05 | Observability | Failures shall produce useful logs and diagnostic evidence. |
| NFR-06 | Reproducibility | The environment shall be restartable with consistent configuration and known versions. |
| NFR-07 | Security | Credentials, dependencies and CI execution shall follow appropriate security practices. |

### 4.1 Initial performance acceptance targets

These are project-defined QA targets, not performance guarantees published by Tasmota.

| Measurement | Initial target |
|---|---:|
| HTTP command response | ≤ 2 seconds |
| MQTT RESULT response | ≤ 2 seconds |
| MQTT POWER state report | ≤ 3 seconds |
| GPIO25 transition after command | ≤ 2 seconds |
| Complete MQTT command-to-GPIO verification | ≤ 3 seconds |

Measurement points, timing methodology and timeout handling shall be defined in M3.2.

## 5. QA Automation and CI/CD Requirements

The QA solution shall meet the following requirements.

### 5.1 Pipeline execution and control

| ID | Requirement |
|---|---|
| CICD-01 | The complete automated test workflow shall be executable through Jenkins without manual intervention. |
| CICD-02 | Documentation-only changes shall not trigger the test pipeline automatically. Relevant source-code, test-code and configuration changes shall trigger appropriate validation. Mixed documentation and code changes shall trigger validation. Manual execution shall remain available. |
| CICD-03 | The pipeline shall support the approved test-suite selection. |
| CICD-04 | Pipeline stages shall separate environment preparation, readiness validation, test execution, reporting and cleanup. |
| CICD-05 | Pipeline results shall accurately distinguish successful, failed and aborted executions. |

### 5.2 Environment and execution

| ID | Requirement |
|---|---|
| CICD-06 | The pipeline shall verify ESP-EMU, Mosquitto, HTTP and GPIO observer readiness before relevant tests execute. |
| CICD-07 | Test execution shall control residual state and prevent previous runs from corrupting results. |
| CICD-08 | Configuration and dependencies shall be controlled and versioned. |
| CICD-09 | The pipeline shall detect unavailable services, timeouts and unexpected process termination. |
| CICD-10 | Cleanup shall release processes, listeners and resources, including after failures. |

### 5.3 Reporting and traceability

| ID | Requirement |
|---|---|
| CICD-11 | Test execution shall generate JUnit and human-readable HTML reports. |
| CICD-12 | Relevant logs, diagnostics and test evidence shall be retained. |
| CICD-13 | Test cases and results shall be traceable to approved requirements. |
| CICD-14 | Failed tests shall provide useful diagnostic information. |
| CICD-15 | Sufficient build history shall be retained to investigate recurring failures and trends. |

### 5.4 Security and quality gates

| ID | Requirement |
|---|---|
| CICD-16 | Credentials and sensitive configuration shall not be exposed in source control or execution logs. |
| CICD-17 | Dependencies shall be checked for known vulnerabilities. |
| CICD-18 | Secret scanning shall detect accidentally committed secrets. |
| CICD-19 | Appropriate static code-quality checks shall be applied to Python automation code. |
| CICD-20 | Jenkins controller and agent permissions shall follow least-privilege principles. |

### 5.5 Reproducibility and maintainability

| ID | Requirement |
|---|---|
| CICD-21 | Equivalent environment configurations and inputs shall provide reproducible test conditions. |
| CICD-22 | Each run shall identify the firmware, emulator, test-code revision and relevant dependency versions. |
| CICD-23 | Pipeline configuration and stages shall remain understandable and maintainable. |

### 5.6 Jenkins architecture constraints

- Jenkins controller and dedicated Jenkins agent both run locally.
- They are separate execution boundaries with distinct responsibilities.
- The controller handles orchestration and protected Jenkins resources.
- The dedicated secured agent executes the test workloads.
- The agent shall not have unauthorized access to controller credentials or protected controller files.
- Existing approved controller-agent security hardening shall be preserved.
- No additional physical machine is required.

## 6. Scope Exclusions

The following remain outside this project's approved scope:

- Physical hardware and physical power-cycle testing.
- Physical relay contacts, voltage and electrical-load validation.
- Thermal or temperature simulation.
- Heater or cooking-process simulation.
- BLE testing.
- Physical Wi-Fi RF performance and coverage testing.
- Custom firmware development.
- Additional simulators.
- Home Assistant integration.
- Full production penetration testing or security certification.

GPIO25 observation represents virtual GPIO pad state, not physical electrical behaviour.

## 7. Verification Status and Evidence Rules

Verification status shall distinguish:

- **Verified:** Actual test execution or observation has confirmed the requirement.
- **Pending:** No sufficient verification evidence has yet been established.
- **Partially verified:** Only some expected behaviour has been demonstrated.
- **Not applicable:** The requirement is outside the approved project scope.

Existing Phase 1 and Phase 2 evidence shall be reused. Newly approved requirements shall not be labelled verified merely because they have been approved.

Relevant evidence sources include:

- `docs/phase-1/INVESTIGATION-REPORT.md`
- `docs/phase-2/INTEGRATED-READINESS.md`
- `docs/phase-2/ENVIRONMENT-LIFECYCLE.md`
- `docs/phase-2/NETWORK-DIAG.md`
- `docs/phase-2/PLAN.md`

## 8. Approval and Change Control

This document represents the M3.1 requirements baseline approved by the project owner.

Any proposed changes to approved requirements, architecture, exclusions or acceptance criteria require explicit project-owner approval.

M3.2 shall define the verification strategy and test architecture based on this document.

M3.3 shall define detailed test cases and requirements-to-test traceability.

Automated test implementation remains reserved for Phase 4.

---

**End of Requirements Specification**
