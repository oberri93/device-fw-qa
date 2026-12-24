

# Phase 1 — Feasibility Investigation and Architecture Approval

**Project:** Virtual Connected-Device Firmware QA  
**Phase:** 1  
**Status:** Completed and formally accepted  
**Acceptance date:** 23 December 2026  
**Previous phase:** Project initiation

---

## 1. Objective

The objective of Phase 1 was to investigate and establish the feasibility of a free, open-source virtual environment capable of executing existing connected-device firmware and exposing the interfaces required for firmware QA without physical hardware.

Phase 1 focused on:

- Identifying a suitable existing firmware target.
- Investigating firmware and emulator compatibility.
- Establishing firmware startup feasibility.
- Investigating network connectivity and HTTP access.
- Establishing MQTT communication feasibility.
- Investigating virtual GPIO output mapping and independent observation.
- Investigating firmware configuration and persistence.
- Identifying technical limitations and project constraints.
- Defining a coherent architecture for project-owner review and approval.

Phase 1 was an investigation and architecture-approval phase.

It was not intended to deliver the maintained environment, complete lifecycle documentation, automated pytest framework, Jenkins pipeline or complete QA test suite.

## 2. Proposed Architecture and Investigation Scope

The investigation resulted in the architecture that was subsequently approved and implemented during Phase 2.

| Component | Selected configuration |
|---|---|
| Firmware | Official, unmodified Tasmota32 16.1.0 |
| Emulator | ESP-EMU 1.6.0 |
| Target architecture | ESP32 Xtensa LX6 |
| Device configuration | Generic ON/OFF smart switch |
| MQTT broker | Eclipse Mosquitto |
| HTTP access | Host port forwarding to emulated device |
| UART | UART0 console over TCP bridge |
| GPIO observation | ESP-EMU co-simulation interface |
| GPIO observer | Python |
| Observed GPIO | GPIO25 |
| Logical OFF output | GPIO25 LOW |
| Logical ON output | GPIO25 HIGH |

### 2.1 Network and Interface Investigation

The investigation established the following network and interface arrangement.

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

UART TCP and co-simulation TCP are separate interfaces with different responsibilities.

### 2.2 MQTT Interface Investigation

The relevant MQTT topics identified for the selected device were:

| Purpose | Topic |
|---|---|
| POWER command | `cmnd/tasmota_000010/POWER` |
| Command result | `stat/tasmota_000010/RESULT` |
| Reported power state | `stat/tasmota_000010/POWER` |
| Telemetry / availability | `tele/tasmota_000010/LWT` |

### 2.3 GPIO Output Investigation

The selected generic smart-switch configuration uses Relay1 mapped to GPIO25.

The intended active-high relationship is:

| Logical state | GPIO25 |
|---|---|
| OFF | LOW |
| ON | HIGH |

The GPIO observation approach uses the emulator's co-simulation interface.

It observes the virtual GPIO pad state. It does not measure physical voltage, relay contacts or appliance load behaviour.

### 2.4 Scope Exclusions

The investigation and resulting approved architecture exclude:

- Thermal models or temperature simulation.
- Virtual temperature sensors.
- Heater or cooking-process simulation.
- Physical relays, heaters or appliance loads.
- Physical voltage or relay-contact validation.
- Physical hardware testing.
- BLE testing.
- Additional emulators or simulators.
- Home Assistant integration.
- Firmware source modifications or custom firmware builds.
- New components or architecture changes without explicit project-owner approval.

The target is a generic ON/OFF smart switch. It must not be represented as a complete physical cooktop or cooking appliance.

## 3. Investigation Evidence and Constraints

Phase 1 established the feasibility of the main architecture components.

The following evidence was available to carry forward into Phase 2.

| Area | Phase 1 finding | Phase 2 treatment |
|---|---|---|
| Firmware | Tasmota32 16.1.0 image inspected and booted | Carry forward firmware and boot evidence |
| Emulator | ESP-EMU 1.6.0 successfully executed the firmware | Consolidate startup procedure |
| Networking | Guest addressing, gateway and host/guest paths investigated | Preserve approved network configuration |
| HTTP | Host forwarding and HTTP status retrieval demonstrated | Consolidate HTTP diagnostic procedure |
| MQTT | Broker connectivity, ON/OFF commands, results and reported state demonstrated | Consolidate MQTT configuration and diagnostics |
| MQTT recovery | Broker interruption, LWT and telemetry recovery investigated | Preserve findings and recovery considerations |
| GPIO | GPIO25 Relay1 mapping and LOW/HIGH transitions observed | Consolidate GPIO observation |
| Python observer | Co-simulation observer connected and monitored GPIO25 | Maintain observer as a project component |
| Persistence | Working image saved and relaunched with persisted configuration | Consolidate image lifecycle procedure |
| Architecture | Firmware, emulator, communication and observation approach selected | Use as frozen Phase 2 baseline |

Existing feasibility evidence was not automatically equivalent to formal Phase 2 milestone acceptance. Phase 2 still had to consolidate procedures, maintain components and perform integrated readiness verification.

The following evidence distinctions must be preserved:

- MQTT results and reported states are firmware-level evidence.
- GPIO observation is independent evidence of the emulated GPIO pad level.
- The GPIO observer does not measure physical voltage or relay contacts.
- HTTP status retrieval does not by itself demonstrate HTTP ON/OFF control.
- Firmware configuration and emulator state persistence must not be treated as interchangeable.
- Emulator behaviour must not be represented as physical hardware behaviour.

## 4. Phase 1 Milestones

The following milestones organize the Phase 1 investigation into a sequential structure.

**Historical status note:** The milestone sequence is a retrospective reconstruction based on the Phase 1 investigation evidence and the activities identified as already accomplished in the approved Phase 2 plan. Phase 1 was formally accepted as a phase; separate historical milestone sign-offs are not claimed.

### Milestone 1.1 — Project Feasibility and Constraints

**Objective:** Establish the project objective, feasibility constraints and boundaries for a virtual connected-device firmware QA environment.

**Investigation activities:**

- Establish the need to validate existing connected-device firmware without physical hardware.
- Identify the need for an open-source virtual execution environment.
- Identify required firmware communication interfaces.
- Identify the need for independent observation of virtual device outputs.
- Establish the free and open-source tooling constraint.
- Distinguish virtual firmware validation from physical appliance validation.
- Identify initial project exclusions and technical constraints.

**Deliverables:**

- Project feasibility objectives.
- Initial scope and constraint record.
- Investigation direction and technical evaluation criteria.

**Exit criteria:**

- Project objective is defined.
- No-physical-hardware constraint is recorded.
- Free and open-source tooling requirement is recorded.
- Required categories of firmware, communication and output observation are identified.
- Initial scope exclusions are documented.

**Status:** Completed as part of the Phase 1 investigation.

### Milestone 1.2 — Firmware and Target Architecture Investigation

**Objective:** Identify a suitable existing firmware image and establish its target architecture and relevance to the intended device scenario.

**Investigation activities:**

- Investigate candidate existing firmware.
- Select Tasmota32 for detailed evaluation.
- Inspect the firmware image.
- Establish the target architecture.
- Investigate relevant firmware capabilities.
- Evaluate the generic ON/OFF smart-switch scenario.
- Identify relevant configuration and interface requirements.
- Distinguish documented firmware capabilities from actual configured behaviour.

**Deliverables:**

- Firmware selection finding.
- Firmware image inspection evidence.
- Target architecture identification.
- Initial firmware suitability assessment.

**Exit criteria:**

- A specific existing firmware target is selected.
- Firmware target architecture is identified.
- Firmware is suitable for investigating the generic ON/OFF device scenario.
- Relevant configuration and communication capabilities are identified.
- Unverified behaviour and limitations are recorded.

**Status:** Completed as part of the Phase 1 investigation.

### Milestone 1.3 — Emulator Selection and Firmware Startup Feasibility

**Objective:** Establish whether the selected firmware can execute in an appropriate open-source ESP32 emulator.

**Investigation activities:**

- Investigate suitable emulator options.
- Select ESP-EMU 1.6.0.
- Investigate relevant ESP-EMU capabilities and launch options.
- Execute Tasmota32 firmware in the emulator.
- Observe firmware startup through UART.
- Investigate emulator runtime behaviour.
- Identify relevant emulation limitations.

**Deliverables:**

- Emulator selection finding.
- Firmware/emulator compatibility evidence.
- Firmware startup evidence.
- Emulator capability and limitation findings.

**Exit criteria:**

- A suitable emulator is selected.
- The selected firmware successfully starts in the emulator.
- The target architecture and emulator relationship are established.
- Relevant emulator interfaces are identified.
- Emulation limitations are documented.

**Status:** Completed as part of the Phase 1 investigation.

### Milestone 1.4 — Network and HTTP Interface Feasibility

**Objective:** Establish whether the emulated firmware can be reached from the host and whether its HTTP interface is usable.

**Investigation activities:**

- Investigate emulator guest networking.
- Establish guest addressing and gateway configuration.
- Investigate host-to-guest network access.
- Establish HTTP host port forwarding.
- Access the Tasmota HTTP service.
- Execute the HTTP `Status 0` query.
- Inspect the HTTP response and returned JSON.
- Identify HTTP command-access considerations.
- Record the relevant network endpoints.

**Deliverables:**

- Network connectivity findings.
- HTTP access and status-query evidence.
- Host/guest network configuration findings.
- HTTP interface investigation record.

**Exit criteria:**

- The emulated device is reachable through the investigated network path.
- HTTP status retrieval is demonstrated.
- The returned response is inspected.
- The host/guest network relationship is documented.
- HTTP diagnostic access is distinguished from unverified HTTP control behaviour.

**Status:** Completed as part of the Phase 1 investigation.

### Milestone 1.5 — MQTT Communication and Control Feasibility

**Objective:** Establish whether the emulated firmware can communicate with a host-side MQTT broker and process ON/OFF commands.

**Investigation activities:**

- Investigate MQTT broker options.
- Select Eclipse Mosquitto.
- Establish host-side broker availability.
- Investigate guest-to-host MQTT connectivity.
- Establish firmware MQTT configuration.
- Identify relevant MQTT command and reporting topics.
- Publish ON/OFF commands.
- Observe firmware command results and reported state.
- Investigate MQTT availability and broker interruption behaviour.
- Investigate recovery and telemetry behaviour.

**Deliverables:**

- MQTT broker selection finding.
- MQTT connectivity evidence.
- MQTT topic identification.
- ON/OFF command and reported-state evidence.
- Availability and recovery findings.

**Exit criteria:**

- A host-side MQTT broker is available.
- The emulated firmware establishes MQTT connectivity.
- Relevant command and reporting topics are identified.
- ON/OFF command handling is demonstrated.
- Firmware result and reported-state publications are observed.
- Availability and interruption considerations are documented.

**Status:** Completed as part of the Phase 1 investigation.

### Milestone 1.6 — GPIO Mapping and Independent Observation Feasibility

**Objective:** Establish whether the firmware output can be mapped to a virtual GPIO and observed independently through the emulator.

**Investigation activities:**

- Investigate the generic device configuration.
- Identify Relay1 and its GPIO assignment.
- Establish GPIO25 as the intended output.
- Investigate the active-high OFF/ON relationship.
- Investigate ESP-EMU co-simulation capabilities.
- Establish feasibility of GPIO watch access.
- Investigate a Python-based observation approach.
- Distinguish GPIO observation from GPIO driving.
- Identify the limitations of virtual GPIO observation.

**Deliverables:**

- Relay1/GPIO25 mapping finding.
- OFF/LOW and ON/HIGH relationship.
- Co-simulation GPIO observation finding.
- Python observer feasibility evidence.
- GPIO observation limitations.

**Exit criteria:**

- The intended output-to-GPIO mapping is identified.
- The emulator provides an interface suitable for virtual GPIO observation.
- Independent observation is distinguished from firmware-reported state.
- GPIO watch access is distinguished from GPIO drive access.
- Physical voltage and relay-contact validation are excluded.

**Status:** Feasibility demonstrated in Phase 1. The maintained observer component and integrated readiness verification were consolidated during Phase 2.

### Milestone 1.7 — Persistence and Environment Lifecycle Feasibility

**Objective:** Investigate firmware configuration persistence and the operational lifecycle considerations relevant to a reproducible virtual environment.

**Investigation activities:**

- Investigate firmware configuration persistence.
- Investigate emulator state-saving behaviour.
- Distinguish factory firmware image and configured working image.
- Investigate working-image save and relaunch behaviour.
- Identify relevant emulator startup and shutdown considerations.
- Identify the UART and co-simulation interface requirements.
- Record lifecycle and persistence limitations.

**Deliverables:**

- Firmware image and persistence findings.
- Factory and working image distinction.
- Emulator lifecycle investigation findings.
- Initial reproducibility considerations.

**Exit criteria:**

- Relevant persistence mechanisms are identified.
- Firmware image roles are distinguished.
- Working-image persistence behaviour is investigated.
- Emulator lifecycle considerations are recorded.
- Remaining procedure-consolidation work is identified for Phase 2.

**Status:** Completed as part of the Phase 1 investigation.

### Milestone 1.8 — Architecture Consolidation and Feasibility Assessment

**Objective:** Consolidate the investigation findings into a technically coherent architecture and document its risks, constraints and limitations.

**Investigation activities:**

- Consolidate the firmware and emulator selection.
- Consolidate the generic ON/OFF device configuration.
- Consolidate the network and communication arrangement.
- Consolidate HTTP and MQTT interface findings.
- Consolidate the UART and co-simulation interfaces.
- Consolidate the GPIO25 output-observation approach.
- Review persistence and lifecycle findings.
- Identify emulator and virtual-hardware limitations.
- Identify scope exclusions.
- Identify remaining implementation work for Phase 2.
- Prepare the architecture and investigation findings for project-owner review.

**Deliverables:**

- Consolidated architecture proposal.
- Network and interface configuration record.
- Feasibility findings.
- Technical limitations and exclusions.
- Phase 1 investigation report.
- Recommendation for Phase 2.

**Exit criteria:**

- The architecture is internally consistent.
- Selected components and their responsibilities are documented.
- Communication and observation interfaces are identified.
- Feasibility conclusions are supported by investigation evidence.
- Technical limitations and exclusions are explicit.
- Remaining implementation work is separated from completed feasibility activities.
- The architecture is ready for project-owner review.

**Status:** Completed as part of the Phase 1 investigation.

### Milestone 1.9 — Architecture Review and Phase 1 Acceptance

**Objective:** Obtain project-owner approval of the proposed architecture and formally close Phase 1.

**Activities:**

- Present the investigation findings.
- Review the proposed firmware and emulator architecture.
- Review communication and output-observation interfaces.
- Review technical limitations and exclusions.
- Resolve architecture decisions required before Phase 2.
- Obtain explicit project-owner architecture approval.
- Record formal Phase 1 acceptance.
- Integrate the accepted Phase 1 work into `master`.
- Create the Phase 1 completion tag.

**Deliverables:**

- Approved architecture.
- Phase 1 acceptance record.
- Merged Phase 1 project baseline.
- Annotated `phase-1-complete` tag.

**Exit criteria:**

- The project owner explicitly approves the architecture.
- Phase 1 is formally accepted.
- Accepted Phase 1 changes are reviewed and merged into `master`.
- The `phase-1-complete` annotated tag identifies the accepted integration point.
- Phase 2 is authorized to proceed using the approved architecture.

**Recorded acceptance:**

- Acceptance date: 23 December 2026.
- Acceptance commit: `87471d4 Record Phase 1 project acceptance`.
- Merge commit: `803ab7ddce5e61add7220f3378dee555b3b8c37c`.
- Annotated tag: `phase-1-complete`.

**Status:** Completed and formally accepted.

## 5. Phase 1 Completion Criteria

Phase 1 was considered complete only when:

1. The feasibility investigation established a suitable firmware and emulator combination.
2. Firmware startup in the emulator was demonstrated.
3. Network and HTTP access feasibility was established.
4. MQTT communication and ON/OFF command handling were demonstrated.
5. GPIO output mapping and independent virtual observation feasibility were established.
6. Relevant persistence and lifecycle considerations were investigated.
7. The architecture and technical limitations were documented.
8. The project owner reviewed and explicitly approved the architecture.
9. Phase 1 was formally accepted.
10. Accepted Phase 1 changes were integrated into `master`.
11. The `phase-1-complete` annotated tag was created.

Phase 1 acceptance is recorded at phase level. The retrospective milestone structure in this document does not imply separate historical milestone approvals.

## 6. Phase 2 Entry Gate

Phase 2 — Environment Implementation and Readiness — was permitted to begin only after:

- The Phase 1 feasibility investigation was completed.
- The selected architecture was documented.
- Technical limitations and exclusions were identified.
- The project owner explicitly approved the architecture.
- Phase 1 was formally accepted.
- Accepted Phase 1 changes were integrated into `master`.

Phase 2 was responsible for making the approved environment reproducible, maintainable, diagnosable and ready for subsequent QA strategy and test design.

Phase 2 was not authorized to change the approved architecture without explicit project-owner approval.

QA strategy and detailed test design remained reserved for Phase 3.

## 7. Project Governance

- Investigation activities must remain within the approved feasibility objective.
- Technical findings must be distinguished from assumptions and proposals.
- Documented firmware capabilities must not be confused with configured capabilities.
- Configured capabilities must not be confused with verified runtime behaviour.
- Emulator observations must not be represented as physical hardware validation.
- Scope exclusions must be documented explicitly.
- Architecture changes require explicit project-owner review and approval.
- The approved architecture becomes the baseline for Phase 2.
- Phase 1 evidence must be preserved and reused where applicable.
- Repository changes must follow the project branch and pull-request review workflow.
- Changes must be reviewed before merging into `master`.
- The annotated Phase 1 completion tag must identify the accepted integration point.

## 8. Phase 1 Status

| Item | Status |
|---|---|
| Project feasibility and constraints | Completed |
| Firmware and target architecture investigation | Completed |
| Emulator selection and startup feasibility | Completed |
| Network and HTTP interface feasibility | Completed |
| MQTT communication and control feasibility | Completed |
| GPIO mapping and observation feasibility | Completed |
| Persistence and lifecycle feasibility | Completed |
| Architecture consolidation | Completed |
| Architecture review and approval | Completed |
| Phase 1 formal acceptance | Completed on 23 December 2026 |
| Phase 1 acceptance commit | `87471d4` |
| Phase 1 merge into `master` | Completed |
| Phase 1 merge commit | `803ab7ddce5e61add7220f3378dee555b3b8c37c` |
| Phase 1 completion tag | `phase-1-complete` |
| Phase 2 authorization | Granted |

**Status interpretation:** Phase 1 was formally completed and accepted. The milestone breakdown is a retrospective organization of the investigation work, not evidence of separate milestone sign-offs.

## 9. Document Control

This document records the Phase 1 investigation scope, milestone sequence, deliverables and completion criteria for the Virtual Connected-Device Firmware QA project.

The milestone structure has been reconstructed from the accepted Phase 1 investigation evidence and the Phase 2 plan's record of completed Phase 1 activities.

The Phase 1 investigation report remains the detailed record of investigation findings and supporting evidence.

This document does not replace the investigation report or the formal Phase 1 acceptance record.

The approved architecture is the baseline carried into Phase 2. Any historical correction must preserve the distinction between work demonstrated during Phase 1 and implementation or verification consolidated during later phases.

---

**End of Phase 1 Plan**
