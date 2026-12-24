# Integrated Environment Readiness Record

**Project:** Virtual Connected-Device Firmware QA
**Phase:** 2 — Environment Implementation and Readiness
**Milestone:** 2.6 — Integrated Environment Readiness Verification
**Execution date:** 24 December 2026
**Status:** Milestone 2.6 accepted; Phase 2 formally complete

## 1. Purpose

This record captures the integrated verification of the approved Phase 2
environment. It consolidates the evidence collected during one controlled
startup, communication, observation, shutdown, and restart sequence.

The approved architecture and scope were unchanged.

## 2. Environment

The verification used:

- Official, unmodified Tasmota32 16.1.0.
- ESP-EMU 1.6.0.
- The approved configured working image:
  `firmware/configured/tasmota32-working.bin`.
- The existing Mosquitto container and approved host/guest network.
- The existing Python GPIO25 observer.

The documented ESP-EMU startup command was used with HTTP forwarding,
the UART0 TCP bridge, and the co-simulation TCP listener. The command
did not use `--save-state`.

## 3. Integrated verification evidence

### 3.1 Broker and host MQTT listener

The Mosquitto container was reported running. The host listener check:

`ss -lntp | grep ':1883'`

reported a listener bound to:

`127.0.0.1:1883`

### 3.2 Firmware boot and UART

ESP-EMU started successfully using the approved working image.

The UART0 console was accessed through:

`nc 127.0.0.1 5555`

The console displayed a Tasmota `CMD:` prompt and subsequent status
output identifying firmware version `16.1.0(release-tasmota32)`.

The status output reported guest IP `10.0.2.2`, MQTT host `10.0.2.1`,
MQTT port `1883`, `MqttCount: 1`, and `HTTP_API: 1`.

### 3.3 HTTP Status 0

The following request was executed:

`curl -i --max-time 5 'http://127.0.0.1:18080/cm?cmnd=Status%200'`

Observed result:

- HTTP `200 OK`.
- Content type `application/json`.
- Tasmota 16.1.0 server response.
- Complete Status 0 JSON returned.
- The returned status reported `POWER: OFF`.

The HTTP response was obtained directly through the forwarded Tasmota
HTTP endpoint. It did not travel through Mosquitto.

### 3.4 MQTT and independent GPIO25 correlation

A subscriber monitored:

`stat/tasmota_000010/#`

The Python GPIO observer connected to the co-simulation interface and
reported the initial level:

`GPIO25 initial level: LOW`

The initial LOW observation agreed with the reported OFF state.

The following transitions were then observed in the same integrated run:

| Command | MQTT result/state observed | GPIO25 observer |
|---|---|---|
| ON | `RESULT {"POWER":"ON"}` and `POWER ON` | `HIGH` |
| OFF | `POWER OFF` | `LOW` |

The ON command result and reported state agreed with the independent
GPIO25 observation. The OFF reported state also agreed with the GPIO25
LOW observation.

This verifies the tested MQTT-to-firmware-to-virtual-GPIO state
correlation. It does not establish physical voltage, relay-contact,
or physical-load behavior.

### 3.5 Controlled shutdown and listener cleanup

The GPIO observer, MQTT subscriber, UART client, and ESP-EMU were
stopped in a controlled sequence.

ESP-EMU output reported that the co-simulation TCP client disconnected
and the observer consumer detached.

The listener check:

`ss -lntp | grep -E ':(5555|5590)\b'`

returned no output, confirming that the UART and co-simulation listeners
were released.

### 3.6 Restart verification

ESP-EMU was started again using the documented startup command and
the approved working image. The user reported that it restarted
without issues.

The HTTP Status 0 request was repeated after restart and was reported
working without issues.

This establishes that the HTTP status endpoint was operational after
the clean restart in this verification run. It does not establish
persistence of every Tasmota runtime setting or configuration item.

### 3.7 Working-image integrity

After the integrated run, the working-image SHA256 was checked.

The user confirmed that the displayed hash ended in `5b5`, matching
the ending of the approved recorded hash:

`41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`

The complete command output was not retained in this record. The
integrated run used no `--save-state` option.

## 4. Milestone 2.6 exit-criteria assessment

| Exit criterion | Evidence | Assessment |
|---|---|---|
| Firmware starts using documented procedure | Successful ESP-EMU startup and Tasmota UART status output | Met |
| Approved communication interfaces available | MQTT listener, HTTP response, UART console and co-simulation observer | Met |
| HTTP status operational | HTTP 200 and complete Status 0 JSON before and after restart | Met |
| MQTT ON/OFF communication operational | ON result/state and OFF reported state observed | Met |
| Python GPIO observation operational | Observer connected and reported initial and changed levels | Met |
| MQTT state agrees with independent GPIO observation | OFF/LOW, ON/HIGH, OFF/LOW sequence | Met |
| Environment can be stopped and restarted | Controlled shutdown, listener cleanup and successful restart | Met |
| Evidence, limitations and unresolved issues recorded | This record and related project documentation | Pending documentation review |

## 5. Limitations and boundaries

- GPIO25 observations represent the virtual GPIO pad state, not
  physical voltage or relay contacts.
- No physical relay, appliance load, heater, or temperature behavior
  was tested.
- BLE and physical hardware validation remain outside the approved scope.
- The successful HTTP check after restart applies to this tested
  environment run. It does not prove persistence of every runtime
  setting across all recovery or restart scenarios.
- The complete automated pytest end-to-end framework is not a
  Milestone 2.6 deliverable and remains reserved for Phase 4.
- The complete SHA256 output from the post-run check was not retained
  in this record; only the user's confirmation of the expected suffix
  is available here.

## 6. Final readiness assessment and project-owner acceptance

The integrated verification activities produced evidence for the
Milestone 2.6 operational checks, including MQTT-reported state
correlated with independent GPIO25 observations and a controlled
shutdown/restart.

The project owner formally accepted Milestone 2.6 and declared
Phase 2 — Environment Implementation and Readiness — complete on
24 December 2026, in accordance with the approved Phase 2 plan.

All Phase 2 completion criteria were reviewed and accepted by the
project owner. Phase 2 is formally closed.

This record is the final Milestone 2.6 evidence and readiness
assessment. It is frozen as part of the Phase 2 completion baseline.
Any later-phase findings belong in the documentation for those
phases. Corrections to factual errors remain subject to the normal
reviewed Git workflow.

## 7. Related documentation

- `docs/phase-2/PLAN.md` — approved and frozen Phase 2 plan.
- `docs/phase-2/PROGRESS.md` — current Phase 2 execution status.
- `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` — operational lifecycle.
- `docs/phase-2/NETWORK-DIAG.md` — network, MQTT and HTTP diagnostics.
- `docs/firmware/WORKING-IMAGE.md` — firmware image identity and integrity.
- `TROUBLESHOOT.md` — documented environment incidents and diagnostics.
