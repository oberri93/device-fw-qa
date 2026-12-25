
# Virtual Connected-Device Firmware QA
## Project Specification and Requirements Baseline

**Document:** `SPECIFICATIONS.md`
**Project:** Virtual Connected-Device Firmware QA
**Phase:** 3 — QA Strategy and Test Design
**Baseline:** Approved and frozen
**Firmware:** Official Tasmota32 16.1.0
**Emulator:** ESP-EMU 1.6.0
**Target:** ESP32 Xtensa LX6

---

## 1. Purpose

This document is the single authoritative specification for the Virtual Connected-Device Firmware QA project.

It consolidates the technical specifications previously maintained in `SPEC.md` and the functional, non-functional and CI/CD requirements previously maintained in `REQUIREMENTS.md`.

It defines:

- Project objectives, scope and architecture.
- Firmware, emulator, network and MQTT configuration.
- Expected device behaviour.
- Functional and non-functional requirements.
- QA automation and CI/CD requirements.
- Verification results and acceptance criteria.
- Technical limitations and exclusions.
- Evidence, approval and change-control rules.

This document describes the approved project baseline. Detailed test procedures, test architecture, execution records and progress tracking remain in their respective project documents.

## 2. Project Objective

Develop and demonstrate a reproducible firmware QA environment using an emulated ESP32 device running official Tasmota firmware.

The project validates connected-device behaviour through:

- MQTT command execution and state reporting.
- HTTP command execution and diagnostics.
- Virtual GPIO output observation.
- Device availability and recovery.
- Broker disconnection and recovery.
- Device restart behaviour.
- Virtual Wi-Fi and network behaviour.
- Automated QA execution and reporting through Jenkins.

The objective is to demonstrate practical embedded and connected-device QA engineering without requiring physical hardware or custom firmware.

## 3. Approved System Architecture

### 3.1 Architecture Components

| Component | Implementation |
|---|---|
| Firmware | Official, unmodified Tasmota32 16.1.0 |
| Target | ESP32 Xtensa LX6 |
| Emulator | ESP-EMU 1.6.0 |
| Device scenario | Generic ON/OFF switch |
| MQTT broker | Eclipse Mosquitto |
| MQTT container | `eclipse-mosquitto:2` |
| HTTP interface | Tasmota HTTP command interface |
| GPIO output | Relay1 mapped to GPIO25 |
| GPIO observer | Python co-simulation observer |
| Automation | Python and pytest |
| CI/CD | Jenkins controller and dedicated local agent |
| Operating environment | Ubuntu Linux |

The firmware is official Tasmota firmware. The project does not develop or modify firmware source code.

### 3.2 Device GPIO Configuration

| Item | Configuration |
|---|---|
| Tasmota output | Relay1 |
| GPIO | GPIO25 |
| Polarity | Active-high |
| Device ON | GPIO25 HIGH |
| Device OFF | GPIO25 LOW |
| Observation method | ESP-EMU co-simulation |
| Observer | Python GPIO observer |

The observer monitors the virtual GPIO pad. It does not drive GPIO25.

### 3.3 Network Configuration

| Component | Address |
|---|---|
| Virtual network | `10.0.2.0/24` |
| Virtual gateway | `10.0.2.1` |
| Emulated device | `10.0.2.2` |
| MQTT host listener | `127.0.0.1:1883` |
| MQTT guest endpoint | `10.0.2.1:1883` |
| HTTP host endpoint | `127.0.0.1:18080` |
| HTTP guest endpoint | `10.0.2.2:80` |
| UART TCP bridge | `127.0.0.1:5555` |
| Co-simulation TCP | `127.0.0.1:5590` |

The emulated device communicates with the host MQTT broker through the virtual gateway.

The HTTP interface is exposed to the host through configured port forwarding.

### 3.4 Emulator Configuration

| Item | Value |
|---|---|
| Emulator | ESP-EMU |
| Version | 1.6.0 |
| Target architecture | Xtensa LX6 |
| Runtime timeout | 3600 seconds |
| Virtual Wi-Fi SSID | `mySSID` |
| GPIO observation | Co-simulation TCP interface |
| Co-simulation listener | `127.0.0.1:5590` |

The configured SSID is `mySSID`, with exact capitalization.

The virtual access point belongs to ESP-EMU. Tasmota connects to it as a Wi-Fi station. It is not a Tasmota-hosted access point.

### 3.5 MQTT Topics

The project uses the following Tasmota topic structure:

| Purpose | Topic |
|---|---|
| Power command | `cmnd/tasmota_000010/POWER` |
| Command result | `stat/tasmota_000010/RESULT` |
| Reported power state | `stat/tasmota_000010/POWER` |
| Availability | `tele/tasmota_000010/LWT` |
| Periodic state telemetry | `tele/tasmota_000010/STATE` |

Expected command examples:

- MQTT command payload: `ON` or `OFF`.
- RESULT example: `{"POWER":"ON"}`.
- POWER state payload: `ON` or `OFF`.
- LWT values: `Online` and `Offline`.

RESULT, POWER and MQTT protocol acknowledgements represent different observations. A protocol-level PUBACK must not be treated as proof that the device executed the requested command.

### 3.6 Telemetry

The approved runtime telemetry period is:

`TelePeriod 10`

The device publishes periodic STATE telemetry at approximately 10-second intervals.

The configured value has been verified across a Tasmota software restart.

---

## 4. Technical Specifications

### 4.1 Tasmota 16.1.0

The project uses official Tasmota32 firmware version 16.1.0.

Relevant documented capabilities include:

- MQTT communication.
- HTTP command execution.
- Power control.
- MQTT state reporting.
- Last Will and Testament availability reporting.
- Configurable telemetry intervals.
- Configurable power-on behaviour.

Tasmota supports command execution through:

`/cm?cmnd=<command>`

Example:

`/cm?cmnd=Status%200`

The project uses HTTP for device control and Status 0 diagnostics.

### 4.2 MQTT Protocol

The Tasmota 16.1.0 release configuration identifies MQTT 3.1.1 as the default protocol configuration.

MQTT 5 support is an optional compile-time feature.

Relevant MQTT mechanisms:

| Mechanism | Purpose |
|---|---|
| CONNECT / CONNACK | Establish broker connection |
| PUBLISH | Send commands or application data |
| SUBSCRIBE / SUBACK | Subscribe to device topics |
| PUBACK | QoS 1 delivery acknowledgement |
| PINGREQ / PINGRESP | Keepalive |
| DISCONNECT | Normal client disconnection |
| Last Will | Report unexpected client disconnection |

The release configuration identifies the following defaults:

| Setting | Documented default |
|---|---|
| MQTT protocol | MQTT 3.1.1 |
| Broker port | 1883 |
| Keepalive | 30 seconds |
| Socket timeout | 4 seconds |
| Maximum unanswered pings | 2 |
| Outbound QoS | 0 |
| QoS 1 / QoS 2 publishing | Requires `USE_MQTT_QOS` |

These are release-source defaults, not automatically confirmed runtime values. Actual runtime behaviour must be distinguished from documented build defaults.

QoS 0 means at-most-once delivery, QoS 1 means at-least-once delivery, and QoS 2 means exactly-once delivery.

The project does not assume QoS 1 or QoS 2 support solely because the broker supports those levels.

### 4.3 MQTT Last Will and Testament

The device uses:

`tele/tasmota_000010/LWT`

Expected availability states:

- `Online`
- `Offline`

The broker publishes the configured Last Will when an unexpected client disconnection is detected.

LWT is used for device availability and recovery verification. It is distinct from command RESULT and power-state messages.

### 4.4 TelePeriod

Tasmota provides the `TelePeriod` command.

Documented behaviour:

- `TelePeriod 0` disables periodic telemetry.
- `TelePeriod 1` resets the interval to the firmware default.
- Values from 10 to 3600 seconds are supported.
- The documented default is 300 seconds.

The project uses 10 seconds, and periodic telemetry and persistence across a Tasmota software restart have been verified.

### 4.5 PowerOnState

Tasmota provides PowerOnState options controlling the output state after power-up.

The documented options include OFF, ON, Toggle and restoration of the previously saved power state.

The project has verified restoration of the previously established ON/OFF state in the tested Tasmota software restart scenarios.

Cold emulator process startup is a separate scenario and is covered by its own functional requirement.

### 4.6 ESP-EMU Virtual Wi-Fi

ESP-EMU 1.6.0 provides a virtual Wi-Fi SoftAP.

Its documented capabilities include:

- SSID advertisement.
- Wi-Fi scanning and probe responses.
- WPA2-PSK and WPA3-Personal SAE support.
- Station authentication and association.
- Four-way handshake.
- DHCP configuration.

The documented default SSID is `myssid`. The project configuration uses `mySSID`.

The configured `mySSID` visibility has been verified.

This confirms virtual access-point behaviour only. It does not establish physical Wi-Fi RF performance.

### 4.7 ESP-EMU Virtual Networking

ESP-EMU uses user-mode networking.

Documented capabilities include:

- DHCP.
- ARP.
- TCP and UDP forwarding through host sockets.
- Outbound NAT.
- DNS forwarding.
- mDNS relay.

The project uses the approved virtual network, gateway and guest configuration defined in Section 3.

The virtual network is not a physical Wi-Fi or Ethernet network.

### 4.8 Co-Simulation Interface

The Python GPIO observer connects to the ESP-EMU co-simulation TCP interface.

The documented interface supports:

- Registering a host-side device model.
- Claiming GPIO pins.
- Receiving initial pin information.
- Receiving GPIO transition notifications.
- Releasing GPIO claims on disconnection.

The observer claims GPIO25 for observation only.

The co-simulation protocol uses length-prefixed TCP frames.

The observer must handle connection loss and re-registration.

The co-simulation interface does not provide authentication. The listener therefore remains bound to loopback:

`127.0.0.1:5590`

### 4.9 Co-Simulation Timing

TCP Nagle buffering can introduce delay when TCP_NODELAY is not enabled.

ESP-EMU documentation describes a possible delay of approximately 40 ms in the relevant Linux scenario.

This is a possible transport effect, not a guaranteed delay on every GPIO event.

The observer's actual timing must be measured. TCP transport, emulator scheduling and host load can affect the complete observation path.

### 4.10 GPIO Limitations

GPIO25 observations represent virtual GPIO pad state.

They do not establish:

- Physical pin voltage.
- Electrical current.
- Relay contact operation.
- Electrical load behaviour.
- Physical appliance operation.

Physical electrical validation is outside the project scope.

---

## 5. Functional Requirements

**All functional requirements FR-01 through FR-24 have been validated in the approved project environment.**

| ID | Requirement | Status |
|---|---|---|
| FR-01 | The device shall accept a valid MQTT ON command. | Verified |
| FR-02 | The device shall accept a valid MQTT OFF command. | Verified |
| FR-03 | The device shall support HTTP ON control. | Verified |
| FR-04 | The device shall support HTTP OFF control. | Verified |
| FR-05 | The device shall publish the MQTT RESULT response to a processed power command. | Verified |
| FR-06 | The device shall publish its reported power state through the MQTT POWER topic. | Verified |
| FR-07 | GPIO25 shall be HIGH when the device is ON and LOW when OFF. | Verified |
| FR-08 | Reported device state shall remain consistent across HTTP, MQTT and GPIO observation. | Verified |
| FR-09 | Repeated ON commands while ON and repeated OFF commands while OFF shall not cause an incorrect state. | Verified |
| FR-10 | Sequential ON → OFF → ON commands shall produce the corresponding reported states and GPIO outputs. | Verified |
| FR-11 | An invalid MQTT POWER payload shall not change the current reported state or GPIO25 output. | Verified |
| FR-12 | The device shall publish periodic STATE telemetry at the configured 10-second interval. | Verified |
| FR-13 | The configured TelePeriod value shall persist across a Tasmota software restart. | Verified |
| FR-14 | A Tasmota software restart shall restore the previously established ON or OFF state in the tested scenarios. | Verified |
| FR-15 | MQTT communication shall recover after broker disconnection and reconnection. | Verified |
| FR-16 | MQTT LWT shall indicate device availability transitions. | Verified |
| FR-17 | HTTP Status 0 shall provide device diagnostic information. | Verified |
| FR-18 | Following ESP-EMU process termination and a fresh start, Tasmota shall boot and establish the expected initial device state. | Verified |
| FR-19 | After a Tasmota restart, MQTT communication shall recover and the device shall report its availability and power state. | Verified |
| FR-20 | The GPIO observer shall handle disconnection and reconnection without reporting incorrect output transitions. | Verified |
| FR-21 | MQTT power commands published while the device is unavailable shall not be replayed as retained commands after recovery. | Verified |
| FR-22 | HTTP requests made while the device is unavailable shall not falsely indicate successful device operation. | Verified |
| FR-23 | Invalid HTTP commands and unknown endpoints shall be handled without unintended device-state changes. | Verified |
| FR-24 | The configured virtual Wi-Fi access point SSID `mySSID` shall be visible in Wi-Fi scanning results. | Verified |

### 5.1 Functional Verification Scope

The verified behaviours are limited to the scenarios executed in the approved virtual environment.

Specific clarifications:

- FR-11 covers invalid MQTT power payload behaviour from both tested starting states.
- FR-21 covers the tested non-retained MQTT command published while the device was unavailable.
- FR-22 covers the tested unavailable-device HTTP connection failure.
- FR-23 covers the tested invalid power command and unknown endpoint. It does not claim exhaustive validation of every possible malformed HTTP request.
- FR-24 confirms the configured virtual AP SSID, not physical Wi-Fi RF performance.

---

## 6. Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Performance | HTTP, MQTT and GPIO response times shall meet the approved project acceptance targets. |
| NFR-02 | Reliability | Repeated test execution shall produce consistent results under equivalent conditions. |
| NFR-03 | Recovery | Device and broker recovery shall complete within defined limits. |
| NFR-04 | Stability | The test environment shall remain operational throughout the defined test session. |
| NFR-05 | Observability | Failures shall produce useful logs and diagnostic evidence. |
| NFR-06 | Reproducibility | The environment shall be restartable with consistent configuration and known versions. |
| NFR-07 | Security | Credentials, dependencies and CI execution shall follow appropriate security practices. |

### 6.1 Performance Acceptance Targets

The following are project-defined QA targets, not manufacturer guarantees.

| Measurement | Acceptance target |
|---|---:|
| HTTP command response | ≤ 2 seconds |
| MQTT RESULT response | ≤ 2 seconds |
| MQTT POWER state report | ≤ 3 seconds |
| GPIO25 transition after command | ≤ 2 seconds |
| Complete MQTT command-to-GPIO verification | ≤ 3 seconds |

Measurements must distinguish command initiation, application-level response, reported state and observed GPIO transition.

Observer transport, emulator scheduling and host CPU load may influence results.

---

## 7. QA Automation and CI/CD Requirements

The QA solution shall provide repeatable, automated test execution through Jenkins.

### 7.1 Pipeline Execution and Control

| ID | Requirement |
|---|---|
| CICD-01 | The complete automated test workflow shall be executable through Jenkins without manual intervention. |
| CICD-02 | Documentation-only changes shall not trigger the test pipeline automatically. Relevant source-code, test-code and configuration changes shall trigger appropriate validation. Mixed documentation and code changes shall trigger validation. Manual execution shall remain available. |
| CICD-03 | The pipeline shall support the approved test-suite selection. |
| CICD-04 | Pipeline stages shall separate environment preparation, readiness validation, test execution, reporting and cleanup. |
| CICD-05 | Pipeline results shall accurately distinguish successful, failed and aborted executions. |

### 7.2 Environment and Execution

| ID | Requirement |
|---|---|
| CICD-06 | The pipeline shall verify ESP-EMU, Mosquitto, HTTP and GPIO observer readiness before relevant tests execute. |
| CICD-07 | Test execution shall control residual state and prevent previous runs from corrupting results. |
| CICD-08 | Configuration and dependencies shall be controlled and versioned. |
| CICD-09 | The pipeline shall detect unavailable services, timeouts and unexpected process termination. |
| CICD-10 | Cleanup shall release processes, listeners and resources, including after failures. |

### 7.3 Reporting and Traceability

| ID | Requirement |
|---|---|
| CICD-11 | Test execution shall generate JUnit and human-readable HTML reports. |
| CICD-12 | Relevant logs, diagnostics and test evidence shall be retained. |
| CICD-13 | Test cases and results shall be traceable to approved requirements. |
| CICD-14 | Failed tests shall provide useful diagnostic information. |
| CICD-15 | Sufficient build history shall be retained to investigate recurring failures and trends. |

### 7.4 Security and Quality Gates

| ID | Requirement |
|---|---|
| CICD-16 | Credentials and sensitive configuration shall not be exposed in source control or execution logs. |
| CICD-17 | Dependencies shall be checked for known vulnerabilities. |
| CICD-18 | Secret scanning shall detect accidentally committed secrets. |
| CICD-19 | Appropriate static code-quality checks shall be applied to Python automation code. |
| CICD-20 | Jenkins controller and agent permissions shall follow least-privilege principles. |

### 7.5 Reproducibility and Maintainability

| ID | Requirement |
|---|---|
| CICD-21 | Equivalent environment configurations and inputs shall provide reproducible test conditions. |
| CICD-22 | Each run shall identify the firmware, emulator, test-code revision and relevant dependency versions. |
| CICD-23 | Pipeline configuration and stages shall remain understandable and maintainable. |

### 7.6 Jenkins Architecture Constraints

- Jenkins controller and dedicated agent run locally.
- They operate as separate execution boundaries.
- The controller handles orchestration and protected Jenkins resources.
- The dedicated secured agent executes test workloads.
- The agent shall not have unauthorized access to controller credentials or protected controller files.
- Existing approved controller-agent security hardening shall be preserved.
- No additional physical machine is required.

---

## 8. Verification and Evidence Rules

Verification classifications:

| Classification | Meaning |
|---|---|
| Verified | The specified behaviour has been demonstrated in the project environment. |
| Pending | Sufficient verification evidence has not been established. |
| Partially verified | Some expected behaviour has been demonstrated, but not all. |
| Not applicable | The requirement does not apply to the approved configuration. |
| Not verifiable | The current environment cannot demonstrate the specified physical behaviour. |
| Documented | The behaviour is described by an official technical source. |
| Project-defined | The acceptance criterion is established by this project. |

A documented manufacturer specification is not automatically a verified project result.

A successful command publication alone is not sufficient to pass a functional test. The expected observable device behaviour must also be checked.

Evidence may include:

- Tasmota console output.
- MQTT messages and broker logs.
- HTTP request and response details.
- GPIO observer output.
- Emulator logs.
- Python test results.
- Timestamped measurements.
- Configuration and version information.

Evidence should identify the test, related requirement, environment, expected result, actual result, outcome and supporting log or evidence reference.

### 8.1 Functional Verification Summary

| Verification area | Result |
|---|---|
| MQTT ON/OFF commands | Verified |
| HTTP ON/OFF commands | Verified |
| MQTT RESULT and POWER reporting | Verified |
| GPIO25 output behaviour | Verified |
| Cross-interface state consistency | Verified |
| Repeated and sequential commands | Verified |
| Invalid MQTT command handling | Verified |
| Periodic STATE telemetry | Verified |
| TelePeriod persistence | Verified |
| Tasmota restart behaviour | Verified |
| Broker disconnection and recovery | Verified |
| MQTT LWT availability | Verified |
| HTTP Status 0 diagnostics | Verified |
| Fresh emulator process startup | Verified |
| MQTT recovery after Tasmota restart | Verified |
| GPIO observer reconnect behaviour | Verified |
| Unavailable-device MQTT command behaviour | Verified |
| Unavailable-device HTTP behaviour | Verified |
| Invalid HTTP command and unknown endpoint | Verified |
| Virtual Wi-Fi SSID visibility | Verified |

---

## 9. Project Scope

### 9.1 Included

The approved project includes:

- Official Tasmota firmware execution in ESP-EMU.
- MQTT communication and command handling.
- HTTP command execution and diagnostics.
- MQTT RESULT and POWER reporting.
- MQTT LWT availability monitoring.
- Periodic telemetry.
- Virtual GPIO25 output observation.
- Virtual Wi-Fi AP visibility.
- Virtual network connectivity.
- Device restart and recovery.
- Broker disconnection and recovery.
- GPIO observer disconnection and recovery.
- Communication failure handling.
- End-to-end connected-device QA workflows.
- Python and pytest automation.
- Jenkins pipeline execution, reporting and security controls.

### 9.2 Excluded

The following remain outside the approved project scope:

- Physical ESP32 board validation.
- Physical power-cycle testing.
- Physical Wi-Fi RF range, interference or coverage testing.
- Physical GPIO voltage and current measurement.
- Relay contact validation.
- Electrical load testing.
- Heater or cooking-process operation.
- Thermal modelling.
- Physical temperature sensor validation.
- Bluetooth or BLE testing.
- Additional hardware simulators.
- Custom firmware development.
- Home Assistant integration.
- Full production penetration testing or security certification.

### 9.3 Emulator Fidelity Limitation

All test results must be identified as emulator-based.

Passing tests establish only the behaviour supported by the selected firmware, emulator and virtual configuration.

They do not prove identical behaviour on physical ESP32 hardware.

---

## 10. Official Technical References

| ID | Component | Reference |
|---|---|---|
| SRC-001 | Tasmota 16.1.0 release | https://github.com/arendst/Tasmota/releases/tag/v16.1.0 |
| SRC-002 | Tasmota 16.1.0 changelog | https://github.com/arendst/Tasmota/blob/v16.1.0/CHANGELOG.md |
| SRC-003 | Tasmota release configuration | https://github.com/arendst/Tasmota/blob/v16.1.0/tasmota/my_user_config.h |
| SRC-004 | Tasmota commands | https://tasmota.github.io/docs/Commands/ |
| SRC-005 | Tasmota MQTT | https://tasmota.github.io/docs/MQTT/ |
| SRC-006 | Tasmota PowerOnState | https://tasmota.github.io/docs/PowerOnState/ |
| SRC-007 | ESP-EMU 1.6.0 release | https://github.com/espressif/esp-emulator/releases/tag/v1.6.0 |
| SRC-008 | ESP-EMU networking | https://github.com/espressif/esp-emulator/blob/v1.6.0/docs/guides/NETWORKING.md |
| SRC-009 | ESP-EMU host interfaces | https://github.com/espressif/esp-emulator/blob/v1.6.0/docs/guides/HOST-INTERFACES.md |
| SRC-010 | MQTT 3.1.1 specification | https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/ |
| SRC-011 | ESP32 technical reference | https://docs.espressif.com/projects/esp-idf/en/stable/esp32/ |
| SRC-012 | ESP32 datasheet | https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf |

Official documentation describes the relevant product behaviour. Project verification results remain specific to the actual tested environment.

---

## 11. Document Ownership and Change Control

This document replaces the previous separate project-level `SPEC.md` and `REQUIREMENTS.md` baselines.

It is the single authoritative reference for:

- Project technical specifications.
- Approved system configuration.
- Functional requirements FR-01 through FR-24.
- Non-functional requirements NFR-01 through NFR-07.
- CI/CD requirements CICD-01 through CICD-23.
- Project scope and exclusions.
- Verification rules and acceptance criteria.

Any proposed change to the approved architecture, requirements, configuration, scope or acceptance criteria requires explicit project-owner approval.

Existing verified requirements shall not be reopened without a justified defect, regression, new evidence or approved change request.

Detailed QA strategy, test cases, execution results and project progress remain maintained in their dedicated documents and must remain consistent with this baseline.

---

## 12. Baseline Approval

| Item | Status |
|---|---|
| Technical specification consolidated | Approved |
| Requirements consolidated | Approved |
| Functional requirements FR-01–FR-24 | Verified |
| Non-functional requirements defined | Approved |
| CI/CD requirements CICD-01–CICD-23 | Approved |
| Architecture and environment baseline | Approved |
| Scope and exclusions | Approved |
| Change-control rules | Approved |

**Document status: APPROVED AND FROZEN**

**End of Project Specification**
