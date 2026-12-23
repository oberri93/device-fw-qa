# Virtual Connected-Device Firmware QA

## Mission

Perform structured QA of existing connected-device firmware in a hardware-free virtual environment.

The project focuses on firmware behaviour, communication interfaces, fault handling, recovery, automated testing and evidence-based quality assessment.

## Approved Test Target

- **Firmware:** Official, unmodified Tasmota32
- **Version:** 16.1.0
- **Platform:** Original dual-core ESP32 (Xtensa LX6)
- **Firmware image:** `tasmota32.factory.bin`
- **Emulator:** Espressif ESP-EMU 1.6.0

The firmware is used as a configurable smart-switch device, with a GPIO relay output serving as the independently observable control signal.

## QA Scope

- Firmware boot and startup stability
- ON/OFF commands and state reporting
- HTTP interface validation
- MQTT communication and telemetry
- Independent GPIO output observation
- Invalid commands and negative testing
- Network and MQTT interruption and recovery
- Repeated switching and reliability
- Configuration persistence across emulator restarts
- Python and pytest automation

Physical hardware and custom firmware development are outside the project scope.

## Project Documentation

| Document | Purpose |
|---|---|
| `ARCHITECTURE.md` | Approved technical architecture, design decisions and detailed limitations |
| `docs/phase-1/PROGRESS.md` | Permanent historical record of the Phase 1 investigation, experiments, decisions and findings |
| `docs/phase-2/PLAN.md` | Approved and frozen Phase 2 execution plan |
| `docs/phase-2/PROGRESS.md` | Factual record of Phase 2 work completed and current stopping point |
| `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` | Environment startup, shutdown, firmware-image recovery and lifecycle procedures |
| `docs/phase-2/NETWORK-DIAG.md` | Consolidated network configuration, MQTT and HTTP diagnostic procedures and verified communication observations |
| `tools/gpio-observer/README.md` | GPIO observer purpose, dependencies, execution procedure, expected output and limitations |
| `docs/firmware/WORKING-IMAGE.md` | Firmware image roles, configuration and integrity records |
| `TROUBLESHOOT.md` | Environment troubleshooting procedures and documented findings |

## Git Workflow and Project Governance

The repository follows a controlled Git workflow to maintain traceability, reviewability and a stable project history.

### Branching

- `master` represents the stable, reviewed project baseline.
- Dedicated working branches are created for meaningful development, documentation, fixes and phase deliverables.
- Branch names must clearly identify their purpose.

### Pull Requests

- Changes are submitted through Pull Requests (PRs).
- Each PR must describe its purpose, scope and relevant validation evidence.
- Changes must be reviewed and validated before merging.
- Direct changes to `master` are avoided.

### Review and Approval

The project uses a review-driven workflow.

- The project owner is responsible for implementation, test execution and submitting changes.
- The AI project assistant acts as a technical and QA reviewer.
- Reviews assess technical correctness, test quality, evidence, documentation and compliance with the approved architecture.
- Review outcomes are classified as:
  - **Approved:** Ready to merge.
  - **Approved with comments:** Acceptable with non-blocking recommendations.
  - **Changes requested:** Blocking issues must be resolved.
  - **Discussion required:** Clarification or a design decision is needed.
- Approval recommendations must be supported by technical reasoning and available evidence.
- The reviewer must not claim to have inspected repository changes or remote Pull Requests that were not actually accessible.

### Merging

- Only reviewed and accepted changes are merged into `master`.
- The merged history must remain traceable through commits and Pull Requests.

### Official Git Tags

Annotated Git tags identify formally approved project milestones and releases.

Examples of planned milestone tags:

- `phase-1-architecture-approved`
- `phase-1-complete`
- `phase-2-environment-ready`
- `phase-3-test-design-approved`

Semantic versioning (for example, `v1.0.0`) will be used for formal project releases where appropriate.

Tags are created only after the corresponding milestone has been reviewed, accepted and merged into `master`. Existing official tags must not be silently moved or overwritten.

## Project Roadmap

1. **Phase 1 — Feasibility Investigation and Architecture Approval**
2. **Phase 2 — Environment Implementation and Readiness**
3. **Phase 3 — QA Strategy and Test Design**
4. **Phase 4 — Automated Test Execution**
5. **Phase 5 — Final QA Assessment**

The phase sequence and exit criteria must be respected. Work on a subsequent phase must not begin before the preceding phase has met its agreed exit criteria.

## Current Status

**Phase 1 architecture: Approved.**

**Phase 1 deliverables: Formally accepted by the project owner on 23 December 2026.**

Repository organization and the project Q&A session have been completed.

**Phase 2: Authorized and in progress.**

The following Phase 2 milestones have been formally accepted:

- Milestone 2.1 — Environment Baseline.
- Milestone 2.2 — Firmware and Emulator Startup.
- Milestone 2.3 — Network and Communication Readiness.
- Milestone 2.4 — GPIO Observation Readiness.
- Milestone 2.5 — Environment Control and Diagnostics.

Milestone 2.6 — Integrated Environment Readiness Verification is the next milestone and has not started.

Phase 2 execution follows the approved and frozen `docs/phase-2/PLAN.md`. Phase 3 remains gated until all Phase 2 exit criteria are met and the project owner formally accepts the phase.
