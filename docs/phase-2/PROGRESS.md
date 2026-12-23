# Phase 2 — Progress

**Project:** Virtual Connected-Device Firmware QA  
**Branch:** `phase-2`  
**Last updated:** 23 December 2026  
**Current status:** In progress — Milestone 2.1

## Work completed so far

- Inspected the repository structure and working-tree state.
- Inventoried the installed Python, Docker, Docker Compose and ESP-EMU environment.
- Verified ESP-EMU version 1.6.0 and inspected its relevant launch options.
- Inspected the Mosquitto container and host port binding.
- Confirmed the factory and working firmware images are present and tracked.
- Compared firmware image SHA-256 hashes against the recorded documentation.
- Identified and corrected the documented working-image hash discrepancy.
- Verified the corrected working-image hash against the tracked firmware binary.
- Investigated an HTTP command endpoint failure while the Tasmota root page remained accessible.
- Inspected the running Tasmota configuration through UART.
- Identified `HTTP_API: 0` as the relevant setting.
- Executed `SetOption128 1` through UART.
- Verified `HTTP_API: 1` in the subsequent status response.
- Verified that `GET /cm?cmnd=Status%200` now returns HTTP 200 and the expected JSON status response.

## Current configuration evidence

- Firmware: Tasmota32 16.1.0.
- Emulator: ESP-EMU 1.6.0.
- Guest IP: `10.0.2.2`.
- Gateway: `10.0.2.1`.
- Webserver mode: `2` (Admin).
- HTTP API: enabled (`1`).
- MQTT host: `10.0.2.1`.
- MQTT port: `1883`.

The HTTP API correction and its security implications are documented in the repository-root `TROUBLESHOOT.md`.

## Current stopping point

**Milestone 2.1 remains in progress and has not been formally accepted.**

The environment baseline reconciliation is not yet finished. We must complete the outstanding work within this current milestone and assess its acceptance criteria before proceeding.

No later milestone has been started or accepted.

## 23 December 2026 — Working image update

- Confirmed ESP-EMU had exited after its save-state run.
- Recalculated the working image SHA-256:
  `41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`.
- Confirmed the working image size remains 4,194,304 bytes.
- Updated `docs/firmware/WORKING-IMAGE.md` with the new hash and the factory-versus-working configuration comparison.
- The updated image and its documentation were prepared for repository synchronization.

**Milestone 2.1 remains in progress and has not been formally accepted.**

## 23 December 2026 — Environment baseline reconciliation

### Host environment inventory

- Operating system: Ubuntu 22.04.
- Python: 3.10.12.
- Project Python environment: `.tools-venv`, using Python 3.10.12.
- Docker: 24.0.7.
- Docker Compose: 2.21.0.
- ESP-EMU: 1.6.0, installed at `/home/berrima/.local/bin/esp-emu`.
- Host Mosquitto CLI client: not installed.
- MQTT broker: Docker container `mosquitto`, using `eclipse-mosquitto:2`.
- MQTT host binding: `127.0.0.1:1883`.

### External GPIO observer dependency

- The GPIO observer script currently exists at `/tmp/gpio_observer.py`.
- Its ESP-EMU co-simulation helper dependency exists at `/tmp/esp-emulator-v1.6.0/tools/cosim_tcp/`.
- The observer uses the ESP-EMU-provided `cosim_tcp` Python interface and connects to `127.0.0.1:5590`.
- Neither the observer script nor its helper dependency is currently maintained inside the project repository.
- This is an outstanding reproducibility and environment-maintenance gap. No files were moved or modified as part of this baseline reconciliation.

### Outstanding baseline observations

- The HTTP API setting was enabled through UART and the command endpoint was verified successfully.
- Persistence of this specific HTTP API setting across an emulator restart has not yet been verified.
- The GPIO observer and its helper dependency remain external to the repository.

**Milestone 2.1 remains in progress and has not been formally accepted.**
