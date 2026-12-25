# Evidence and Reporting Specification

**Phase:** 3
**Milestone:** M3.3
**Status:** Draft
**Requirements baseline:** [SPEC.md](SPEC.md)
**Test design:** [TEST-DESIGN.md](TEST-DESIGN.md)

## 1. Evidence Requirements

Every executed test result must record:

- Test case ID and related requirement IDs.
- Firmware, emulator and relevant dependency versions.
- Test-code revision and environment configuration.
- Execution timestamp.
- Preconditions and test inputs.
- Expected and actual results.
- Pass, fail, blocked or skipped outcome.
- Evidence file references.

## 2. Evidence Sources

Capture applicable evidence from:

- HTTP requests, responses and errors.
- MQTT commands, RESULT, POWER, STATE and LWT messages.
- GPIO25 observer output.
- ESP-EMU and Tasmota logs.
- Mosquitto broker logs.
- Wi-Fi scan output.
- Timestamped performance measurements.
- Planned Phase 4: Jenkins console output and security scan reports.

## 3. Evidence Handling

- Preserve evidence for failed and blocked tests.
- Include timestamps for timing and recovery measurements.
- Keep credentials and sensitive values out of reports.
- Associate each evidence item with its test case.
- Retain relevant diagnostics even when cleanup follows a failure.
- Distinguish existing manual evidence from future automated evidence.

## 4. Test Reporting

Each execution report must include:

- Build and execution identification.
- Environment and version information.
- Selected test suite.
- Total, passed, failed, blocked and skipped tests.
- Test-case results and requirement traceability.
- Failure diagnostics and evidence references.
- Execution duration.
- Overall execution status.

## 5. Report Formats

- Planned Phase 4 — JUnit XML: machine-readable test results.
- Planned Phase 4 — HTML: human-readable execution summary and details.
- Planned Phase 4 — Jenkins console log: pipeline execution and diagnostic record.

## 6. Result Classification

| Result | Meaning |
|---|---|
| Passed | All defined acceptance criteria satisfied. |
| Failed | One or more acceptance criteria not satisfied. |
| Blocked | Execution prevented by an unavailable prerequisite or dependency. |
| Skipped | Test intentionally not executed, with reason recorded. |

Pipeline outcomes must distinguish successful, failed and aborted executions.

## 7. Scope and Limitations

- Phase 3 defines evidence and reporting requirements only.
- Report generation and automated evidence collection belong to Phase 4.
- Existing manual verification evidence remains separate from future automated results.
- Emulator results do not establish physical ESP32 hardware behaviour.
