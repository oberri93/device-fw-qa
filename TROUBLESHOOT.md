# Troubleshooting Record

This document records identified environment issues, their causes, corrective actions, and diagnostic guidance.

## Incident: Tasmota HTTP Command Endpoint Returns an Empty Reply

**Date:** 23 December 2026  
**Firmware:** Tasmota32 16.1.0  
**Emulator:** ESP-EMU 1.6.0  
**Status:** Resolved

### 1. Symptoms

The Tasmota web interface was reachable through the approved host port forwarding:

`http://127.0.0.1:18080/`

The root page returned HTTP 200 OK.

However, HTTP command requests returned an empty reply:

- `/cm?cmnd=Status%200`
- `/cm?cmnd=Power`
- `/cm`

Curl reported:

`curl: (52) Empty reply from server`

The host TCP connection to port 18080 succeeded.

### 2. Initial Diagnosis

The following checks established that:

- ESP-EMU was running.
- The HTTP forwarding listener on `127.0.0.1:18080` was active.
- The Tasmota root web page responded successfully.
- The failure was specific to the `/cm` command endpoint.

Direct host access to guest IP `10.0.2.2` timed out. This was not a valid test of guest HTTP reachability because the guest IP belongs to ESP-EMU's user-mode network.

### 3. Configuration Inspection Through UART

The UART0 console was accessed through:

`nc 127.0.0.1 5555`

A read-only Status 0 command confirmed that the firmware was operational.

The relevant Status 5 values before correction were:

- `Webserver`: 2 (Admin)
- `HTTP_API`: 0

The web server was already in Admin mode. Changing Webserver mode was therefore not the appropriate correction.

### 4. Root Cause and Correction

The HTTP API Referer security setting was preventing the `/cm` requests from succeeding.

The correction was performed through the UART console:

`SetOption128 1`

This enabled HTTP API access without the Referer restriction.

The subsequent status response reported:

`"HTTP_API":1`

No firmware binary or ESP-EMU network configuration was changed.

### 5. Verification

After the setting change, the following request succeeded:

```bash
curl -i --max-time 5 \
  'http://127.0.0.1:18080/cm?cmnd=Status%200'
```

Observed result:

- HTTP/1.1 200 OK
- Content-Type: application/json
- Server: Tasmota/16.1.0
- Complete Status 0 JSON response returned.

The response also confirmed:

- `Webserver`: 2
- `HTTP_API`: 1
- Guest IP: `10.0.2.2`
- MQTT host: `10.0.2.1`
- MQTT port: `1883`

### 6. Security Consideration

`SetOption128 1` removes the HTTP Referer restriction for API commands.

The approved host forwarding must remain bound to loopback:

`127.0.0.1:18080`

Do not expose this command interface on an external network without reviewing and explicitly approving the security implications.

### 7. Persistence and Integrated Verification

The original correction was made during the earlier configuration investigation.

During Milestone 2.6 on 24 December 2026, the HTTP Status 0 endpoint was operational after a controlled emulator shutdown and restart.

This confirms endpoint operation after the tested restart. It does not establish persistence of every Tasmota runtime setting across all restart or recovery scenarios.

The integrated evidence is recorded in `docs/phase-2/INTEGRATED-READINESS.md`.

### 8. Lessons

- A successful root page request does not prove that the HTTP command API is accessible.
- Check Tasmota HTTP API security settings before changing emulator networking.
- Use UART for configuration diagnosis when HTTP command access is restricted.
- Verify corrections through the same interface that originally failed.
- Preserve the factory firmware image and avoid unnecessary firmware changes.

---

## Incident: UART Console Connection Unavailable

**Date:** 23 December 2026  
**Component:** ESP-EMU UART0 TCP bridge  
**Status:** Diagnostic procedure documented

### 1. Symptoms

The UART console cannot be accessed through the expected host endpoint:

`127.0.0.1:5555`

### 2. Diagnosis

Check whether ESP-EMU is running and whether its startup output reports the UART TCP server listening on:

`127.0.0.1:5555`

Check whether the host listener exists:

```bash
ss -lntp | grep -E ':5555\b'
```

If no listener is present, verify that ESP-EMU was launched with:

`--uart-tcp 127.0.0.1:5555`

If the port is already occupied, identify the owning process before attempting another emulator startup.

### 3. Recovery

1. Confirm that the intended ESP-EMU instance is running.
2. Confirm that its startup command includes the approved UART TCP option.
3. If another process owns port 5555, identify and resolve that conflict before restarting the environment.
4. Once the listener is available, reconnect using the normal UART connection procedure documented in `docs/phase-2/ENVIRONMENT-LIFECYCLE.md`.

### 4. Verification and Limitations

Normal UART access was verified during Milestone 2.5. The connection displayed Tasmota console output, including a `CMD:` prompt.

The diagnostic procedure above identifies the checks and recovery path for an unavailable UART connection. A separate induced UART failure was not performed, so no specific failure root cause is claimed.

---

## Incident: GPIO Observer Cannot Attach to ESP-EMU

**Date:** 23 December 2026  
**Component:** ESP-EMU co-simulation TCP listener and GPIO observer  
**Status:** Known startup configuration issue; correction documented

### 1. Symptoms

The GPIO observer cannot establish its connection to the expected endpoint:

`127.0.0.1:5590`

The observer requires the ESP-EMU co-simulation TCP listener.

### 2. Root Cause

ESP-EMU was started without the co-simulation TCP startup option.

The UART TCP bridge and co-simulation TCP listener are separate interfaces. Starting the UART bridge does not automatically enable the co-simulation listener.

### 3. Correction

Start ESP-EMU with the approved co-simulation option:

`--cosim-tcp 127.0.0.1:5590`

The complete approved startup command is documented in:

`docs/phase-2/ENVIRONMENT-LIFECYCLE.md`

Do not treat `--uart-tcp 127.0.0.1:5555` as a replacement for the co-simulation option.

### 4. Verification

When the co-simulation listener is enabled, ESP-EMU startup output reports the listener on:

`127.0.0.1:5590`

When the observer attaches, ESP-EMU reports a TCP client connection and observer registration.

The verified Milestone 2.5 connection included:

- TCP client connected.
- Consumer registered as `gpio25-observer`.
- Observer reported `GPIO25 initial level: LOW`.

The observer reads the virtual GPIO pad state. It does not drive the pin or measure physical voltage.

### 5. Recovery Checks

If attachment still fails:

1. Confirm that ESP-EMU is running.
2. Confirm that its startup command includes `--cosim-tcp 127.0.0.1:5590`.
3. Check whether the listener exists:

   ```bash
   ss -lntp | grep -E ':5590\b'
   ```

4. Confirm that no previous emulator instance or unrelated process is occupying the endpoint.
5. Restart the approved environment if necessary, then retry the observer.

Refer to `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` for the complete startup and shutdown sequence.

### 6. Limitations

The co-simulation listener and observer attachment were verified during Milestone 2.5.

The missing startup option is the identified configuration issue. Other possible connection failures should be diagnosed from actual emulator and observer output rather than assumed to have the same cause.
