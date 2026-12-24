# Network and Communication Diagnostics

**Project:** Virtual Connected-Device Firmware QA
**Phase:** 2 — Environment Implementation and Readiness
**Milestone:** 2.3 — Network and Communication Readiness
**Date:** 23 December 2026

## 1. Purpose

This document provides operational checks and diagnostic procedures for the approved virtual network, MQTT broker, Tasmota MQTT communication, and HTTP status interface.

It complements the existing project documentation:

- `ARCHITECTURE.md` — authoritative network topology, endpoints, communication paths, and architecture limitations.
- `docs/phase-1/PROGRESS.md` — original feasibility and communication evidence.
- `TROUBLESHOOT.md` — investigated HTTP API incident and resolution.
- `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` — approved environment startup, shutdown, UART access, GPIO observer connection, listener cleanup and firmware-image recovery procedures.

This document does not change the approved architecture or introduce additional components.

## 2. Approved network configuration

Refer to `ARCHITECTURE.md`, Sections 5.1–5.4, for the complete architecture.

| Component | Endpoint | Purpose |
|---|---|---|
| Host MQTT broker | `127.0.0.1:1883` | Host MQTT clients |
| Tasmota MQTT broker endpoint | `10.0.2.1:1883` | Broker address used by guest firmware |
| Tasmota guest IP | `10.0.2.2` | Virtual firmware network address |
| Virtual gateway | `10.0.2.1` | Guest-to-host network gateway |
| Host HTTP forwarding | `127.0.0.1:18080` | Forwarded to guest port 80 |
| UART TCP bridge | `127.0.0.1:5555` | Host access to ESP-EMU UART0 |
| Co-simulation TCP listener | `127.0.0.1:5590` | GPIO observation interface |

The Mosquitto broker runs in Docker using `eclipse-mosquitto:2`, with container name `mosquitto`.

Docker publishes container port `1883` on host address `127.0.0.1` only.

HTTP and MQTT are separate communication paths. HTTP requests reach the Tasmota web server through port forwarding. MQTT clients communicate through Mosquitto. Tasmota command processing can produce responses on both interfaces; the HTTP response itself does not travel through Mosquitto.

## 3. Broker and host-listener diagnostics

Run these commands on the host.

### 3.1 Check broker container status

```bash
docker ps --filter name=mosquitto \
  --format 'table {{.Names}}\t{{.Status}}'
```

Expected: a running container named `mosquitto`.

If the container is not running, inspect its state and logs:

```bash
docker inspect mosquitto \
  --format 'Running={{.State.Running}} Status={{.State.Status}}'

docker logs --tail 50 mosquitto
```

### 3.2 Verify Docker port binding

```bash
docker inspect mosquitto \
  --format 'NetworkMode={{.HostConfig.NetworkMode}} PortBindings={{json .HostConfig.PortBindings}} NetworkPorts={{json .NetworkSettings.Ports}}'
```

Expected configuration:

- Docker network mode: `default` (bridge).
- Container port: `1883/tcp`.
- Host IP: `127.0.0.1`.
- Host port: `1883`.

### 3.3 Verify host listener

```bash
ss -lntp | grep ':1883'
```

Expected: a listener bound to `127.0.0.1:1883`.

The broker may listen on `0.0.0.0:1883` inside its container. This describes the container's own listening socket and does not establish that the host publishes the port on every interface. Verify the Docker binding and host listener separately.

Keep the host binding restricted to loopback.

## 4. MQTT diagnostics

### 4.1 Check MQTT client utilities

```bash
command -v mosquitto_pub
command -v mosquitto_sub
```

Both commands should resolve to installed MQTT client utilities.

### 4.2 Subscribe to Tasmota status messages

```bash
mosquitto_sub -h 127.0.0.1 -p 1883 \
  -t 'stat/tasmota_000010/#' -v
```

Stop the subscriber with `Ctrl+C`.

Relevant topic families:

| Topic family | Purpose |
|---|---|
| `cmnd/tasmota_000010/...` | Commands sent to Tasmota |
| `stat/tasmota_000010/...` | Command results and reported status |
| `tele/tasmota_000010/...` | Telemetry and availability |

Important topics include:

- `stat/tasmota_000010/RESULT`
- `stat/tasmota_000010/POWER`
- `tele/tasmota_000010/LWT`

LWT messages report availability. Interpret retained messages and connection timing carefully: a retained `Offline` value may be received before a reconnect publishes `Online`.

### 4.3 Query current POWER state

Keep a subscriber running on `stat/tasmota_000010/#`, then run this command in another host terminal:

```bash
mosquitto_pub -h 127.0.0.1 -p 1883 \
  -t 'cmnd/tasmota_000010/POWER' -n
```

Expected response topics:

```text
stat/tasmota_000010/RESULT
stat/tasmota_000010/POWER
```

The response reports the firmware's command result and current POWER state. This is a state query, not an ON/OFF transition test.

MQTT-reported state does not independently prove that GPIO25 changed.

### 4.4 Diagnostic interpretation

- No host listener: inspect the broker container and Docker port binding.
- Broker running but host MQTT connection fails: check the host endpoint and MQTT client command.
- Host MQTT works but Tasmota is not connected: inspect Tasmota UART output and its configured broker endpoint.
- `RESULT` received but expected state response is absent: inspect the command and firmware response.
- LWT changes from `Offline` to `Online`: this indicates an availability transition, not GPIO output behavior.

Do not infer a root cause from a disconnect log alone. Correlate broker logs, UART output, and client observations.

## 5. HTTP diagnostics

### 5.1 Check the Tasmota web interface

```bash
curl -i --max-time 5 'http://127.0.0.1:18080/'
```

Expected: HTTP `200 OK`, with an HTML response served by Tasmota.

This verifies the HTTP forwarding path and web interface. It does not, by itself, verify the command API.

### 5.2 Retrieve Tasmota status

```bash
curl -i --max-time 5 \
  'http://127.0.0.1:18080/cm?cmnd=Status%200'
```

Expected:

- HTTP `200 OK`.
- JSON response containing the Tasmota `Status 0` sections.
- Firmware, network, MQTT, and device status information.

The working configuration has `HTTP_API:1`. The configuration change used to enable the HTTP API is documented in `TROUBLESHOOT.md`.

If the command endpoint fails, inspect the HTTP response and UART output. Do not assume that successful access to the web interface means the command API is enabled.

### 5.3 HTTP security boundary

Keep host HTTP forwarding bound to `127.0.0.1:18080`. Do not expose it externally without a separate security review.

Successful `Status 0` retrieval establishes read-only status access in this configuration. It does not establish that all mutating HTTP commands are supported or safe.

## 6. Verified HTTP and MQTT Status 0 behavior

### 6.1 Controlled observation

A host MQTT subscriber was started:

```bash
mosquitto_sub -h 127.0.0.1 -p 1883 \
  -t 'stat/tasmota_000010/#' -v
```

While it was running, this HTTP request was issued:

```bash
curl -sS --max-time 5 \
  'http://127.0.0.1:18080/cm?cmnd=Status%200'
```

The HTTP request returned the complete `Status 0` JSON response.

The MQTT subscriber simultaneously received corresponding status sections on these topics:

```text
stat/tasmota_000010/STATUS
stat/tasmota_000010/STATUS1
stat/tasmota_000010/STATUS2
stat/tasmota_000010/STATUS3
stat/tasmota_000010/STATUS4
stat/tasmota_000010/STATUS5
stat/tasmota_000010/STATUS6
stat/tasmota_000010/STATUS7
stat/tasmota_000010/STATUS10
stat/tasmota_000010/STATUS11
```

The MQTT payloads correspond to the HTTP JSON sections:

| MQTT topic suffix | HTTP JSON section |
|---|---|
| `STATUS` | `Status` |
| `STATUS1` | `StatusPRM` |
| `STATUS2` | `StatusFWR` |
| `STATUS3` | `StatusLOG` |
| `STATUS4` | `StatusMEM` |
| `STATUS5` | `StatusNET` |
| `STATUS6` | `StatusMQT` |
| `STATUS7` | `StatusTIM` |
| `STATUS10` | `StatusSNS` |
| `STATUS11` | `StatusSTS` |

Corresponding values included matching firmware, network, MQTT, uptime, time, and POWER information.

### 6.2 Interpretation

For the tested `Status 0` request and current configuration:

1. Tasmota processes the HTTP command.
2. Tasmota returns the complete status JSON over HTTP.
3. Tasmota also publishes the corresponding status sections over MQTT.
4. The HTTP response does not pass through Mosquitto. Tasmota produces the two outputs over separate communication paths.

The MQTT status publications were correlated with the HTTP request. They were not assumed to be periodic telemetry.

### 6.3 Scope limitation and future QA relevance

This behavior has been verified for `Status 0` in the current configuration only. Do not generalize it to all HTTP commands.

This observation is a candidate for Phase 3 test design:

- Issue `Status 0`.
- Capture the HTTP JSON response.
- Capture the corresponding MQTT status publications.
- Map the corresponding sections.
- Compare values and check for missing sections or mismatches.

Both interfaces report firmware-generated information. Agreement is a cross-interface consistency check, not independent proof of physical output or relay operation. GPIO observation remains a separate verification path.

## 7. Telemetry interval and response timing

The observed `TelePeriod` configuration is `300` seconds.

`TelePeriod` controls periodic telemetry reporting. It does not prevent event-driven command responses or the status publications generated by an explicit `Status 0` request.

The absence of periodic telemetry during a short observation window does not prove that MQTT is disconnected. Use an explicit query and monitor its expected response topics when checking request-response communication.

## 8. Evidence references

- `ARCHITECTURE.md`, Sections 5.1–5.4: approved network topology and communication interfaces.
- `docs/phase-1/PROGRESS.md`, Section 3.6: HTTP status retrieval and initial API limitation.
- `docs/phase-1/PROGRESS.md`, Section 3.11: broker configuration, Tasmota MQTT connection, command results, and reported state.
- `docs/phase-1/PROGRESS.md`, Section 3.12: broker interruption, LWT behavior, reconnection, and telemetry recovery.
- `TROUBLESHOOT.md`: HTTP command endpoint incident, API configuration, successful status request, and security notes.

The HTTP/MQTT `Status 0` correlation in Section 6 was verified during Milestone 2.3 on 23 December 2026.

## 9. Known limitations

- MQTT result and state topics contain firmware-reported information; they do not independently prove GPIO output changes.
- HTTP `Status 0` and its corresponding MQTT publications are verified for this configuration; equivalent behavior for other commands has not been established.
- General mutating HTTP command behavior is not established by the successful read-only status request.
- MQTT QoS, TLS, and production-grade authentication/security coverage are not established by the recorded evidence.
- The host broker is intentionally bound to loopback for this local test environment.
- This document does not establish a complete automated end-to-end QA sequence.


## 10. Integrated Milestone 2.6 verification

During the integrated environment verification on 24 December 2026:

- The Mosquitto container was running.
- The host MQTT listener was observed on `127.0.0.1:1883`.
- Tasmota status output reported `MqttCount: 1`.
- HTTP Status 0 returned HTTP `200 OK` and complete JSON before
  and after the controlled emulator restart.
- The MQTT ON command produced `RESULT {"POWER":"ON"}` and
  reported `POWER ON`.
- The GPIO observer independently reported GPIO25 HIGH.
- The MQTT OFF state was reported as `OFF`, and the observer
  reported GPIO25 LOW.

The observer initially reported GPIO25 LOW, agreeing with the
initial OFF state. The tested correlation was therefore:

| MQTT-reported state | Independent GPIO25 observation |
|---|---|
| OFF | LOW |
| ON | HIGH |
| OFF | LOW |

This was an integrated cross-interface and GPIO observation in one
controlled run. GPIO25 represents the virtual GPIO pad state, not
physical voltage or relay contacts.

After controlled shutdown, the UART and co-simulation listeners were
confirmed released. The environment was restarted using the documented
procedure, and HTTP Status 0 was reported working after restart.

The complete integrated evidence and limitations are recorded in
`docs/phase-2/INTEGRATED-READINESS.md`.
