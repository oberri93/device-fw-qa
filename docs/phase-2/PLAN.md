# Phase 2 — Environment Implementation and Readiness

**Project:** Virtual Connected-Device Firmware QA
**Phase:** 2
**Status:** Awaiting plan review and approval
**Previous phase:** Phase 1 — Feasibility Investigation and Architecture Approval
**Phase 1 status:** Completed and formally accepted on 23 December 2026

---

## 1. Objective

The objective of Phase 2 is to implement, configure, and verify a reproducible virtual firmware test environment based strictly on the architecture approved during Phase 1.

This phase focuses on environment implementation and readiness. It does not include the development of a complete QA strategy or detailed test design; those activities belong to Phase 3.

The environment must support controlled ON/OFF firmware operation and independent observation of the virtual GPIO output, alongside the required communication and diagnostic interfaces.

## 2. Approved Architecture and Frozen Scope

The following architecture and components are the approved baseline for Phase 2.

| Component | Approved configuration |
|---|---|
| Firmware | Official, unmodified Tasmota32 16.1.0 |
| Emulator | ESP-EMU 1.6.0 |
| Target architecture | ESP32 Xtensa LX6 |
| Device configuration | Generic ON/OFF smart switch |
| MQTT broker | Eclipse Mosquitto |
| MQTT communication | Host-to-emulated-device communication |
| HTTP access | Host port forwarding to the emulated device |
| UART | UART0 console over TCP bridge |
| GPIO observation | ESP-EMU co-simulation interface |
| GPIO observer | Python observer |
| Observed GPIO | GPIO25 |
| Logical OFF output | GPIO25 LOW |
| Logical ON output | GPIO25 HIGH |

### 2.1 Network baseline

The approved network configuration is:

| Item | Address / port |
|---|---|
| Virtual network | `10.0.2.0/24` |
| Virtual gateway | `10.0.2.1` |
| Tasmota guest IP | `10.0.2.2` |
| MQTT host listener | `127.0.0.1:1883` |
| MQTT endpoint from guest | `10.0.2.1:1883` |
| HTTP host forwarding | `127.0.0.1:18080` → guest port `80` |
| UART TCP bridge | `127.0.0.1:5555` |
| Co-simulation TCP listener | `127.0.0.1:5590` |

### 2.2 MQTT topics

The following Tasmota topic patterns are part of the approved communication baseline:

| Purpose | Topic |
|---|---|
| POWER command | `cmnd/tasmota_000010/POWER` |
| Command result | `stat/tasmota_000010/RESULT` |
| Reported power state | `stat/tasmota_000010/POWER` |
| Telemetry / availability | `tele/tasmota_000010/LWT` |

### 2.3 Explicit scope exclusions

The following are outside the approved Phase 2 scope:

- Thermal models or temperature simulation.
- Virtual temperature sensors.
- Heater or cooking-process simulation.
- Physical relays, heaters, or appliance loads.
- Physical voltage or relay-contact validation.
- Additional firmware or firmware source modifications.
- Additional emulators or simulators.
- BLE testing.
- Physical hardware testing.
- New components or architecture changes without explicit project-owner approval.

The target remains a generic ON/OFF smart switch. It must not be described as a complete cooktop or cooking appliance.

## 3. Phase 2 Milestones

Phase 2 consists of six sequential milestones. Each milestone must be completed and its exit criteria verified before proceeding to the next milestone.

### Milestone 2.1 — Environment Baseline

**Objective:** Inspect the existing project and environment to establish the actual implementation baseline before making changes.

**Activities:**
- Inspect the repository structure and current Git state.
- Review existing project documentation and Phase 1 architecture decisions.
- Inspect the installed ESP-EMU version and available configuration.
- Verify the Tasmota firmware image and its handling.
- Inspect the Python environment and observer dependencies.
- Inspect the Mosquitto container and host networking configuration.
- Review existing UART, HTTP forwarding, MQTT, and co-simulation configurations.
- Identify missing components, configuration gaps, and environment inconsistencies.
- Record the verified baseline and implementation gaps.

**Deliverables:**
- Environment inventory.
- Verified component versions.
- Baseline configuration record.
- Identified gaps and proposed corrective actions.

**Exit criteria:**
- All approved architecture components have been identified.
- Installed versions and relevant configurations have been verified.
- Firmware image handling is understood.
- Dependencies and missing configuration are documented.
- No unexplained architecture changes are required.

### Milestone 2.2 — Firmware and Emulator Startup

**Objective:** Establish a reliable and repeatable firmware startup and shutdown procedure.

**Activities:**
- Configure ESP-EMU startup using the approved Tasmota firmware image.
- Verify the required emulator launch options.
- Enable the UART TCP bridge using the approved endpoint.
- Enable the co-simulation TCP interface using the approved endpoint.
- Verify firmware boot through the UART console.
- Establish a controlled emulator shutdown procedure.
- Verify the handling of the working firmware image.
- Keep the factory firmware image separate from the working image.

**Deliverables:**
- Documented emulator startup procedure.
- Documented shutdown procedure.
- Firmware boot evidence.
- Verified UART and co-simulation interface availability.

**Exit criteria:**
- Tasmota boots successfully in ESP-EMU.
- UART console access is available.
- The co-simulation interface is available.
- Startup and shutdown procedures are repeatable.
- Firmware image handling is documented and understood.

### Milestone 2.3 — Network and Communication Readiness

**Objective:** Verify the communication paths between the emulated firmware and host services.

**Activities:**
- Verify the virtual network configuration.
- Verify guest-to-host MQTT connectivity.
- Verify Mosquitto availability and listener configuration.
- Verify Tasmota MQTT connection and availability.
- Publish ON/OFF commands through MQTT.
- Observe firmware command results and reported power state.
- Verify HTTP status access through the configured host forwarding.
- Document the communication paths and relevant diagnostic commands.

**Deliverables:**
- Verified MQTT communication.
- Verified HTTP status access.
- Communication evidence and diagnostic notes.
- Documented network configuration.

**Exit criteria:**
- Tasmota connects successfully to Mosquitto.
- MQTT commands reach the firmware.
- Firmware command results and reported states are observable.
- HTTP status information is accessible from the host.
- The network and communication paths are understood.

**Important validation limitation:** MQTT command responses and reported states provide firmware-level evidence. They do not independently prove that GPIO25 changed. GPIO observation is verified separately in Milestone 2.4.

### Milestone 2.4 — GPIO Observation Readiness

**Objective:** Establish independent observation of the virtual GPIO25 output using the approved ESP-EMU co-simulation interface and Python observer.

**Activities:**
- Verify that ESP-EMU exposes the co-simulation TCP listener.
- Verify Python observer connectivity to `127.0.0.1:5590`.
- Verify the observer can request GPIO25 watch access.
- Capture the initial GPIO25 level.
- Issue ON and OFF commands through the approved MQTT path.
- Observe GPIO25 transitions independently.
- Correlate observed GPIO levels with the logical device state.
- Record the observation results and any limitations.

**Deliverables:**
- Verified Python observer.
- GPIO25 observation evidence.
- ON/OFF transition evidence.
- Documented GPIO observation procedure.

**Exit criteria:**
- The Python observer connects successfully to the co-simulation interface.
- GPIO25 can be monitored.
- The initial GPIO level is observable.
- ON and OFF transitions are independently observed.
- Observed levels agree with the approved logical mapping:
  - OFF = LOW
  - ON = HIGH

**Important validation limitation:** The observer reports the virtual GPIO pad state. It does not measure physical voltage or relay contacts.

### Milestone 2.5 — Environment Control and Diagnostics

**Objective:** Establish reliable environment control, recovery, and diagnostic procedures.

**Activities:**
- Document the complete environment startup sequence.
- Document the complete environment shutdown sequence.
- Verify the working firmware image and factory image remain separate.
- Verify the approved firmware state persistence mechanism.
- Establish a repeatable working-image reset or recovery procedure.
- Document the relevant emulator, MQTT, UART, and Python observer diagnostics.
- Document known startup and connectivity failure symptoms.
- Verify the documented recovery procedures where applicable.

**Deliverables:**
- Environment lifecycle procedure.
- Firmware image management procedure.
- Recovery and reset procedure.
- Troubleshooting and diagnostics documentation.

**Exit criteria:**
- Startup and shutdown procedures are documented and verified.
- The working image can be recovered or reset using the documented procedure.
- The factory image is protected from unintended modification.
- Relevant diagnostic procedures are documented.
- Common environment failures have documented recovery steps.

### Milestone 2.6 — Integrated Environment Readiness Verification

**Objective:** Verify that all approved environment components work together as a reproducible virtual firmware QA environment.

**Activities:**
- Start the complete environment using the documented procedure.
- Verify successful firmware boot.
- Verify UART console access.
- Verify MQTT connectivity and command handling.
- Verify HTTP status access.
- Verify co-simulation interface availability.
- Verify Python observer connectivity.
- Execute ON/OFF commands through MQTT.
- Correlate firmware-reported MQTT state with independently observed GPIO25 levels.
- Repeat the environment startup and verification sequence.
- Collect and organize the final readiness evidence.
- Record known limitations and unresolved issues.
- Prepare the Phase 2 readiness assessment.

**Deliverables:**
- Integrated environment verification evidence.
- Verified environment lifecycle procedure.
- Consolidated readiness assessment.
- List of known limitations and outstanding issues.

**Exit criteria:**
- All approved environment interfaces are operational.
- Firmware boot is repeatable.
- MQTT communication is verified.
- HTTP status access is verified.
- UART access is verified.
- Co-simulation and Python GPIO observation are verified.
- ON/OFF operation is observed through both MQTT and GPIO evidence.
- The complete environment can be started and verified repeatedly.
- Limitations and outstanding issues are documented.
- The project owner reviews and accepts the Phase 2 results.

## 4. Phase 2 Completion Criteria

Phase 2 is considered complete only when:

1. All six milestones have been completed.
2. Every milestone's exit criteria have been verified.
3. Required implementation and verification evidence has been recorded.
4. Environment setup, operation, shutdown, and recovery procedures are documented.
5. Known limitations and unresolved issues are clearly documented.
6. The project owner has reviewed and explicitly accepted the Phase 2 deliverables.

Completion must not be declared solely because the firmware boots or MQTT communication works.

## 5. Phase 3 Entry Gate

Phase 3 — QA Strategy and Test Design — must not begin until:

- All Phase 2 milestones have passed.
- Phase 2 evidence and documentation have been reviewed.
- Phase 2 exit criteria have been satisfied.
- The project owner has explicitly accepted Phase 2 completion.

Phase 3 will address QA strategy, test objectives, test conditions, test cases, coverage, and test design. These activities are intentionally excluded from the current Phase 2 implementation work.

## 6. Project Governance

- Milestones must be executed sequentially.
- Evidence must be recorded as work progresses.
- Scope changes require explicit project-owner approval.
- The approved Phase 1 architecture remains the technical baseline.
- No additional simulator, firmware, hardware, or feature may be introduced without approval.
- Changes must follow the repository's branch and pull-request review workflow.
- Changes must be reviewed before merging into `master`.
- An annotated Git tag must be created only after formal Phase 2 acceptance and integration.

**Proposed Phase 2 completion tag:** `phase-2-environment-ready`

## 7. Current Phase 2 Status

| Item | Status |
|---|---|
| Phase 1 architecture approval | Completed |
| Phase 1 formal acceptance | Completed |
| Phase 1 merge into `master` | Completed |
| Phase 1 completion tag | `phase-1-complete` |
| Phase 2 authorization | Granted on 23 December 2026 |
| Phase 2 technical scope | Frozen |
| Phase 2 plan | Awaiting review and approval |
| Milestone 2.1 — Environment Baseline | Not started |
| Milestone 2.2 — Firmware and Emulator Startup | Not started |
| Milestone 2.3 — Network and Communication Readiness | Not started |
| Milestone 2.4 — GPIO Observation Readiness | Not started |
| Milestone 2.5 — Environment Control and Diagnostics | Not started |
| Milestone 2.6 — Integrated Environment Readiness Verification | Not started |
| Phase 3 | Not authorized to start |

## 8. Document Control

This document defines the planned execution of Phase 2 for the Virtual Connected-Device Firmware QA project.

Once reviewed and explicitly approved by the project owner, it becomes the controlled Phase 2 execution plan.

Any subsequent modification to the approved plan must be reviewed and explicitly authorized by the project owner.

---

**End of Phase 2 Plan**
