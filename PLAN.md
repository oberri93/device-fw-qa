# Virtual Connected-Device Firmware QA — Project Plan

**Project:** Virtual Connected-Device Firmware QA  
**System under test:** Tasmota32-based virtual ON/OFF device (cooktop representation)  
**Document:** Project-wide plan  
**Status:** Phase 1 and Phase 2 completed and accepted; Phase 2 Git integration pending  
**Last updated:** 24 December 2026

---

## 1. Purpose

This document defines the project-wide scope, approved system architecture, five-phase roadmap, governance, and intended final QA deliverable.

The project demonstrates a professional, evidence-based firmware QA process for an existing connected-device firmware image running in a virtual environment.

The device is represented as a simple ON/OFF smart switch. It is not a thermal or cooking simulation. The project focuses on firmware behaviour, HTTP and MQTT communication, output-state observation, integration, end-to-end verification, automation, DevSecOps, and reproducible reporting.

The final objective is a portable workflow that can be started locally with one command or from Jenkins with one click, executes the approved test suites, and produces a modular HTML test report together with machine-readable results and diagnostic evidence.

## 2. Approved system under test and architecture

### 2.1 Firmware and device representation

- Firmware: official, unmodified Tasmota32 16.1.0.
- Target architecture: ESP32 Xtensa LX6.
- Emulator: ESP-EMU 1.6.0.
- Device configuration: generic ON/OFF smart switch.
- Relay1 is mapped to GPIO25.
- Logical OFF corresponds to GPIO25 LOW.
- Logical ON corresponds to GPIO25 HIGH.

The virtual device represents only a controllable ON/OFF output. It does not model heating, temperature, cooking, or a physical appliance load.

### 2.2 Environment and communication

The approved environment consists of:

- ESP-EMU 1.6.0 executing the Tasmota32 firmware.
- Eclipse Mosquitto as the MQTT broker.
- Tasmota HTTP interface exposed through the approved host forwarding.
- Tasmota MQTT command and telemetry interfaces.
- ESP-EMU co-simulation TCP interface for GPIO observation.
- Python GPIO observer, which monitors GPIO25 and does not drive it.
- Python and pytest for project QA automation.

Approved network baseline:

| Item | Address / port |
|---|---|
| Virtual network | `10.0.2.0/24` |
| Virtual gateway | `10.0.2.1` |
| Tasmota guest IP | `10.0.2.2` |
| MQTT host listener | `127.0.0.1:1883` |
| MQTT endpoint from guest | `10.0.2.1:1883` |
| HTTP host forwarding | `127.0.0.1:18080` to guest port `80` |
| UART TCP bridge | `127.0.0.1:5555` |
| Co-simulation TCP listener | `127.0.0.1:5590` |

Principal MQTT topics:

| Purpose | Topic |
|---|---|
| POWER command | `cmnd/tasmota_000010/POWER` |
| Command result | `stat/tasmota_000010/RESULT` |
| Reported power state | `stat/tasmota_000010/POWER` |
| Availability | `tele/tasmota_000010/LWT` |

The Python observer reports the virtual GPIO pad state. It does not measure physical voltage, relay contacts, current, or appliance load.

### 2.3 Scope exclusions

The following are excluded from the approved architecture unless the project owner explicitly approves a scope change:

- Physical ESP32 hardware or physical appliance hardware.
- Physical relay, heater, voltage, current, or load validation.
- Thermal model, temperature simulation, or virtual temperature sensor.
- Cooking modes, temperature regulation, or cooking-process behaviour.
- Bluetooth or BLE testing.
- Wi-Fi RF performance testing.
- Additional firmware platforms or emulators.
- Home Assistant integration.
- Tasmota firmware source modification or custom firmware development.

The approved Phase 2 architecture and its exclusions remain authoritative. This project-wide plan does not authorize changes to them.

## 3. Evidence-based requirements policy

The project must not invent firmware capabilities, requirements, expected results, or acceptance criteria.

Requirements discovery and specification take place in Phase 3, before detailed test-case design and automation implementation.

### 3.1 Sources of requirements

Relevant product behaviour must be established from appropriate evidence, including:

1. Official Tasmota documentation applicable to the firmware version and feature.
2. The actual configured firmware settings and device configuration.
3. Verified observations from the approved firmware and virtual environment.
4. Explicit project-owner decisions defining the intended behaviour of this project.

These sources have different roles. Documentation describes supported behaviour; configuration establishes which options are enabled; execution evidence establishes what was observed in this environment; project-owner decisions establish the project's intended scope and acceptance expectations.

A documented firmware capability must not be treated as enabled unless the configuration or other evidence confirms it.

### 3.2 Requirement classification

Phase 3 must distinguish at least:

- Product/firmware requirements: expected externally observable device behaviour.
- Interface requirements: HTTP and MQTT behaviour.
- Output-observation requirements: GPIO25 mapping and observed state.
- Environment requirements: emulator, broker, network and observer prerequisites.
- Test-automation requirements: execution, synchronization, timeouts, evidence and reporting.
- CI/DevSecOps requirements: pipeline behaviour, security checks and quality gates.

### 3.3 Requirement records and traceability

Each approved requirement should have:

- Unique identifier.
- Clear, testable statement.
- Requirement category.
- Source, rationale, or evidence reference.
- Priority.
- Preconditions and applicable configuration.
- Verification method.
- Measurable acceptance criteria.
- Linked test case identifiers.
- Review and approval status.

Unverified behaviour, ambiguous documentation, and unresolved decisions must be recorded as open questions or assumptions requiring resolution. They must not be silently converted into requirements.

No requirement is considered baselined until it has been reviewed and approved by the project owner.

## 4. Project phases

The project follows five sequential phases. Each phase has defined objectives, deliverables, and exit criteria. A subsequent phase must not start until the preceding phase has met its exit criteria and has been formally accepted.

### Phase 1 — Feasibility Investigation and Architecture Approval

**Objective**

Establish whether the selected existing firmware and virtual environment can support the intended hardware-free connected-device QA project.

**Activities**

- Investigate firmware and emulator feasibility.
- Verify firmware execution and startup.
- Investigate HTTP and MQTT access.
- Verify ON/OFF control behaviour.
- Investigate GPIO25 configuration and independent observation.
- Evaluate Python observer feasibility.
- Identify architectural limitations and risks.
- Define and approve the architecture and scope.

**Deliverables**

- Phase 1 investigation report.
- Approved architecture and scope boundaries.
- Technical feasibility evidence.
- Documented decisions, limitations, and exclusions.

**Exit criteria**

- Firmware and emulator feasibility demonstrated.
- Required communication and GPIO observation paths demonstrated.
- Material limitations documented.
- Architecture and project scope explicitly approved.

**Status:** Completed and formally accepted on 23 December 2026.

### Phase 2 — Environment Implementation and Readiness

**Objective**

Implement, document, and verify the approved virtual environment so it is ready for QA strategy and test design.

**Activities**

- Establish the host environment baseline.
- Prepare and verify the configured firmware image.
- Configure and start ESP-EMU.
- Establish MQTT and HTTP connectivity.
- Verify GPIO25 observation using the Python observer.
- Establish lifecycle, diagnostics, and restart procedures.
- Perform integrated readiness verification.

**Deliverables**

- Working virtual firmware environment.
- Configured firmware image and integrity record.
- Environment lifecycle documentation.
- Network and communication diagnostics.
- GPIO observer implementation and documentation.
- Integrated readiness evidence and acceptance record.

**Exit criteria**

- All approved Phase 2 milestones completed and accepted.
- Firmware starts in the approved emulator.
- HTTP and MQTT connectivity verified.
- ON/OFF command and reported-state behaviour verified.
- GPIO25 observation verified and correlated with device state.
- Environment shutdown and restart verified.
- Limitations and readiness evidence documented and reviewed.

**Status:** All six milestones completed and formally accepted on 24 December 2026. Final Git integration remains pending.

The detailed execution plan is `docs/phase-2/PLAN.md`. It is approved and frozen. This project-wide plan does not replace or modify it.

### Phase 3 — Requirements Discovery, QA Strategy and Test Design

**Objective**

Discover relevant, evidenced Tasmota behaviour; establish and approve requirements; then design the QA strategy, test cases, traceability, and automation architecture.

**Mandatory sequence**

1. Review official Tasmota documentation relevant to the configured firmware and interfaces.
2. Inspect the actual working firmware configuration and relevant settings.
3. Identify behaviours already verified in Phase 1 and Phase 2.
4. Perform only the additional controlled observations needed to resolve requirements questions, without changing the frozen architecture.
5. Separate confirmed behaviour, configured behaviour, observed behaviour, project decisions, assumptions, and open questions.
6. Draft and review the requirements specification.
7. Define measurable acceptance criteria and obtain project-owner approval of the requirements baseline.
8. Define QA strategy and test levels.
9. Design test scenarios and detailed test cases.
10. Establish requirements-to-test traceability.
11. Design the Python/pytest framework and the local/CI execution workflow.
12. Define Docker portability, Jenkins, DevSecOps, reporting, evidence retention, and change-based pipeline triggering.
13. Review and formally accept the Phase 3 deliverables.

**Candidate areas for requirements discovery**

These are investigation areas, not pre-approved requirements:

- Startup and initial power state.
- ON/OFF command handling.
- HTTP command and status behaviour.
- MQTT command, result, reported state, and availability behaviour.
- Relay1/GPIO25 mapping and output transitions.
- Consistency between command, reported state, and GPIO observation.
- Invalid or unsupported commands and error handling.
- Communication interruption and recovery.
- Repeated operations and state consistency.
- Configuration and restart behaviour.
- Test automation, report generation, and CI execution expectations.

The final requirement set must be based on evidence and approved scope. Tasmota features that are unsupported by the current configuration or irrelevant to the project must not be added merely because the firmware offers them.

**Test levels to define**

- Unit tests for project-owned Python utilities and test-framework logic.
- Component/interface tests for individual HTTP, MQTT, and GPIO-observer interactions.
- Integration tests for interactions between device, interfaces, broker, and GPIO observation.
- End-to-end tests for complete device-control workflows through the approved virtual environment.
- Resilience tests for approved interruption, recovery, restart, and repeated-operation scenarios.

The test level and functional module are separate classifications. For example, MQTT may have component, integration, and E2E tests.

**Planned deliverables**

- Evidence-based requirements specification.
- Open-questions and assumptions register.
- Approved acceptance criteria.
- QA strategy and test-level definitions.
- Test scenarios and detailed test cases.
- Requirements-to-test traceability matrix.
- Test data, preconditions, and execution procedures.
- Python/pytest automation architecture.
- Local and Jenkins workflow design.
- Docker test-runner design.
- DevSecOps and security-gate design.
- Modular HTML/JUnit reporting design.
- CI change-classification and trigger policy.

**Exit criteria**

- Relevant firmware behaviour investigated using identified sources and evidence.
- Requirements distinguish documented, configured, observed, and owner-defined behaviour.
- Open questions and unresolved assumptions are visible.
- Requirements and acceptance criteria formally approved.
- Test cases reviewed and traceable to approved requirements.
- Unit, component, integration, E2E, and resilience scopes defined.
- Automation, Docker, Jenkins, DevSecOps, reporting, and trigger designs reviewed.
- Phase 3 deliverables formally accepted.

### Phase 4 — Automated Test Execution and CI/DevSecOps Implementation

**Objective**

Implement and execute the approved test suite through a portable, repeatable workflow that can be launched locally with one command or in Jenkins with one click.

**4.1 Test framework and organization**

Implement the approved Python/pytest framework. The test suite should be organized by test level and functional module, keeping those classifications distinct.

A candidate structure, to be finalized in Phase 3, is:

```text
tests/
├── unit/
├── component/
│   ├── test_http.py
│   ├── test_mqtt.py
│   └── test_gpio_observer.py
├── integration/
│   ├── test_http_device.py
│   ├── test_mqtt_device.py
│   ├── test_gpio_device.py
│   └── test_state_consistency.py
├── e2e/
│   ├── test_on_workflow.py
│   ├── test_off_workflow.py
│   └── test_complete_workflow.py
└── resilience/
    ├── test_communication_recovery.py
    ├── test_repeated_operations.py
    └── test_restart.py
```

This is a proposed organization, not a declaration that these test cases or behaviours have already been approved.

Unit tests apply to project-owned Python code and test tooling. The project does not claim to unit-test the internal Tasmota firmware source.

**4.2 Complete E2E workflow**

The principal E2E objective is to verify the complete approved command-to-output behaviour.

A representative workflow, subject to Phase 3 requirements approval, is:

- Establish a known and verified initial state.
- Issue an ON command through the selected supported interface.
- Verify the appropriate command result and reported device state.
- Verify GPIO25 is observed HIGH within the defined timeout.
- Issue an OFF command.
- Verify the appropriate command result and reported device state.
- Verify GPIO25 is observed LOW within the defined timeout.
- Correlate observations to the correct command and test execution.
- Capture evidence and report failures with useful diagnostics.

The suite must not pass merely because a command was transmitted. It must verify the approved observable outcomes. Synchronization, stale-message protection, correlation, and timeouts must be designed explicitly.

**4.3 One-command and one-click execution**

Provide one documented local entry point, with `make e2e` or an equivalent script such as `./run-e2e.sh`, selected during implementation.

The entry point should:

- Check prerequisites.
- Prepare or validate required services.
- Avoid starting duplicate services.
- Wait for readiness using bounded timeouts.
- Start and manage the GPIO observer as required.
- Execute the approved test suites.
- Generate reports and preserve diagnostic evidence on failure.
- Return a meaningful non-zero exit code when mandatory checks fail.
- Clean up only resources it started.

Jenkins must invoke the same test entry point and test definitions. Local and CI execution must not maintain separate implementations of the test logic.

**4.4 Docker portability**

Build a versioned Docker image for the Python test runner and its pinned dependencies.

Evaluate Docker Compose for coordinating supporting services where appropriate.

The existing ESP-EMU co-simulation and host-network arrangement must be validated before deciding whether ESP-EMU itself should be containerized. Containerizing the entire environment is an investigation, not an assumption or a prerequisite. Preserve the verified host-based emulator arrangement if it is the most reliable supported approach.

The objective is reproducible test execution across the developer machine and Jenkins agent, with documented prerequisites and known portability limitations.

**4.5 Jenkins CI pipeline**

Implement a Jenkins pipeline that:

- Checks out the reviewed branch or pull request.
- Classifies changed files.
- Runs the applicable security and quality checks.
- Builds or retrieves the approved test-runner image.
- Executes unit, component, integration, E2E, and required resilience tests.
- Publishes JUnit results.
- Publishes the modular HTML report.
- Archives logs and relevant diagnostic evidence.
- Returns a clear build result and preserves reports when tests fail.

The full required regression workflow must be executable with one click in Jenkins.

**4.6 DevSecOps**

Integrate security checks into the pipeline with documented tools, scope, and failure policies. Candidate control areas include:

- Secret scanning.
- Python dependency vulnerability scanning.
- Static code-quality and security checks.
- Docker image vulnerability scanning.
- Review of dependency and image provenance where practical.

A security tool running without an enforced and documented policy is not sufficient. Phase 3 must define which findings fail the build, which are warnings, and how exceptions are reviewed.

**4.7 Modular test reporting**

Generate one HTML report dashboard divided by test level and functional module.

The dashboard should summarize overall results and link to detailed module results. Each module report should include, where applicable:

- Test case identifiers and descriptions.
- Passed, failed, skipped, and error counts.
- Expected and actual results.
- Execution duration.
- Failure details and logs.
- Relevant HTTP, MQTT, firmware-status, and GPIO-observer evidence.
- Links to supporting artifacts.

The report must distinguish test levels (unit, component, integration, E2E, resilience) from functional modules (HTTP, MQTT, GPIO, device state, and cross-interface behaviour).

Publish JUnit XML separately for Jenkins test history and trends. HTML and JUnit results must be retained when a test stage fails, wherever the pipeline can generate them.

**4.8 Change-based CI triggering**

Documentation-only changes should not trigger expensive test execution when all changed files are classified as documentation-only.

Changes to source code, tests, firmware/configuration, dependencies, Docker/Compose definitions, Jenkins pipeline code, or security configuration must trigger the applicable validation. Mixed documentation and implementation changes must trigger validation.

The pipeline must:

- Classify the complete change set, not just one changed file.
- Use an explicit, reviewable path-classification policy.
- Clearly show intentional skips in Jenkins.
- Support a manual full-validation override.
- Be tested against representative documentation-only, code-only, infrastructure-only, security-only, and mixed changes.

Skipping test execution must not bypass required Git review or repository protections.

**Phase 4 exit criteria**

- Approved tests implemented and traceable to requirements.
- Complete ON/OFF E2E workflow verified against HTTP/MQTT and GPIO25 observations as required by the approved test design.
- One local command executes the approved workflow.
- Jenkins one-click execution invokes the same entry point and test definitions.
- Docker test-runner image is reproducible and its limitations documented.
- Modular HTML dashboard and detailed module reports generated and published.
- JUnit results published to Jenkins.
- Mandatory DevSecOps checks execute and enforce documented policies.
- Documentation-only changes skip test execution correctly; relevant implementation changes trigger validation.
- Failures return meaningful status and preserve available reports and diagnostics.
- Required suites have been executed, reviewed, and dispositioned.
- Phase 4 deliverables formally accepted.

### Phase 5 — Final QA Assessment

**Objective**

Assess the firmware against the approved requirements and evaluate the quality and reproducibility of the complete QA workflow.

**Activities**

- Review requirements coverage and test traceability.
- Review unit, component, integration, E2E, and resilience results.
- Review modular HTML and JUnit reports.
- Review defects, unresolved failures, and retest evidence.
- Assess communication, output-state consistency, and recovery results.
- Review security-check results and documented exceptions.
- Demonstrate the local one-command workflow.
- Demonstrate Jenkins one-click execution.
- Verify reproducibility from a clean checkout or documented clean setup.
- Assess Docker portability and document limitations.
- Identify residual risks and provide a final evidence-based conclusion.

**Deliverables**

- Final QA assessment report.
- Requirements and test coverage summary.
- Test execution and defect summary.
- Modular HTML report and JUnit evidence.
- DevSecOps results and exceptions.
- Reproducibility and portability assessment.
- Known limitations and residual risks.
- Final project conclusion.

**Exit criteria**

- Required test results reviewed and traceable.
- Defects and residual risks assessed.
- Security findings and exceptions documented.
- Local and Jenkins workflows demonstrated.
- Reports and supporting evidence retained.
- Final QA conclusion supported by evidence and formally accepted.

## 5. Professional test and evidence principles

- Verify observable behaviour, not merely command transmission.
- Keep product requirements separate from environment and automation requirements.
- Keep test levels separate from functional modules.
- Use explicit preconditions, timeouts, and deterministic cleanup.
- Correlate each observation with the correct test action.
- Prevent stale MQTT messages or stale GPIO observations from satisfying a test.
- Distinguish firmware failures, emulator/environment failures, broker/network failures, and test-automation failures.
- Capture enough evidence to reproduce and diagnose failures.
- Do not claim physical behaviour from virtual GPIO observations.
- Do not claim a requirement is satisfied without corresponding verification evidence.
- Do not claim a test has passed unless it has actually been executed and its result reviewed.

## 6. Local development and CI execution policy

Both local and CI execution are required.

**Local execution** supports rapid development, debugging, focused test selection, and pre-push validation.

**Jenkins CI execution** provides consistent validation, pull-request quality gates, centralized results, report retention, and test history.

Both environments must use the same repository test code, dependency definitions, and documented entry points. Docker should make the test-runner environment reproducible.

The full mandatory E2E workflow must be available locally and in Jenkins. Resilience suites may have a defined execution frequency, but all mandatory suites must be completed before final QA acceptance.

The project implements CI and DevSecOps. A production firmware deployment pipeline is not implied by this scope.

## 7. Project governance and change control

- The approved architecture and explicit scope boundaries are authoritative.
- The five phases must be completed sequentially.
- Each phase requires review and project-owner acceptance.
- Changes to approved architecture, phase scope, or exclusions require explicit project-owner approval.
- The frozen `docs/phase-2/PLAN.md` must not be modified without explicit authorization.
- Planned work, observed evidence, completed work, and accepted results must be clearly distinguished.
- Documentation must not invent commands, output, test results, requirements, or verification evidence.
- Use dedicated branches and pull requests for reviewable changes.
- Review changes before merging into `master`.
- Create annotated Git tags only after the corresponding milestone is accepted and merged.
- Do not silently move or overwrite official tags.

## 8. Project constraints

The project is intended to remain:

- Free and open-source.
- Usable without a credit card or paid cloud subscription.
- Executable without physical hardware.
- Based on existing, unmodified firmware.
- Focused on firmware QA, automation, and evidence.
- Reproducible through documented setup and execution procedures.

## 9. Current project position

As of 24 December 2026:

| Phase | Status |
|---|---|
| Phase 1 — Feasibility Investigation and Architecture Approval | Completed and formally accepted |
| Phase 2 — Environment Implementation and Readiness | All six milestones completed and accepted; final Git integration pending |
| Phase 3 — Requirements Discovery, QA Strategy and Test Design | Not started |
| Phase 4 — Automated Test Execution and CI/DevSecOps Implementation | Not started |
| Phase 5 — Final QA Assessment | Not started |

The immediate next activity is to complete Phase 2 documentation review and Git integration. Phase 3 must not start before Phase 2 has been integrated and its completion formally recorded.

## 10. Authoritative project documentation

| Document | Responsibility |
|---|---|
| `PLAN.md` | Project-wide scope, architecture, requirements policy, phases, and governance |
| `README.md` | Project overview and repository entry point |
| `ARCHITECTURE.md` | Approved technical architecture and scope decisions |
| `docs/phase-1/INVESTIGATION-REPORT.md` | Phase 1 investigation evidence and decisions |
| `docs/phase-2/PLAN.md` | Frozen Phase 2 implementation plan |
| `docs/phase-2/PROGRESS.md` | Phase 2 execution and acceptance status |
| `docs/phase-2/INTEGRATED-READINESS.md` | Integrated verification evidence and Phase 2 acceptance |
| `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` | Environment lifecycle procedures |
| `docs/phase-2/NETWORK-DIAG.md` | Network and communication diagnostics |
| `docs/firmware/WORKING-IMAGE.md` | Firmware image identification and integrity information |
| `tools/gpio-observer/README.md` | GPIO observer usage and limitations |
| `tools/gpio-observer/IMPLEMENTATION.md` | GPIO observer technical implementation |

---

**Project objective:** Deliver a professional, evidence-based QA process for the approved virtual Tasmota32 ON/OFF connected device, culminating in a portable one-command/one-click local and Jenkins workflow with DevSecOps controls and modular, auditable test reporting.
