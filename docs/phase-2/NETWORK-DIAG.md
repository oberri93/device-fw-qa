# Network and Communication Diagnostics

**Project:** Virtual Connected-Device Firmware QA
**Phase:** Phase 2 — Environment Implementation and Readiness
**Last updated:** 24 December 2026

## 1. Purpose

This document contains the operational diagnostics and verified communication behavior for the approved Phase 2 environment.

It covers:
- Mosquitto broker availability and connectivity.
- MQTT command and state topics.
- HTTP access to the Tasmota device.
- Verified HTTP Status 0 and MQTT status publication behavior.
- Tasmota telemetry interval.

For the overall network architecture, see `ARCHITECTURE.md`.

For environment startup, shutdown, and recovery procedures, see `docs/phase-2/ENVIRONMENT-LIFECYCLE.md`.

For integrated verification evidence, see `docs/phase-2/INTEGRATED-READINESS.md`.

## 2. MQTT Broker and Host Listener

The Mosquitto broker runs in a Docker container.

The host-side MQTT listener is bound to:

| Setting | Value |
|---|---|
| Container name | `mosquitto` |
| Image | `eclipse-mosquitto:2` |
| Host address | `127.0.0.1` |
| Host port | `1883` |
| Emulator guest broker address | `10.0.2.1` |
| Emulator guest broker port | `1883` |

### 2.1 Check container status

```bash
docker ps --filter name=mosquitto
```

Expected result: the `mosquitto` container is running.

### 2.2 Check the host listener

```bash
ss -lntp | grep ':1883'
```

Expected listener address:

```text
127.0.0.1:1883
```

The host listener is intentionally bound to loopback rather than exposed on all network interfaces.

### 2.3 Inspect broker logs

```bash
docker logs --tail 50 mosquitto
```

Use the logs to investigate broker startup, client connections, and connection errors.

## 3. MQTT Diagnostics

### 3.1 Approved topics

The Tasmota device uses the following MQTT topics:

| Purpose | Topic |
|---|---|
| Power command | `cmnd/tasmota_000010/POWER` |
| Command result | `stat/tasmota_000010/RESULT` |
| Reported power state | `stat/tasmota_000010/POWER` |
| Availability | `tele/tasmota_000010/LWT` |

### 3.2 Subscribe to device status

Subscribe to all status topics:

```bash
mosquitto_sub -h 127.0.0.1 -p 1883 \
  -t 'stat/tasmota_000010/#' -v
```

To observe availability messages separately:

```bash
mosquitto_sub -h 127.0.0.1 -p 1883 \
  -t 'tele/tasmota_000010/LWT' -v
```

### 3.3 Publish a power command

Power ON:

```bash
mosquitto_pub -h 127.0.0.1 -p 1883 \
  -t 'cmnd/tasmota_000010/POWER' -m 'ON'
```

Power OFF:

```bash
mosquitto_pub -h 127.0.0.1 -p 1883 \
  -t 'cmnd/tasmota_000010/POWER' -m 'OFF'
```

Expected communication for the verified ON transition:

- The command result topic reports `{"POWER":"ON"}`.
- The reported power state topic publishes `ON`.

For the verified OFF transition:

- The reported power state topic publishes `OFF`.

The GPIO observation associated with these transitions is documented in `docs/phase-2/INTEGRATED-READINESS.md`.

### 3.4 Request device status through MQTT

Request Status 0:

```bash
mosquitto_pub -h 127.0.0.1 -p 1883 \
  -t 'cmnd/tasmota_000010/STATUS' -m '0'
```

Observe the status publications using the subscriber command in Section 3.2.

## 4. HTTP Diagnostics

The emulator forwards the Tasmota guest HTTP port to the host.

| Setting | Value |
|---|---|
| Host address | `127.0.0.1` |
| Host port | `18080` |
| Guest HTTP port | `80` |

### 4.1 Request Status 0

```bash
curl -i --max-time 5 \
  'http://127.0.0.1:18080/cm?cmnd=Status%200'
```

The verified request returned:

- HTTP status `200 OK`.
- JSON content type.
- A complete Tasmota Status 0 JSON response.

The response includes device information and the current reported power state.

### 4.2 Troubleshoot HTTP connectivity

If the request fails:

1. Confirm that ESP-EMU is running.
2. Confirm that the HTTP host-forwarding configuration is present in the emulator launch command.
3. Confirm that Tasmota has HTTP API enabled.
4. Retry the request.

For the complete emulator startup command, see `docs/phase-2/ENVIRONMENT-LIFECYCLE.md`.

## 5. Verified HTTP and MQTT Status 0 Behavior

During Milestone 2.3, a Status 0 request was verified through both HTTP and MQTT observation.

The HTTP request was:

```text
http://127.0.0.1:18080/cm?cmnd=Status%200
```

The HTTP response contained the complete Status 0 JSON document.

At the same time, Tasmota published the corresponding status sections through MQTT:

| MQTT topic suffix | Corresponding JSON section |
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

### 5.1 Interpretation

The HTTP response does not travel through Mosquitto.

Tasmota processes the Status 0 command and produces outputs through separate communication paths:

- The HTTP request receives the JSON response over HTTP.
- The MQTT subscriber receives the corresponding status publications through the broker.

This behavior was verified for the tested Tasmota configuration. It should not be generalized to every HTTP command or endpoint.

## 6. Telemetry Interval

The configured Tasmota telemetry interval is 300 seconds.

This controls the periodic telemetry publication interval. It is separate from command-triggered status responses.

## 7. Evidence References

The communication behavior and diagnostic procedures in this document are supported by the Phase 2 environment verification activities.

For the consolidated Milestone 2.6 evidence, including the integrated MQTT, HTTP, GPIO observation, restart, and shutdown checks, see:

- `docs/phase-2/INTEGRATED-READINESS.md`

For the approved network architecture and endpoint relationships, see:

- `ARCHITECTURE.md`

## 8. Known Limitations

- MQTT command and reported-state behavior was verified for the documented power transitions. This does not establish coverage of every Tasmota command.
- HTTP Status 0 was verified for the tested configuration. Other HTTP commands and endpoints have not been comprehensively assessed.
- Mutating Tasmota commands through HTTP have not been established as part of the verified interface.
- MQTT authentication, TLS, and QoS behavior were not assessed as part of this phase.
- The Mosquitto host listener is bound to `127.0.0.1`; external network access to the host broker is not part of the approved configuration.
