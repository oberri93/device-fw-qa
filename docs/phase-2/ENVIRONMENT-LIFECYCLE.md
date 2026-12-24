# Environment Lifecycle Procedure

**Project:** Virtual Connected-Device Firmware QA  
**Phase:** 2 — Environment Implementation and Readiness  
**Milestone:** 2.5 — Environment Control and Diagnostics  
**Date:** 23 December 2026

## 1. Purpose

This document defines the operational lifecycle of the approved virtual firmware environment, including:

- Normal ESP-EMU startup.
- UART console access.
- GPIO observer connection.
- Controlled shutdown and listener cleanup.
- Firmware image integrity, protection, and recovery.

This procedure documents the existing approved architecture. It does not introduce additional components or change the environment configuration.

For broker, MQTT, HTTP, and network diagnostics, refer to `docs/phase-2/NETWORK-DIAG.md`.

For investigated failures and their resolutions, refer to `TROUBLESHOOT.md`.

## 2. Approved environment endpoints

| Component | Host endpoint | Purpose |
|---|---|---|
| MQTT broker | `127.0.0.1:1883` | Host MQTT clients |
| HTTP forwarding | `127.0.0.1:18080` | Tasmota web interface and HTTP API |
| UART TCP bridge | `127.0.0.1:5555` | ESP-EMU UART0 console |
| Co-simulation TCP listener | `127.0.0.1:5590` | GPIO observer connection |

The virtual guest network uses:

- Guest IP: `10.0.2.2`
- Gateway: `10.0.2.1`
- Guest MQTT broker endpoint: `10.0.2.1:1883`

These endpoints are part of the approved architecture and must not be changed by this procedure.

## 3. Firmware image management

### 3.1 Factory and working images

The environment maintains two separate firmware images.

| Image | Repository path | SHA256 |
|---|---|---|
| Factory baseline | `firmware/baseline/tasmota32.factory.bin` | `3a41b7aa509979882ffba406a9576b1cbe390a4ed3799609d3a086c0fb87749f` |
| Configured working image | `firmware/configured/tasmota32-working.bin` | `41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5` |

The factory image is the preserved baseline. Normal environment operation uses the configured working image.

Never use the factory image as the target for configuration changes or normal emulator operation.

### 3.2 Factory image protection

The factory image has filesystem permissions configured as follows:

- Factory image: `444` (read-only).
- Factory directory: `755` (not writable by group or others).
- Working image: `664`.
- Configured-image directory: `775`.

Verify the permissions with:

```bash
ls -l firmware/baseline/tasmota32.factory.bin \
      firmware/configured/tasmota32-working.bin

ls -ld firmware firmware/baseline firmware/configured
```

These permissions provide an accidental-modification guard during ordinary user workflows. They are not absolute protection against an owner intentionally changing permissions or a privileged process.

Git tracks executable permission changes, not the full `444` or `664` permission values. The filesystem permissions must therefore be checked separately.

### 3.3 Image integrity verification

Run from the repository root:

```bash
sha256sum \
  firmware/baseline/tasmota32.factory.bin \
  firmware/configured/tasmota32-working.bin
```

Compare the results with the approved hashes in Section 3.1.

If either hash differs, stop and investigate before using the affected image.

Do not update the documented hash merely because a file has changed. An intentional working-image update requires an approved configuration change, verification of the resulting firmware configuration, and recording of its new hash.

### 3.4 Normal startup and image persistence

Normal ESP-EMU operation must use the working image without `--save-state`.

Do not add `--save-state` to the normal startup command.

The option is reserved for an intentional working-image configuration update. After such an update, verify the resulting configuration, calculate the new SHA256, and update the relevant firmware documentation.

The factory baseline must remain unchanged.

### 3.5 Git-based image recovery

Both firmware images are tracked in Git. Their extraction from the repository was verified using SHA256 checks.

To recover a working-image copy from the current checked-out Git revision, first extract it to a temporary location:

```bash
git show HEAD:firmware/configured/tasmota32-working.bin \
  > /tmp/tasmota32-working.recovery-test.bin
```

Verify the extracted file:

```bash
sha256sum /tmp/tasmota32-working.recovery-test.bin
```

The expected SHA256 for the currently approved working image is:

`41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`

Only use a recovered file after confirming that its hash matches the intended approved revision.

The equivalent factory-image extraction can be performed with:

```bash
git show HEAD:firmware/baseline/tasmota32.factory.bin \
  > /tmp/tasmota32.factory.recovery-test.bin
```

Verify its hash against the factory baseline in Section 3.1.

**Recovery verification:** Git extraction and hash verification were tested for both firmware images. In addition, the configured working image was restored from the committed Git revision directly to its actual repository path. Its SHA256 was verified against the approved working-image hash after restoration. This verifies in-place working-image restoration from the current committed revision.

## 4. Normal environment startup

### 4.1 Prerequisites

Before starting ESP-EMU:

1. Work from the repository root.
2. Confirm that the configured working image exists.
3. Verify the working-image hash if its integrity is uncertain.
4. Ensure the approved MQTT broker is available when MQTT communication is required.
5. Confirm that the required host endpoints are not already occupied by another environment instance.

Broker and MQTT checks are documented in `docs/phase-2/NETWORK-DIAG.md`.

### 4.2 Start ESP-EMU

Run the following command from the repository root:

```bash
esp-emu \
  --chip esp32 \
  --firmware firmware/configured/tasmota32-working.bin \
  --wifi-fw-ap-password "" \
  --net "user,net=10.0.2.0/24,hostfwd=tcp:127.0.0.1:18080-:80" \
  --uart-tcp 127.0.0.1:5555 \
  --cosim-tcp 127.0.0.1:5590 \
  --timeout 600s
```

This is the verified normal startup command.

It configures:

- ESP32 emulation.
- The approved working firmware image.
- The approved virtual network and HTTP forwarding.
- The UART0 TCP bridge.
- The GPIO co-simulation TCP listener.
- A 600-second emulator timeout.

The command intentionally does not include `--save-state`.

### 4.3 Expected startup observations

The verified startup output included:

- Firmware image loaded successfully.
- Virtual guest IP `10.0.2.2`.
- Virtual gateway `10.0.2.1`.
- HTTP forwarding from `127.0.0.1:18080` to guest port 80.
- UART TCP server listening on `127.0.0.1:5555`.
- Co-simulation listener on `127.0.0.1:5590`.
- ESP-EMU running.

If the co-simulation listener is missing, the GPIO observer cannot attach through the approved endpoint. Check that the startup command includes the `--cosim-tcp` option.

## 5. UART console access

ESP-EMU exposes UART0 through its UART TCP bridge.

Open a separate host terminal and run:

```bash
nc 127.0.0.1 5555
```

The verified connection displayed Tasmota UART console output, including a `CMD:` prompt.

UART is the emulated serial interface. TCP is only the host transport used to access that UART bridge.

Use the UART console when inspecting firmware output or investigating a firmware-side communication problem.

Exit the console during controlled shutdown using `Ctrl+C`.

## 6. GPIO observer connection

The GPIO observer connects to the ESP-EMU co-simulation TCP listener. It observes GPIO25 and does not drive the pin.

Open another host terminal from the repository root:

```bash
python3 tools/gpio-observer/gpio_observer.py
```

Expected connection evidence includes:

- A co-simulation TCP client connection in ESP-EMU output.
- Registration of the observer as `gpio25-observer`.
- An initial GPIO25 level reported by the observer.

The Milestone 2.5 startup verification observed:

`GPIO25 initial level: LOW`

This confirms the observer attached and read the initial virtual GPIO pad state during that run.

The observer reports the virtual GPIO pad state. It does not measure physical voltage, relay contacts, or a physical load.

For the observer's operation and limitations, refer to `tools/gpio-observer/README.md`.

## 7. Controlled shutdown

Stop the environment in a controlled order:

1. Stop the GPIO observer with `Ctrl+C`.
2. Stop the UART `nc` session with `Ctrl+C`.
3. Stop ESP-EMU with `Ctrl+C`.

The verified ESP-EMU shutdown output included:

- Co-simulation client disconnected.
- Observer consumer detached.
- UART TCP client disconnected.
- Emulator process interrupted.

### 7.1 Verify listener cleanup

After ESP-EMU exits, run:

```bash
ss -lntp | grep -E ':(5555|5590)\b'
```

Expected result: no output.

No output indicates that the UART and co-simulation listeners are no longer present.

If either listener remains, identify the owning process before attempting another startup. Do not assume that a previous emulator instance has stopped.

### 7.2 Verify working-image integrity after normal operation

After shutdown, run:

```bash
sha256sum firmware/configured/tasmota32-working.bin
```

Expected SHA256:

`41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`

This hash was verified after the normal Milestone 2.5 emulator lifecycle.

It confirms that the working-image file remained unchanged during that verified run. It does not establish persistence of every individual Tasmota runtime setting.

## 8. Reset and recovery principles

The following rules apply when recovering the environment:

1. Stop ESP-EMU and its associated observer and UART client before replacing firmware files.
2. Preserve the factory baseline.
3. Recover only from a known Git revision containing the intended approved image.
4. Verify the recovered image hash before using it.
5. Use the working-image path for normal operation.
6. Do not use `--save-state` during ordinary startup or recovery verification.
7. Record any intentional working-image configuration change and its new hash.

The Git extraction procedure in Section 3.5 verifies that the repository contains recoverable image data. In-place restoration of the working image from the committed Git revision to its actual repository path was also exercised and verified by SHA256 during Milestone 2.5.

## 9. Configuration persistence limitation

The HTTP API was previously enabled in the working configuration.

During the integrated Milestone 2.6 verification on 24 December 2026,
the HTTP Status 0 endpoint was operational both before and after a
controlled emulator shutdown and restart using the documented procedure.

This confirms that HTTP status access was operational after the tested
clean restart. It does not establish persistence of every Tasmota
runtime setting across all restart or recovery scenarios.

The integrated evidence is recorded in
`docs/phase-2/INTEGRATED-READINESS.md`. HTTP API diagnostics and the
historical incident resolution are documented in `TROUBLESHOOT.md`
and `docs/phase-2/NETWORK-DIAG.md`.

## 10. Scope and limitations

This lifecycle procedure covers the approved virtual environment only.

It does not establish:

- Physical relay or electrical behavior.
- Physical appliance or load behavior.
- Temperature sensing or thermal behavior.
- Physical hardware validation.
- BLE validation.
- Production deployment or production-grade security.
- Persistence of every Tasmota runtime setting across restart.

The MQTT and HTTP communication procedures remain in `docs/phase-2/NETWORK-DIAG.md`. GPIO observation remains a separate virtual observation path.

## 11. Related documentation

- `ARCHITECTURE.md` — approved architecture and network topology.
- `docs/firmware/WORKING-IMAGE.md` — firmware image identity, configuration and revision policy.
- `docs/phase-2/NETWORK-DIAG.md` — broker, MQTT, HTTP and network diagnostics.
- `tools/gpio-observer/README.md` — GPIO observer usage and limitations.
- `TROUBLESHOOT.md` — investigated failures and resolutions.
- `docs/phase-2/PLAN.md` — approved and frozen Phase 2 plan.
