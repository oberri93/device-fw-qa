# Phase 2 — Progress

**Project:** Virtual Connected-Device Firmware QA  
**Branch:** `phase-2`  
**Last updated:** 23 December 2026  
**Current status:** In progress — Milestones 2.1, 2.2 and 2.3 accepted

## Milestone 2.1 — Environment Baseline

**Status: Accepted — 23 December 2026**

### Completed work

- Inspected the repository structure and working-tree state.
- Inventoried the installed Python, Docker, Docker Compose and ESP-EMU environment.
- Verified ESP-EMU version 1.6.0 and inspected its relevant launch options.
- Inspected the Mosquitto container and host port binding.
- Confirmed the factory and working firmware images are present and tracked.
- Compared firmware image SHA-256 hashes against the recorded documentation.
- Identified and corrected the documented working-image hash discrepancy.
- Verified the corrected working-image hash against the tracked firmware binary.
- Investigated the HTTP command endpoint failure while the Tasmota root page remained accessible.
- Inspected the running Tasmota configuration through UART.
- Identified `HTTP_API: 0` as the relevant setting.
- Executed `SetOption128 1` through UART.
- Verified `HTTP_API: 1` in the subsequent status response.
- Verified that `GET /cm?cmnd=Status%200` returns HTTP 200 and the expected JSON status response.

### Environment baseline

- Operating system: Ubuntu 22.04.
- Python: 3.10.12.
- Project Python environment: `.tools-venv`, using Python 3.10.12.
- Docker: 24.0.7.
- Docker Compose: 2.21.0.
- ESP-EMU: 1.6.0, installed at `/home/berrima/.local/bin/esp-emu`.
- MQTT broker: Docker container `mosquitto`, using `eclipse-mosquitto:2`.
- Host MQTT client utilities: `mosquitto_pub` and `mosquitto_sub` available.

### Firmware image records

- Factory image SHA-256: `3a41b7aa509979882ffba406a9576b1cbe390a4ed3799609d3a086c0fb87749f`.
- Working image SHA-256: `41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`.
- Working image size: 4,194,304 bytes.

The factory and configured working images remain separate. The working-image roles, hashes and save-state handling are documented in `docs/firmware/WORKING-IMAGE.md`.

### Recorded environment observations

- The GPIO observer script was located at `/tmp/gpio_observer.py`.
- Its ESP-EMU co-simulation helper dependency was located at `/tmp/esp-emulator-v1.6.0/tools/cosim_tcp/`.
- At the time of the baseline investigation, these dependencies were outside the project repository.
- Persistence of the `HTTP_API` setting across an emulator restart had not been verified during the baseline investigation.

The HTTP API incident and its resolution are documented in `TROUBLESHOOT.md`.

## Milestone 2.2 — Firmware and Emulator Startup

**Status: Accepted — 23 December 2026**

### Completed work

- Started the approved Tasmota32 16.1.0 working image using ESP-EMU 1.6.0.
- Used the approved virtual network configuration and HTTP host forwarding.
- Enabled the UART TCP bridge on `127.0.0.1:5555`.
- Enabled the co-simulation TCP listener on `127.0.0.1:5590`.
- Verified the Tasmota boot sequence through UART.
- Confirmed firmware version 16.1.0.
- Observed Wi-Fi connectivity and guest network configuration.
- Observed the HTTP server and MQTT connection become active.
- Observed the initial reported POWER state as `OFF`.
- Verified the expected host-side TCP listeners.
- Stopped the emulator using a controlled `Ctrl+C` shutdown.
- Verified that the emulator process and associated listeners terminated.
- Rechecked the factory and working image hashes and confirmed they remained unchanged.

The normal emulator startup procedure does not use `--save-state`. That option is reserved for intentional configuration updates requiring persistence.

## Milestone 2.3 — Network and Communication Readiness

**Status: Accepted — 23 December 2026**

### Completed work

- Consolidated the approved host and guest network endpoints.
- Verified the Mosquitto container was running.
- Inspected the Docker bridge network configuration and port binding.
- Confirmed the broker is published on host address `127.0.0.1:1883`.
- Confirmed the host MQTT client utilities `mosquitto_pub` and `mosquitto_sub` are available.
- Verified host-side MQTT access to the broker.
- Observed Tasmota MQTT status and availability messages.
- Queried the Tasmota POWER state through MQTT and observed the corresponding `RESULT` and `POWER` responses.
- Reconfirmed HTTP access to the Tasmota web interface through `127.0.0.1:18080`.
- Retrieved the complete Tasmota `Status 0` JSON response over HTTP.
- Consolidated the diagnostic commands and expected observations in `docs/phase-2/NETWORK-DIAG.md`.
- Referenced the original Phase 1 communication evidence rather than repeating the original feasibility investigations.

### Verified HTTP and MQTT Status 0 correlation

A controlled observation was performed on 23 December 2026:

- A host MQTT subscriber monitored `stat/tasmota_000010/#`.
- An HTTP request to `http://127.0.0.1:18080/cm?cmnd=Status%200` returned the complete status JSON.
- The subscriber simultaneously received the corresponding MQTT status publications on `STATUS`, `STATUS1`–`STATUS7`, `STATUS10` and `STATUS11`.
- The MQTT payloads corresponded to the sections in the HTTP JSON response.

This verified behavior applies to the tested `Status 0` request and current configuration. The HTTP response does not travel through Mosquitto; Tasmota produces the HTTP response and MQTT publications over separate communication paths.

Both interfaces report firmware-generated information. Their agreement provides a cross-interface consistency observation, not independent proof of physical output or relay operation.

### Communication limitations recorded

- MQTT-reported command results and state do not independently prove GPIO output changes.
- The verified HTTP/MQTT status correlation is limited to the tested `Status 0` request.
- Successful read-only HTTP status retrieval does not establish that all mutating HTTP commands are supported or safe.
- MQTT QoS, TLS and production-grade authentication/security coverage are not established by the recorded evidence.
- The host MQTT broker remains bound to loopback for this local test environment.

## Current stopping point

**Milestones 2.1, 2.2 and 2.3 have been formally accepted by the project owner.**

The latest completed and accepted milestone is **Milestone 2.3 — Network and Communication Readiness**.

No work for Milestone 2.4 has started. Phase 3 has not started.
