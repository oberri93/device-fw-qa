# Phase 2 — Environment Implementation and Readiness

**Project:** Virtual Connected-Device Firmware QA  
**Phase:** 2  
**Status:** Approved and frozen  
**Previous phase:** Phase 1 — Feasibility Investigation and Architecture Approval  
**Phase 1 status:** Completed and formally accepted on 23 December 2026

---

## 1. Objective

The objective of Phase 2 is to make the Phase 1-approved virtual firmware environment reproducible, maintainable, diagnosable, and ready for subsequent QA strategy and test design.

Phase 1 already demonstrated the feasibility and core operation of the selected firmware, emulator, networking, MQTT communication, HTTP access, GPIO observation, and persistence mechanisms.

Phase 2 must therefore **carry forward and consolidate existing Phase 1 evidence rather than repeat completed feasibility investigations**.

Phase 2 focuses on environment implementation, lifecycle procedures, reproducibility, and integrated readiness. QA strategy and detailed test design remain reserved for Phase 3.

## 2. Approved Architecture and Frozen Scope

The approved architecture remains unchanged.

| Component | Approved configuration |
|---|---|
| Firmware | Official, unmodified Tasmota32 16.1.0 |
| Emulator | ESP-EMU 1.6.0 |
| Target architecture | ESP32 Xtensa LX6 |
| Device configuration | Generic ON/OFF smart switch |
| MQTT broker | Eclipse Mosquitto |
| HTTP access | Host port forwarding to emulated device |
| UART | UART0 console over TCP bridge |
| GPIO observation | ESP-EMU co-simulation interface |
| GPIO observer | Python observer |
| Observed GPIO | GPIO25 |
| Logical OFF output | GPIO25 LOW |
| Logical ON output | GPIO25 HIGH |

### 2.1 Network baseline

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

| Purpose | Topic |
|---|---|
| POWER command | `cmnd/tasmota_000010/POWER` |
| Command result | `stat/tasmota_000010/RESULT` |
| Reported power state | `stat/tasmota_000010/POWER` |
| Telemetry / availability | `tele/tasmota_000010/LWT` |

### 2.3 Explicit scope exclusions

The following remain outside the approved scope:

- Thermal models or temperature simulation.
- Virtual temperature sensors.
- Heater or cooking-process simulation.
- Physical relays, heaters, or appliance loads.
- Physical voltage or relay-contact validation.
- Firmware source modifications or custom firmware builds.
- Additional emulators or simulators.
- BLE testing.
- Physical hardware testing.
- Home Assistant integration.
- New components or architecture changes without explicit project-owner approval.

The target remains a generic ON/OFF smart switch. It must not be described as a complete cooktop or cooking appliance.

## 3. Phase 1 Evidence Carried Forward

The following activities were already demonstrated during Phase 1 and must not be repeated as fresh feasibility investigations.

| Area | Existing evidence | Phase 2 treatment |
|---|---|---|
| Firmware | Tasmota32 16.1.0 image inspected and booted | Carry forward boot evidence |
| Emulator | ESP-EMU 1.6.0 successfully executed firmware | Carry forward compatibility evidence |
| HTTP | Host forwarding and HTTP status retrieval demonstrated | Carry forward communication evidence |
| Networking | Guest addressing, gateway and host/guest paths investigated | Preserve approved configuration |
| MQTT | Broker connectivity, ON/OFF commands, results and state demonstrated | Carry forward communication evidence |
| MQTT recovery | Broker interruption, LWT and telemetry recovery observed | Preserve findings and diagnostics |
| GPIO | GPIO25 Relay1 mapping and LOW/HIGH transitions observed | Carry forward observation evidence |
| Python observer | Co-simulation observer connected and monitored GPIO25 | Consolidate into a maintained project component |
| Persistence | Working image saved and relaunched with persisted configuration | Consolidate image lifecycle procedure |

Existing evidence is not automatically equivalent to formal milestone acceptance. Each milestone must still satisfy its remaining deliverables and exit criteria.

The following distinctions must be preserved:

- MQTT results and reported state are firmware-level evidence.
- GPIO observation is independent evidence of the emulated GPIO pad level.
- The GPIO observer does not measure physical voltage or relay contacts.
- The complete automated pytest end-to-end framework is not a Phase 2 requirement; its implementation belongs to Phase 4.

## 4. Phase 2 Milestones

The six milestones remain sequential. Existing Phase 1 evidence may be credited when evaluating a milestone, avoiding unnecessary repetition.

### Milestone 2.1 — Environment Baseline

**Objective:** Reconcile the existing implementation and repository against the approved architecture, identify genuine gaps, and establish a reliable baseline record.

**Already accomplished:**

- Repository structure and Git working-tree state inspected.
- Project documentation and approved architecture identified.
- Python, Docker, Docker Compose, ESP-EMU and project Python environment inventoried.
- ESP-EMU 1.6.0 capabilities and relevant launch options inspected.
- Mosquitto container and existing network binding inspected.
- Factory and working firmware images confirmed to exist in the repository.

**Remaining activities:**

- Compare local firmware image SHA256 hashes with the values recorded in `docs/firmware/WORKING-IMAGE.md`.
- Confirm factory and working image roles and handling procedures.
- Reconcile the existing environment inventory with the approved architecture.
- Record only outstanding inconsistencies or missing components.

**Deliverables:**

- Reconciled environment inventory.
- Firmware image integrity verification record.
- Baseline configuration and outstanding-gap record.

**Exit criteria:**

- Approved architecture components are accounted for.
- Relevant installed versions and configurations are recorded.
- Factory and working images are distinguished and their integrity is checked.
- Genuine remaining gaps are documented.
- No unexplained architecture changes are required.

**Execution principle:** Do not repeat tool installation, emulator capability investigation, network discovery, or other baseline checks already completed and documented.

### Milestone 2.2 — Firmware and Emulator Startup

**Objective:** Consolidate the already-demonstrated firmware boot and emulator operation into a reproducible startup and shutdown procedure.

**Already accomplished:**

- Tasmota firmware booted successfully in ESP-EMU.
- UART0 TCP bridge investigated and used.
- Co-simulation TCP interface investigated and used.
- Working-image persistence behaviour demonstrated.

**Remaining activities:**

- Consolidate the authoritative ESP-EMU launch command.
- Ensure the required UART and co-simulation options are both included where required.
- Document the firmware boot verification procedure.
- Document controlled emulator shutdown.
- Document factory and working image separation and handling.

**Deliverables:**

- Reproducible emulator startup procedure.
- Shutdown procedure.
- Firmware boot and interface evidence references.
- Firmware image handling instructions.

**Exit criteria:**

- The documented launch procedure uses the approved working image and configuration.
- UART0 and co-simulation interfaces are correctly configured.
- Firmware boot can be verified using the documented procedure.
- Startup and shutdown procedures are reproducible.
- Factory and working image handling is documented.

### Milestone 2.3 — Network and Communication Readiness

**Objective:** Consolidate the already-demonstrated HTTP and MQTT communication configuration and make it usable through the documented environment procedure.

**Already accomplished:**

- Guest-to-host MQTT connectivity demonstrated.
- Tasmota MQTT connection and ON/OFF command handling demonstrated.
- MQTT result and reported state observed.
- HTTP status retrieval through host forwarding demonstrated.
- Broker interruption and recovery behaviour investigated.

**Remaining activities:**

- Record the authoritative network and communication configuration.
- Consolidate the relevant diagnostic commands and expected observations.
- Ensure the startup procedure uses the approved network configuration.
- Reference the existing Phase 1 evidence rather than repeating the original investigations.

**Deliverables:**

- Consolidated network configuration record.
- MQTT and HTTP diagnostic procedure.
- References to existing communication evidence.

**Exit criteria:**

- Approved network configuration is documented.
- MQTT broker endpoint and guest connectivity configuration are documented.
- MQTT command, result and state evidence is available.
- HTTP status access procedure is documented.
- Relevant communication diagnostics are reproducible.

**Important validation limitation:** MQTT responses and reported states do not independently prove GPIO output changes. That observation is addressed separately in Milestone 2.4.

### Milestone 2.4 — GPIO Observation Readiness

**Objective:** Turn the already-demonstrated GPIO observation mechanism into a reproducible and maintainable project component.

**Already accomplished:**

- ESP-EMU co-simulation interface successfully used.
- Python observer connected to the co-simulation TCP endpoint.
- GPIO25 watch access demonstrated.
- Initial GPIO state and ON/OFF transitions observed.
- LOW/OFF and HIGH/ON mapping demonstrated.

**Remaining activities:**

- Confirm the current location and availability of the Python observer.
- Move it into the appropriate project location if it is still only a temporary `/tmp` script.
- Document required Python dependencies.
- Document observer startup and shutdown.
- Document expected output and known limitations.
- Ensure the emulator startup procedure includes the required co-simulation listener.

**Deliverables:**

- Maintained Python observer component.
- Observer dependency information.
- GPIO observation procedure.
- Existing GPIO evidence references.

**Exit criteria:**

- Observer is available in the project.
- Dependencies and execution instructions are documented.
- Observer connects to the approved co-simulation endpoint.
- GPIO25 can be monitored independently.
- ON/OFF observations agree with the approved mapping.
- Observation limitations are documented.

**Important validation limitation:** The observer reports virtual GPIO pad state, not physical voltage or relay contacts.

### Milestone 2.5 — Environment Control and Diagnostics

**Objective:** Consolidate environment lifecycle, image management, recovery and troubleshooting procedures.

**Already accomplished:**

- Emulator timeout and shutdown behaviour investigated.
- `--save-state` persistence behaviour demonstrated.
- Factory and working image roles established.
- Important UART and co-simulation connectivity failure behaviour investigated.
- The missing `--cosim-tcp` launch option was identified as the cause of a previous observer connection failure.

**Remaining activities:**

- Document the complete startup sequence.
- Document the complete shutdown sequence.
- Document working-image persistence and reset/recovery procedures.
- Ensure the factory baseline is protected from unintended modification.
- Consolidate Mosquitto, emulator, UART and observer diagnostics.
- Document known failure symptoms and recovery steps.
- Include the previously diagnosed co-simulation launch issue in troubleshooting documentation.

**Deliverables:**

- Environment lifecycle procedure.
- Firmware image management and recovery procedure.
- Troubleshooting documentation.
- Consolidated diagnostic commands and expected observations.

**Exit criteria:**

- Startup and shutdown procedures are documented.
- Working-image recovery or reset procedure is documented and verified.
- Factory image is protected from unintended modification.
- Relevant diagnostic procedures are available.
- Known environment failures have documented recovery steps.

### Milestone 2.6 — Integrated Environment Readiness Verification

**Objective:** Perform one controlled integrated verification to establish that the consolidated environment is ready for Phase 3.

This milestone verifies environment readiness. It does not implement the full automated QA framework.

**Activities:**

- Start the environment using the documented procedure.
- Verify firmware boot and UART availability.
- Verify HTTP status access.
- Verify MQTT connectivity and ON/OFF command handling.
- Verify Python observer connectivity.
- Correlate MQTT-reported state with independently observed GPIO25 levels.
- Stop and restart the environment using the documented procedure.
- Collect the final readiness evidence.
- Record limitations and unresolved issues.

**Deliverables:**

- Integrated environment readiness evidence.
- Final lifecycle verification record.
- Consolidated limitations and outstanding issues.
- Phase 2 readiness assessment.

**Exit criteria:**

- Firmware starts successfully using the documented procedure.
- Approved communication interfaces are available.
- HTTP status access is operational.
- MQTT ON/OFF communication is operational.
- Python GPIO observation is operational.
- MQTT-reported state and independent GPIO observations agree.
- The environment can be stopped and restarted using the documented procedures.
- Evidence, limitations and unresolved issues are recorded.
- The project owner reviews and explicitly accepts Phase 2 completion.

## 5. Phase 2 Completion Criteria

Phase 2 is complete only when:

1. All six milestones have satisfied their remaining activities and exit criteria.
2. Existing Phase 1 evidence has been correctly carried forward.
3. Required procedures and project components are available and reproducible.
4. Integrated environment readiness has been verified.
5. Known limitations and unresolved issues are documented.
6. The project owner has reviewed and explicitly accepted Phase 2 completion.

Previously demonstrated Phase 1 behaviour must not be repeated solely to recreate evidence already available and accepted.

## 6. Phase 3 Entry Gate

Phase 3 — QA Strategy and Test Design — must not begin until:

- All Phase 2 milestones have passed.
- Phase 2 evidence and documentation have been reviewed.
- Phase 2 completion criteria have been satisfied.
- The project owner has explicitly accepted Phase 2 completion.

Phase 3 will address QA strategy, test objectives, test conditions, test cases, coverage and test design.

The full automated pytest end-to-end implementation remains reserved for Phase 4.

## 7. Project Governance

- Milestones must be executed sequentially.
- Phase 1 evidence must be reused where it satisfies Phase 2 requirements.
- Evidence must be recorded as remaining work progresses.
- Scope changes require explicit project-owner approval.
- The approved Phase 1 architecture remains frozen.
- No additional simulator, firmware, hardware or feature may be introduced without approval.
- Changes must follow the repository branch and pull-request review workflow.
- Changes must be reviewed before merging into `master`.
- An annotated Git tag must be created only after formal Phase 2 acceptance and integration.

**Proposed Phase 2 completion tag:** `phase-2-environment-ready`

## 8. Current Phase 2 Status

| Item | Status |
|---|---|
| Phase 1 architecture approval | Completed |
| Phase 1 formal acceptance | Completed |
| Phase 1 merge into `master` | Completed |
| Phase 1 completion tag | `phase-1-complete` |
| Phase 2 authorization | Granted on 23 December 2026 |
| Phase 2 technical scope | Frozen |
| Phase 2 plan | Approved and frozen |
| Milestone 2.1 — Environment Baseline | In progress; inventory performed, image integrity reconciliation remains |
| Milestone 2.2 — Firmware and Emulator Startup | Core behaviour demonstrated in Phase 1; procedure consolidation remains |
| Milestone 2.3 — Network and Communication Readiness | Core behaviour demonstrated in Phase 1; configuration consolidation remains |
| Milestone 2.4 — GPIO Observation Readiness | Observation demonstrated in Phase 1; maintained project component and procedure remain |
| Milestone 2.5 — Environment Control and Diagnostics | Partially completed in Phase 1; documentation consolidation and verification remain |
| Milestone 2.6 — Integrated Environment Readiness Verification | Pending |
| Phase 3 | Not authorized to start |

**Status interpretation:** These entries reflect known evidence and outstanding work. They do not constitute formal acceptance of any Phase 2 milestone. Milestone completion must be explicitly assessed against its exit criteria.

## 9. Document Control

This document defines the controlled execution plan for Phase 2 of the Virtual Connected-Device Firmware QA project.

The Phase 2 architecture, scope and milestone order remain frozen following project-owner approval.

Any subsequent modification to this approved plan requires review and explicit project-owner authorization.

---

**End of Phase 2 Plan**
