

# Phase 3 — Requirements, QA Strategy and Test Design

**Project:** Virtual Connected-Device Firmware QA
**Phase:** 3
**Status:** Approved and frozen by the project owner
**Previous phase:** Phase 2 — Environment Implementation and Readiness
**Previous phase status:** Completed and formally accepted on 24 December 2026
**Target duration:** 2–3 working days maximum

---

## 1. Objective

The objective of Phase 3 is to establish an approved, evidence-based requirements and QA test-design baseline for the Virtual Connected-Device Firmware QA project.

Phase 3 builds directly on the completed Phase 1 feasibility investigation and Phase 2 environment implementation.

It will focus only on:

- Identifying and clarifying any remaining requirements.
- Defining test scope and priorities.
- Establishing the QA strategy.
- Organizing the test architecture.
- Designing test conditions and test cases.
- Establishing requirements-to-test traceability.
- Defining test evidence and reporting expectations.
- Obtaining project-owner approval before Phase 4.

Phase 3 must reuse existing approved documentation and evidence. It must not repeat completed feasibility investigations or environment-readiness activities without a specific identified gap.

## 2. Approved Project Baseline

The following architecture and environment were established and accepted in earlier phases. They are carried forward without modification.

| Item | Approved configuration |
|---|---|
| Firmware | Official, unmodified Tasmota32 16.1.0 |
| Emulator | ESP-EMU 1.6.0 |
| Target | ESP32 Xtensa LX6 |
| Device scenario | Generic ON/OFF smart switch |
| MQTT broker | Eclipse Mosquitto |
| GPIO mapping | Relay1 → GPIO25 |
| GPIO observation | Python observer through ESP-EMU co-simulation |
| OFF output | GPIO25 LOW |
| ON output | GPIO25 HIGH |
| MQTT host listener | `127.0.0.1:1883` |
| Guest MQTT endpoint | `10.0.2.1:1883` |
| Guest IP | `10.0.2.2` |
| HTTP host forwarding | `127.0.0.1:18080` → guest port 80 |
| UART TCP bridge | `127.0.0.1:5555` |
| Co-simulation TCP | `127.0.0.1:5590` |

The approved architecture and environment must not be reopened as design decisions during Phase 3.

### 2.1 Scope Boundaries

The project remains limited to virtual ON/OFF device-control and observation.

Excluded:

- Thermal or temperature simulation.
- Virtual temperature sensors.
- Heater or cooking-process simulation.
- Physical appliance loads and hardware.
- Physical voltage or relay-contact validation.
- BLE testing.
- Additional simulators.
- Home Assistant integration.
- Custom firmware development.

GPIO observation represents the virtual GPIO pad state, not physical electrical behaviour.

HTTP Status 0 diagnostics and HTTP ON/OFF control have been manually verified. Automated end-to-end coverage remains part of the Phase 4 implementation scope.

## 3. Accomplished Work — Phase 1 and Phase 2

The following work is already completed. It must be reused rather than repeated.

### 3.1 Phase 1 — Feasibility and Architecture

<badge color="success">Completed and accepted</badge>

| Accomplished work | Existing result |
|---|---|
| Project feasibility investigation | Completed |
| Firmware selection | Tasmota32 16.1.0 selected |
| Emulator selection | ESP-EMU 1.6.0 selected |
| Firmware startup feasibility | Demonstrated |
| Network architecture investigation | Completed |
| HTTP diagnostic feasibility | Demonstrated |
| MQTT communication feasibility | Demonstrated |
| ON/OFF command feasibility | Demonstrated |
| GPIO25 mapping investigation | Completed |
| Independent GPIO observation feasibility | Demonstrated |
| Persistence and lifecycle investigation | Completed |
| Architecture consolidation and review | Approved |

**Acceptance record:**

- Acceptance date: 23 December 2026.
- Acceptance commit: `87471d4`.
- Merge commit: `803ab7ddce5e61add7220f3378dee555b3b8c37c`.
- Annotated tag: `phase-1-complete`.

The detailed investigation remains documented in `docs/phase-1/INVESTIGATION-REPORT.md`.

### 3.2 Phase 2 — Environment Implementation and Readiness

<badge color="success">Completed and accepted</badge>

All six Phase 2 milestones were completed and accepted.

| Accomplished work | Accepted result |
|---|---|
| Environment baseline | Established |
| Firmware and emulator startup | Verified |
| Network and communication readiness | Verified |
| GPIO observation readiness | Verified |
| Environment control and diagnostics | Verified |
| Integrated environment readiness | Verified |

The integrated verification established:

- Tasmota firmware starts successfully in ESP-EMU.
- HTTP `Status 0` returns JSON status information.
- Tasmota publishes corresponding status sections to MQTT independently of the HTTP response.
- MQTT ON/OFF commands are processed.
- MQTT result and reported-state messages are observed.
- The Python observer independently observes GPIO25.
- MQTT ON corresponds to GPIO25 HIGH.
- MQTT OFF corresponds to GPIO25 LOW.
- Controlled emulator shutdown and restart were demonstrated.

**Important limitations carried forward:**

- HTTP ON/OFF control was manually verified; this does not by itself establish automated end-to-end coverage.
- GPIO observation does not establish physical relay or voltage behaviour.
- Restart success does not establish that every setting or runtime state persists.
- The complete automated pytest end-to-end framework remains reserved for Phase 4.

**Acceptance date:** 24 December 2026.

**Authoritative evidence:**

- `docs/phase-2/PLAN.md`
- `docs/phase-2/INTEGRATED-READINESS.md`
- `docs/phase-2/ENVIRONMENT-LIFECYCLE.md`
- `docs/phase-2/NETWORK-DIAG.md`
- `docs/phase-2/PROGRESS.md`

### 3.3 Work Not to Be Repeated

The following activities are not Phase 3 deliverables:

- Re-selecting firmware or emulator.
- Re-investigating the approved architecture.
- Rebuilding the virtual environment.
- Repeating all Phase 2 startup and network checks.
- Recreating the GPIO observer.
- Repeating accepted integrated-readiness verification.
- Rewriting existing technical documentation without a specific correction.
- Reopening excluded project features.

Existing evidence may be consulted when necessary to clarify a requirement, but it does not need to be recreated.

## 4. Remaining Phase 3 Work

Only three milestones remain.

### Milestone 3.1 — Requirements Review, Clarification and Approval

**Target duration:** Day 1

**Objective:** Establish a concise, approved requirements baseline using existing evidence.

**Activities:**

- Review the existing Phase 1 and Phase 2 evidence.
- Identify only requirements that have not yet been clearly defined.
- Clarify expected behaviour where evidence is insufficient.
- Define functional and essential non-functional requirements.
- Establish measurable acceptance criteria.
- Identify and record unresolved questions.
- Review requirements with the project owner.
- Obtain approval of the requirements baseline.

Candidate clarification topics, only where needed:

- Initial device state and startup expectations.
- Supported ON/OFF command behaviour.
- MQTT result and reported-state expectations.
- HTTP diagnostics and whether HTTP control should be included.
- Invalid-command handling.
- MQTT disconnection and recovery expectations.
- Restart and persistence expectations.
- GPIO observation and state consistency.

These are topics to clarify, not automatically approved requirements.

**Deliverables:**

- Concise requirements specification.
- Open-question and decision list, if needed.
- Project-owner requirements approval.

**Exit criteria:**

- Required behaviour is clearly stated.
- Requirements have identifiable sources or explicit owner decisions.
- Acceptance criteria are measurable.
- Existing verified behaviour is reused.
- Unsupported assumptions are not presented as facts.
- The project owner approves the requirements baseline.

### Milestone 3.2 — QA Strategy and Test Architecture

**Target duration:** Day 2

**Objective:** Define how the approved requirements will be verified and how the future automated test suite will be organized.

**Activities:**

- Define test scope and priorities.
- Identify relevant QA risks and limitations.
- Define applicable test levels.
- Define functional test modules.
- Define positive, negative and recovery testing expectations.
- Define test preconditions and cleanup principles.
- Define local and Jenkins execution expectations.
- Define HTML and JUnit reporting expectations.
- Define evidence and failure-diagnostic expectations.
- Define Docker evaluation requirements.
- Define DevSecOps and change-based pipeline expectations.

**Proposed test levels:**

| Test level | Scope |
|---|---|
| Unit | Project-owned Python logic |
| Component/interface | Individual project components and interfaces |
| Integration | Interaction between firmware, MQTT, emulator and observer |
| End-to-end | Complete supported ON/OFF workflow |
| Resilience | Relevant interruption and recovery behaviour |

**Proposed functional modules:**

- Device control and reported state.
- MQTT communication.
- HTTP diagnostics and approved HTTP control, if applicable.
- GPIO observation.
- Cross-interface consistency.
- Lifecycle and recovery.

Test levels and functional modules are separate classifications.

**Execution and reporting expectations:**

- One local command to execute the complete E2E workflow.
- One Jenkins build action to execute the same test definitions and logic.
- Human-readable HTML report organized by test level and functional module.
- JUnit output for CI integration.
- Clear pass, fail, blocked and skipped results.
- Useful failure diagnostics and evidence.
- Docker-based test-runner evaluation for portability.
- Appropriate DevSecOps checks.
- Documentation-only changes may skip expensive test execution.
- Code changes and mixed code/documentation changes trigger appropriate validation.
- Manual full-pipeline execution remains available.
- Intentional skips must be visible in Jenkins.

**Deliverables:**

- QA strategy.
- Test scope and priority definition.
- Test architecture and organization.
- Execution and reporting requirements.
- Docker and DevSecOps implementation requirements.

**Exit criteria:**

- Each approved requirement has a verification approach.
- Test levels and functional modules are defined.
- Local and Jenkins execution expectations are consistent.
- Reporting and evidence expectations are clear.
- Docker and DevSecOps requirements are documented.
- The strategy is approved for test design.

### Milestone 3.3 — Test Design, Traceability and Phase 3 Acceptance

**Target duration:** Day 3

**Objective:** Complete the test-design baseline and obtain project-owner acceptance of Phase 3.

**Activities:**

- Derive test conditions from approved requirements.
- Design test cases with clear preconditions, steps and expected results.
- Include applicable positive and negative scenarios.
- Include the supported ON/OFF end-to-end workflow.
- Include relevant interface-consistency and recovery scenarios.
- Define required test evidence.
- Map requirements to test cases.
- Identify uncovered requirements and unnecessary test cases.
- Define report content and evidence expectations.
- Review the complete Phase 3 baseline.
- Resolve review findings.
- Obtain formal project-owner acceptance.

**Minimum test-case information:**

- Test case ID.
- Related requirement ID.
- Test objective.
- Preconditions.
- Test steps.
- Expected results.
- Pass/fail criteria.
- Required evidence.
- Cleanup or postconditions.

**Deliverables:**

- Test condition and test case specifications.
- Requirements-to-test traceability matrix.
- Evidence and reporting specification.
- Phase 3 review and acceptance record.

**Exit criteria:**

- Test cases are based on approved requirements.
- Expected results are measurable.
- Requirements are mapped to test cases or documented verification limitations.
- Evidence expectations are defined.
- Scope and limitations are explicit.
- The complete Phase 3 baseline is reviewed.
- The project owner formally accepts Phase 3.

## 5. Phase 3 Completion Criteria

Phase 3 is complete only when:

1. Requirements are clarified and approved.
2. QA scope and priorities are defined.
3. QA strategy is approved.
4. Test architecture and organization are defined.
5. Test conditions and test cases are designed.
6. Requirements-to-test traceability is established.
7. Evidence and reporting expectations are documented.
8. Phase 4 implementation requirements are clear.
9. The project owner formally accepts Phase 3.

## 6. Phase 4 Entry Gate

Phase 4 — Automated Test Execution and CI/DevSecOps Implementation — may begin only after formal Phase 3 acceptance.

Phase 4 will implement the approved design, including:

- Python and pytest automation.
- Complete local E2E execution.
- Jenkins pipeline execution.
- Shared local and CI test definitions.
- Modular HTML and JUnit reporting.
- Docker test-runner evaluation and implementation if feasible and approved.
- DevSecOps checks.
- Change-based pipeline execution.
- Diagnostics, evidence collection and cleanup.

These are Phase 4 implementation activities. Phase 3 must define their requirements but must not implement them.

## 7. Project Governance

- Preserve the approved Phase 1 architecture.
- Preserve the frozen Phase 2 plan and accepted environment.
- Reuse existing documentation and evidence.
- Do not repeat accepted work without a specific evidence gap.
- Do not introduce new features or architecture changes without explicit approval.
- Distinguish documented capabilities, configured settings and verified runtime behaviour.
- Do not invent expected behaviour.
- Complete each milestone against its exit criteria.
- Keep documentation concise and avoid duplication.
- Do not begin Phase 4 before formal Phase 3 acceptance.
- Follow the established branch, review and merge workflow.

## 8. Phase 3 Status

### 8.1 Accomplished Work

| Area | Status |
|---|---|
| Phase 1 feasibility investigation | Completed and accepted |
| Phase 1 architecture approval | Completed |
| Phase 2 environment implementation | Completed and accepted |
| Phase 2 integrated readiness verification | Completed and accepted |
| Approved architecture and environment baseline | Established |
| Existing technical and readiness evidence | Available |

### 8.2 Remaining Work

| Milestone | Description | Status |
|---|---|---|
| 3.1 | Requirements Review, Clarification and Approval | Completed and approved |
| 3.2 | QA Strategy and Test Architecture | Completed and approved |
| 3.3 | Test Design, Traceability and Phase 3 Acceptance | Completed and accepted |

### 8.3 Current Position

**Phase status:** Phase 3 formally accepted by the project owner on 25 December 2026.

**Execution status:** M3.1, M3.2 and M3.3 completed. Phase 4 automated test execution has not started.

**Outstanding decisions:** NFR-02, NFR-03, NFR-04, CICD-03, CICD-15, CICD-17 and CICD-19 remain unresolved prerequisites for the affected Phase 4 activities.

**Phase 4 authorization:** Authorized to begin, subject to these prerequisites and the approved project scope.

**Acceptance record:** This section records the project owner's formal Phase 3 acceptance.

## 9. Document Control

This document defines the remaining work required to complete Phase 3.

It carries forward the accepted results of Phase 1 and Phase 2 without repeating their activities.

The Phase 1 investigation report and Phase 2 documentation remain the authoritative sources for completed feasibility and environment-readiness evidence.

This plan was explicitly approved and frozen by the project owner and remains the authoritative Phase 3 execution baseline.

Any proposed change to its scope, milestones or exit criteria requires project-owner approval.

---

**End of Phase 3 Plan**
