# Troubleshooting Record

## Incident: Tasmota HTTP Command Endpoint Returns an Empty Reply

**Date:** 23 December 2026  
**Firmware:** Tasmota32 16.1.0  
**Emulator:** ESP-EMU 1.6.0  
**Status:** Resolved

### 1. Symptoms

The Tasmota web interface was reachable through the approved host
port forwarding:

`http://127.0.0.1:18080/`

The root page returned:

- HTTP 200 OK
- Server: Tasmota/16.1.0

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
- The HTTP forwarding listener on 127.0.0.1:18080 was active.
- The Tasmota root web page responded successfully.
- The failure was specific to the `/cm` command endpoint.

Direct host access to guest IP 10.0.2.2 timed out. This was not a valid test of guest HTTP reachability because the guest IP belongs to ESP-EMU's user-mode network.

### 3. Configuration Inspection Through UART

The UART0 console was accessed through:

`nc 127.0.0.1 5555`

A read-only `Status 0` command confirmed the firmware was operational.

The relevant `Status 5` values before correction were:

- `Webserver`: 2 (Admin)
- `HTTP_API`: 0

The web server was already in Admin mode. Therefore, changing Webserver mode was not the appropriate correction.

### 4. Root Cause and Correction

The HTTP API Referer security setting was preventing the `/cm` requests
from succeeding.

The correction was performed through the UART console:

`SetOption128 1`

This enabled HTTP API access without the Referer restriction.

The subsequent status response reported:

`"HTTP_API":1`

No firmware binary or ESP-EMU network configuration was changed.

### 5. Verification

After the setting change, the following request succeeded:

`curl -i --max-time 5 'http://127.0.0.1:18080/cm?cmnd=Status%200'`

Observed result:

- HTTP/1.1 200 OK
- Content-Type: application/json
- Server: Tasmota/16.1.0
- Complete Status 0 JSON response returned.

The response also confirmed:

- `Webserver`: 2
- `HTTP_API`: 1
- Guest IP: 10.0.2.2
- MQTT host: 10.0.2.1
- MQTT port: 1883

### 6. Security Consideration

SetOption128 1 removes the HTTP Referer restriction for API commands.

The approved host forwarding must remain bound to loopback:

`127.0.0.1:18080`

Do not expose this command interface on an external network without
reviewing and explicitly approving the security implications.

### 7. Persistence Note

The emulator is launched with `--save-state`, which saves emulated
flash/NVS state on emulator exit.

The setting was observed active after the command and successful HTTP
verification. Persistence across a subsequent clean emulator shutdown
and restart has not yet been separately reverified for this incident.

### 8. Lessons

- A successful root page request does not prove that the HTTP command API is accessible.
- Check Tasmota HTTP API security settings before changing emulator networking.
- Use UART for configuration diagnosis when HTTP command access is restricted.
- Verify corrections through the same interface that originally failed.
- Preserve the factory firmware image and avoid unnecessary firmware changes.

