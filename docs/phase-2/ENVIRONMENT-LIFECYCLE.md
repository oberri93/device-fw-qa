
# Environment Lifecycle Procedure

**Project:** Virtual Connected-Device Firmware QA  
**Phase:** 2 — Environment Implementation and Readiness  
**Milestone:** 2.5 — Environment Control and Diagnostics  
**Last reviewed:** 24 December 2026

## 1. Purpose

This document defines the operational procedure for starting, accessing, stopping, and recovering the approved virtual firmware environment.

Detailed architecture, firmware image management, network diagnostics, and component-specific instructions remain in their respective documents.

## 2. Prerequisites

Before starting the environment:

1. Work from the repository root.
2. Confirm that the approved configured working image exists.
3. Follow `docs/firmware/WORKING-IMAGE.md` for image integrity, permissions, and recovery requirements.
4. Start the approved Mosquitto broker when MQTT communication is required. See `docs/phase-2/NETWORK-DIAG.md`.
5. Ensure the required emulator endpoints are available.

Do not modify the approved architecture or substitute another firmware image or emulator configuration.

## 3. Start ESP-EMU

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

It intentionally excludes `--save-state`. Do not add that option during normal environment operation.

If the co-simulation listener is unavailable, check that the startup command includes `--cosim-tcp 127.0.0.1:5590`.

For firmware image integrity and `--save-state` policy, refer to `docs/firmware/WORKING-IMAGE.md`.

## 4. UART console access

Open a separate terminal and run:

```bash
nc 127.0.0.1 5555
```

This connects to the ESP-EMU UART0 console bridge.

UART is the emulated serial interface. TCP is the host transport used to access that UART bridge.

Use this connection to inspect firmware console output.

## 5. GPIO observer access

Open another terminal from the repository root and run:

```bash
python3 tools/gpio-observer/gpio_observer.py
```

During Milestone 2.5 verification, the observer reported:

`GPIO25 initial level: LOW`

For observer operation, output interpretation, and limitations, refer to `tools/gpio-observer/README.md`.

## 6. HTTP and MQTT access

The running environment provides HTTP access to Tasmota through the approved host forwarding endpoint:

- Host endpoint: `127.0.0.1:18080`
- Guest HTTP port: `80`

The firmware communicates with the approved Mosquitto broker using:

- Host broker endpoint: `127.0.0.1:1883`
- Guest broker endpoint: `10.0.2.1:1883`

The HTTP interface and MQTT communication are separate access paths. HTTP responses are returned through the HTTP forwarding endpoint; they are not transported through Mosquitto.

For HTTP API requests, MQTT subscriptions, command publishing, topic definitions, expected responses, and communication troubleshooting, refer to `docs/phase-2/NETWORK-DIAG.md`.

## 7. Controlled shutdown

Stop the environment in this order:

1. Stop the GPIO observer with `Ctrl+C`.
2. Stop the UART `nc` session with `Ctrl+C`.
3. Stop host-side MQTT clients that are no longer required.
4. Stop ESP-EMU with `Ctrl+C`.

Wait for ESP-EMU to exit before attempting another startup.

## 8. Verify listener cleanup

After ESP-EMU exits, run:

```bash
ss -lntp | grep -E ':(5555|5590)\b'
```

Expected result: no output.

This indicates that the UART and co-simulation listeners are no longer present.

If either listener remains, identify the owning process before attempting another startup. Do not assume that a previous emulator instance has stopped.

## 9. Recovery

If the environment cannot be started or used:

1. Stop the observer, UART client, MQTT clients, and ESP-EMU as applicable.
2. Identify the failure using process output and diagnostics.
3. Do not overwrite or modify the factory baseline.
4. Follow the approved image recovery and integrity procedure in `docs/firmware/WORKING-IMAGE.md`.
5. Consult `TROUBLESHOOT.md` for previously investigated incidents.
6. Restart using the approved command in Section 3.

Do not introduce an unapproved emulator option, firmware image, or component as a recovery workaround.

## 10. Related documentation

- `ARCHITECTURE.md` — approved architecture and network topology.
- `docs/firmware/WORKING-IMAGE.md` — firmware image identity, integrity, permissions, and recovery.
- `docs/phase-2/NETWORK-DIAG.md` — broker, MQTT, HTTP, and network diagnostics.
- `tools/gpio-observer/README.md` — observer operation and limitations.
- `TROUBLESHOOT.md` — investigated failures and resolutions.
- `docs/phase-2/INTEGRATED-READINESS.md` — integrated Milestone 2.6 verification evidence and limitations.
- `docs/phase-2/PLAN.md` — approved and frozen Phase 2 plan.
