# Virtual Connected-Device Firmware QA

## Mission

Perform structured QA of existing connected-device firmware in a hardware-free virtual environment.

The project focuses on firmware behaviour, communication interfaces, fault handling, recovery, automated testing and evidence-based quality assessment.

## Approved Test Target

- **Firmware:** Official, unmodified Tasmota32
- **Version:** 16.1.0
- **Platform:** ESP32 Xtensa LX6
- **Factory baseline:** `tasmota32.factory.bin`
- **Configured test image:** `firmware/configured/tasmota32-working.bin`
- **Emulator:** Espressif ESP-EMU 1.6.0

Tasmota is configured as a generic ON/OFF smart-switch device. Relay1 is mapped to GPIO25, which provides an independently observable virtual GPIO output.

The factory image is retained as the protected baseline. The configured working image is used for environment execution.

## Project QA Objectives

The overall project aims to assess:

- Firmware boot and startup behaviour
- ON/OFF command handling and state reporting
- HTTP interface behaviour
- MQTT communication and telemetry
- Independent GPIO output observation
- Invalid commands and negative scenarios
- Network and MQTT interruption and recovery
- Repeated switching and reliability
- Configuration behaviour across emulator restarts
- Python and pytest-based test automation

These objectives are addressed through the approved project phases. Their inclusion here does not imply that all testing has already been implemented or executed.

Physical hardware, custom firmware development and physical electrical or load validation are outside the approved scope.

## Project Documentation

| Document | Purpose |
|---|---|
| `ARCHITECTURE.md` | Approved technical architecture, design decisions and scope boundaries |
| `PLAN.md` | Project-wide roadmap and governance |
| `docs/phase-1/PLAN.md` | Retrospective reconstruction of the Phase 1 plan; no separate historical milestone approvals are claimed |
| `docs/phase-1/INVESTIGATION-REPORT.md` | Historical record of Phase 1 investigation, experiments and findings |
| `docs/phase-2/PLAN.md` | Approved and frozen Phase 2 execution plan |
| `docs/phase-2/PROGRESS.md` | Factual record of Phase 2 execution and acceptance status |
| `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` | Environment startup, shutdown and recovery procedures |
| `docs/phase-2/INTEGRATED-READINESS.md` | Integrated readiness evidence, exit-criteria assessment and limitations |
| `docs/phase-2/NETWORK-DIAG.md` | Network configuration and HTTP/MQTT diagnostics |
| `docs/firmware/WORKING-IMAGE.md` | Firmware image provenance, configuration and integrity |
| `tools/gpio-observer/README.md` | GPIO observer operation and limitations |
| `TROUBLESHOOT.md` | Documented environment issues and recovery guidance |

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

Examples of milestone tags:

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

- **Phase 1:** Architecture approved; deliverables formally accepted on 23 December 2026.
- **Phase 2:** All six milestones completed and formally accepted on 24 December 2026.

Phase 2 integrated verification, acceptance evidence and limitations are recorded in `docs/phase-2/INTEGRATED-READINESS.md`. Execution status is recorded in `docs/phase-2/PROGRESS.md`.

The approved Phase 2 plan remains frozen. Phase 2 documentation is awaiting final pull-request review and integration into `master`.

**Phase 3 has not started.**
