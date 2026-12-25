

# Phase 1 Investigation Report

**Project:** Virtual Connected-Device Firmware QA
**Phase:** Phase 1 — Feasibility Investigation and Architecture Approval
**Status:** Completed and formally accepted
**Acceptance date:** 23 December 2026

---

## 1. Purpose and investigation approach

Phase 1 investigated whether a free, open-source virtual environment could support meaningful firmware QA activities for a connected-device scenario without requiring physical hardware.

The objective was to identify and validate a feasible architecture that could support:

- Running existing device firmware in an emulator.
- Controlling the emulated device through a network interface.
- Communicating with the firmware through MQTT.
- Observing firmware-reported device state.
- Observing selected virtual GPIO behaviour independently.
- Establishing a repeatable environment suitable for subsequent QA work.

The investigation followed a practical feasibility approach:

1. Identify candidate firmware and emulation options.
2. Inspect the firmware image and confirm its target architecture.
3. Establish whether the firmware could boot in the selected emulator.
4. Investigate available control and diagnostic interfaces.
5. Verify whether MQTT communication could operate between the firmware and a host-side broker.
6. Investigate whether virtual GPIO behaviour could be observed independently.
7. Identify limitations, exclusions, and remaining implementation work.
8. Consolidate the findings into an architecture proposal for formal approval.

The investigation was intended to establish feasibility and approve an architecture. It was not intended to deliver a production appliance implementation or a complete automated QA framework.

## 2. Initial objective and constraints

The initial project concept was a virtual connected smart appliance that could be used as a firmware QA target.

The environment needed to be:

- Free to use.
- Based on open-source components.
- Runnable on the available Ubuntu development machine.
- Suitable for repeatable firmware startup and testing.
- Accessible through network interfaces.
- Capable of exposing observable device behaviour.

The project did not have physical appliance hardware available. Consequently, the investigation had to distinguish between behaviour that could be demonstrated in a virtual environment and behaviour that would require physical hardware.

The investigation was therefore focused on firmware execution, communication, command handling, reported state, and virtual GPIO observation—not physical appliance performance.

## 3. Initial concepts and alternatives

### 3.1 Virtual smart-appliance concept

The initial concept considered a virtual appliance with a controllable operating state and a temperature-related behaviour.

This was useful for defining the intended QA scenario, but it introduced an important distinction:

- Firmware behaviour could potentially be tested using an existing firmware image.
- A realistic thermal response would require a separate model or sensor simulation.
- Physical heating behaviour could not be established without physical hardware.

A thermal model and virtual temperature sensor would therefore introduce additional implementation and validation requirements beyond the core firmware-emulation investigation.

### 3.2 Firmware-based approach

The investigation considered using existing firmware rather than developing a new firmware application.

This approach offered several advantages:

- It provided a real firmware codebase and existing device functionality.
- It avoided making firmware development itself a prerequisite.
- It allowed the project to focus on firmware QA activities.
- It provided existing communication and device-control interfaces to investigate.

Tasmota was selected for further feasibility investigation.

### 3.3 Scope consolidation

The investigation narrowed the initial smart-appliance concept to a connected device configured as a generic ON/OFF smart switch.

This provided a controllable firmware target without requiring a simulated heating system.

The final architecture deliberately excluded a thermal model and virtual temperature sensor. Those features were not necessary to establish the feasibility of firmware execution, MQTT control, HTTP diagnostics, and GPIO observation.

## 4. Firmware selection and image investigation

### 4.1 Selected firmware

The investigation selected the official Tasmota32 release firmware, version 16.1.0, for the ESP32 target.

The firmware release source was:

`https://ota.tasmota.com/tasmota32/release-16.1.0/tasmota32.factory.bin`

The factory image was retained as the reference image for the investigation.

### 4.2 Factory image fingerprint

The factory image SHA-256 fingerprint recorded during the investigation was:

```text
3a41b7aa509979882ffba406a9576b1cbe390a4ed3799609d3a086c0fb87749f
```

This fingerprint provides a reference for identifying the original firmware image independently of subsequent configuration work.

### 4.3 Image inspection

The image was inspected using `esptool` version 5.7.0.

The inspection identified an ESP32 firmware image with a 4 MB flash layout and an ESP-IDF 5.5.5 build environment.

The partition layout recorded during the investigation was:

```text
# Name,    Type, SubType, Offset,   Size, Flags
nvs,       data, nvs,     0x9000,   20K,
otadata,   data, ota,     0xe000,   8K,
safeboot,  app,  factory, 0x10000,  832K,
app0,      app,  ota_0,   0xe0000,  2880K,
spiffs,    data, spiffs,  0x3b0000, 320K,
```

The inspected application images included:

| Partition | Image size | Segments | Entry point |
|---|---:|---:|---:|
| `safeboot` | 851,968 bytes | 6 | `0x40081230` |
| `app0` | 2,242,720 bytes | 6 | `0x40082c5c` |

The inspection established that the selected image was an ESP32 firmware image with a partition layout that could be investigated using the selected emulator.

## 5. Emulator selection and feasibility

### 5.1 Selected emulator

ESP-EMU version 1.6.0 was selected for further investigation.

The source checkout used during the investigation was:

```text
/tmp/esp-emulator-v1.6.0
```

The source revision recorded was:

```text
4e3f2e00b798f093b1a1fab2edeacc90db3e7384
```

The executable was available at:

```text
/home/berrima/.local/bin/esp-emu
```

The emulator provided the required foundation for investigating ESP32 firmware execution and virtual peripheral behaviour.

### 5.2 Development environment

The investigation environment was based on:

| Component | Environment |
|---|---|
| Operating system | Ubuntu 22.04 |
| Host architecture | x86_64 |
| Development machine | ThinkPad T480 |
| Python | 3.10.12 |
| Firmware target | ESP32 |
| Emulator | ESP-EMU 1.6.0 |

### 5.3 Emulator capabilities relevant to the project

The investigation focused on the following emulator capabilities:

- Loading and executing the ESP32 firmware image.
- Providing virtual network connectivity.
- Forwarding host connections to the emulated device.
- Exposing the emulated UART console over TCP.
- Providing a TCP co-simulation interface for virtual GPIO observation.

The investigation treated these as separate interfaces. In particular, the UART TCP bridge and co-simulation TCP listener serve different purposes.

## 6. First firmware boot

The first boot investigation established that the selected firmware could execute in ESP-EMU.

The boot output included:

```text
rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
HDW: ESP32-D0WDQ6-V3 v3.0 (PSRAM)
UFS: FlashFS mounted ...
CFG: Use defaults
Project tasmota - Tasmota Version 16.1.0(release-tasmota32)-3.3.12(2026-12-17T15:32:06)
WIF: WifiManager active for 3 minutes
HTP: Web server active ... IP address 192.168.4.1
```

This demonstrated that:

- The emulator could start the firmware.
- The firmware reached its startup sequence.
- Tasmota initialized its web server.
- The firmware entered its initial Wi-Fi configuration mode.

The initial Wi-Fi configuration state was an expected part of first-start investigation. Further configuration and network investigation were required before the device could be used as a connected test target.

## 7. HTTP access and firmware diagnostics

### 7.1 Host-to-guest HTTP forwarding

The investigation configured host port forwarding so that the firmware's HTTP interface could be accessed from the host.

The forwarding configuration used:

```text
hostfwd=tcp:127.0.0.1:18080-:80
```

This exposed the emulated device's HTTP service through:

```text
http://127.0.0.1:18080/
```

The host-side HTTP interface provided a convenient way to investigate firmware commands and status responses without requiring a connection directly to the guest network.

### 7.2 Initial HTTP response

The following command was used to inspect the root endpoint:

```bash
curl -i http://127.0.0.1:18080/
```

The root endpoint returned an HTTP redirect.

The redirect demonstrated that the HTTP service was reachable, but it did not by itself establish that the firmware command API was operational.

### 7.3 Status command

The investigation then queried the Tasmota status command:

```bash
curl -i "http://127.0.0.1:18080/cm?cmnd=Status%200"
```

The request returned an HTTP 200 response containing JSON status information.

This established that the firmware's HTTP command interface could be used to retrieve device diagnostics through the host-forwarded port.

### 7.4 HTTP command protection

During investigation of mutating HTTP commands, the firmware returned a Referer-related denial:

```text
HTP: Referer '' denied. Use 'SO128 1' for HTTP API commands. 'Webpassword' is recommended.
```

This demonstrated that successful access to a read-only status endpoint did not automatically mean that all HTTP commands would be accepted.

The firmware's HTTP command protection had to be considered when investigating configuration changes.

The project did not treat an HTTP request as successful merely because the HTTP service was reachable. The actual response and resulting firmware behaviour had to be checked.

## 8. GPIO and relay configuration

### 8.1 Generic device configuration

The selected firmware was configured for a generic ON/OFF smart-switch scenario.

The investigation identified GPIO25 as the intended virtual relay output.

The relevant Tasmota module information included:

```json
{"Module":{"1":"ESP32-DevKit"}}
```

The relay capability value used for the GPIO assignment was `224`.

### 8.2 Relay assignment

The GPIO assignment command investigated was:

```bash
curl -i --max-time 5 \
  "http://127.0.0.1:18080/cm?cmnd=GPIO25%20224"
```

The response included:

```json
"GPIO25":{"Relay1":224}
```

This established the intended mapping:

| Firmware function | GPIO |
|---|---|
| Relay1 | GPIO25 |

### 8.3 Intended output behaviour

The selected configuration used an active-high output convention:

| Device state | GPIO25 virtual output |
|---|---|
| OFF | LOW |
| ON | HIGH |

This mapping provided a simple and observable relationship between a firmware power command and the virtual GPIO output.

The investigation did not establish physical relay-contact behaviour or electrical voltage. GPIO observation in this project refers to the emulator's virtual GPIO state.

## 9. Firmware restart and configuration persistence

The investigation distinguished between restarting the firmware inside the emulator and restarting the emulator process itself.

The Tasmota internal restart command investigated was:

```bash
curl -i --max-time 5 \
  "http://127.0.0.1:18080/cm?cmnd=Restart%201"
```

This command was used to investigate firmware restart behaviour.

The investigation also considered emulator state persistence and the effect of saving emulator state.

The original factory image was retained as a reference. Configuration work was separated from the original firmware image so that the configured image could be distinguished from the factory image.

The configured image fingerprint recorded later as the working-image reference was:

```text
a57a3925df869e5269a8faf4b3a091e365c3028d13bc72eeb3d55b442a1d6e73
```

The investigation established the importance of preserving a known factory image and tracking the configured image separately.

A saved emulator state is not equivalent to proving that every firmware setting is persistently stored in the firmware image. Those are separate behaviours and must not be conflated.

## 10. Independent virtual GPIO observation

### 10.1 Reason for investigation

A firmware-reported power state is not independent evidence that the corresponding GPIO output changed.

For this reason, the investigation explored whether the emulator could expose virtual GPIO state through a separate observation interface.

ESP-EMU's co-simulation interface provided a way to observe virtual GPIO behaviour independently of the Tasmota MQTT state messages.

### 10.2 Co-simulation support

The investigation examined the emulator's Python co-simulation support, including:

```text
tools/cosim_tcp/wire.py
tools/cosim_tcp/device.py
tools/cosim-tcp.py
```

The GPIO observation approach used the co-simulation protocol to claim watch access to the selected pin.

The relevant GPIO claim construction included:

```python
def gpio_claim(drive_pins, watch_pins=0, edge_pins=0):
    g = field(1, varint(drive_pins)) + field(2, varint(watch_pins))
    if edge_pins:
        g += field(4, varint(edge_pins))
    return ld(1, g)
```

The observer was intended to watch GPIO25 rather than drive it.

### 10.3 Observer implementation investigation

A temporary observer was created during the investigation:

```text
/tmp/gpio_observer.py
```

Its syntax was checked using:

```bash
python3 -m py_compile /tmp/gpio_observer.py
```

This provided an initial check that the observer script was syntactically valid before testing its connection to the emulator.

The observation approach was based on the virtual GPIO pad state exposed by ESP-EMU.

### 10.4 Important observation boundary

The observer does not measure physical voltage.

It does not establish:

- A physical relay contact changing state.
- A real electrical signal at a hardware pin.
- A connected appliance load being switched.
- A heater or other physical output operating.

It provides evidence of the virtual GPIO state reported by the emulator.

## 11. Co-simulation connectivity failure and diagnosis

### 11.1 Initial connection problem

During the investigation, the GPIO observer could not connect to the expected co-simulation TCP endpoint.

The emulator's UART TCP interface was already being used, but that did not mean that the separate co-simulation listener was active.

This exposed an important distinction:

- UART TCP provides access to the serial console.
- Co-simulation TCP provides access to the emulator's co-simulation interface.

Starting one does not automatically start the other.

### 11.2 Process and listener investigation

The following commands were used to inspect the running emulator process and the expected listener:

```bash
pgrep -af esp-emu
```

```bash
ss -lntp | grep ':5590'
```

The investigation identified that the emulator process had not been started with the co-simulation TCP option.

The UART TCP option alone was insufficient.

### 11.3 Corrective finding

The emulator must be started with the separate co-simulation listener enabled:

```text
--cosim-tcp 127.0.0.1:5590
```

The UART bridge remains a separate option:

```text
--uart-tcp 127.0.0.1:5555
```

This diagnosis resolved the distinction between the two interfaces and established the required startup configuration for subsequent GPIO observation work.

## 12. MQTT connectivity and device control

### 12.1 Broker selection

The investigation selected Mosquitto as the MQTT broker.

The broker was run using the Docker image:

```text
eclipse-mosquitto:2
```

The container name used was:

```text
mosquitto
```

The host-side MQTT listener was exposed on:

```text
127.0.0.1:1883
```

This provided a local broker endpoint for host-side MQTT clients and the emulated firmware.

### 12.2 Host and guest network relationship

The investigation established the network relationship between the host and the emulated device.

The relevant addresses were:

| Component | Address |
|---|---|
| Emulator guest | `10.0.2.2` |
| Emulator network gateway | `10.0.2.1` |
| Host MQTT listener | `127.0.0.1:1883` |
| MQTT endpoint used by guest | `10.0.2.1:1883` |

The firmware therefore needed to connect to the gateway-side host address rather than the host's loopback address.

The broker's host-side listener remained bound to loopback. The emulator's networking configuration provided the guest-to-host path.

### 12.3 MQTT communication test

A local MQTT test was performed during the investigation and reported:

```text
MQTT_TEST_OK
```

The firmware's MQTT configuration was then investigated using the guest-reachable broker address.

The Tasmota status information later showed:

```text
MqttHost: 10.0.2.1
MqttPort: 1883
MqttCount: 1
```

This provided evidence that the firmware had established an MQTT connection to the broker.

### 12.4 MQTT topics

The investigation identified the following Tasmota MQTT topics for the device:

| Purpose | Topic |
|---|---|
| Power command | `cmnd/tasmota_000010/POWER` |
| Command result | `stat/tasmota_000010/RESULT` |
| Reported power state | `stat/tasmota_000010/POWER` |
| Availability | `tele/tasmota_000010/LWT` |

These topics provided the command, result, reported-state, and availability paths needed for the connected-device scenario.

### 12.5 MQTT power command

An OFF command was sent using:

```bash
mosquitto_pub -h 127.0.0.1 -p 1883 \
  -t 'cmnd/tasmota_000010/POWER' -m 'OFF'
```

The UART output included:

```text
MQT: stat/tasmota_000010/RESULT = {"POWER":"OFF"}
MQT: stat/tasmota_000010/POWER = OFF
```

This demonstrated that the firmware processed the MQTT power command and published both a command result and a reported power state.

The investigation established that MQTT could be used as the external control interface for the virtual device.

## 13. MQTT interruption and recovery investigation

### 13.1 Broker interruption

The investigation considered the behaviour of the firmware when the MQTT broker became unavailable.

The broker was stopped using:

```bash
docker stop mosquitto
```

It was subsequently started again using:

```bash
docker start mosquitto
```

This provided a controlled way to investigate broker interruption and recovery without changing the firmware image.

### 13.2 Availability reporting

The investigation considered Tasmota's Last Will and Testament availability topic:

```text
tele/tasmota_000010/LWT
```

The availability topic was relevant to determining whether the firmware reported its MQTT connection status.

The broker interruption and recovery investigation informed the decision to retain availability monitoring as part of the environment's communication interfaces.

### 13.3 Telemetry interval

The investigation examined Tasmota's telemetry interval configuration.

The status command used to inspect or configure the telemetry period was:

```text
TelePeriod
```

The investigation considered the default telemetry interval of 300 seconds and a shorter temporary interval of 10 seconds to make recovery observations more convenient.

A shorter interval is useful during focused diagnostics, but it should not be confused with the intended normal operating configuration.

### 13.4 Emulator lifetime

The emulator timeout was also considered because the virtual device must remain available long enough to perform communication and recovery checks.

The investigation used a longer timeout configuration for this purpose.

The broker interruption investigation established that the emulator lifecycle and broker lifecycle must both be considered when interpreting connectivity and availability behaviour.

## 14. Emulator lifecycle and state-saving considerations

The investigation identified that the emulator process, firmware runtime, broker, and host-side observer have separate lifecycles.

These components must be started and stopped deliberately.

The investigation also identified that saving emulator state should not be treated as a routine startup requirement.

In particular:

- The factory firmware image should remain available as a reference.
- The configured working image should be tracked separately.
- Emulator state-saving should be used intentionally when configuration persistence is being investigated.
- A normal emulator restart should not silently overwrite the working firmware image.
- A successful firmware restart does not independently prove persistence across every possible shutdown or restart scenario.

These distinctions informed the later environment lifecycle documentation.

## 15. Architecture decisions and scope consolidation

The investigation findings were consolidated into the following architecture.

### 15.1 Approved architecture

| Layer | Selected component | Purpose |
|---|---|---|
| Firmware | Official Tasmota32 16.1.0 | Existing firmware under test |
| Target | ESP32 Xtensa LX6 | Firmware target architecture |
| Emulator | ESP-EMU 1.6.0 | Virtual firmware execution |
| Device configuration | Generic ON/OFF smart switch | Simple controllable device behaviour |
| Virtual output | Relay1 mapped to GPIO25 | Observable output state |
| MQTT broker | Mosquitto in Docker | Device messaging |
| HTTP interface | Tasmota HTTP command/status API | HTTP status/diagnostics; mutating control not verified |
| UART interface | ESP-EMU UART TCP bridge | Firmware console |
| GPIO observation | ESP-EMU co-simulation TCP interface | Independent virtual GPIO observation |
| Host automation language | Python | Future QA tooling and test automation |

### 15.2 Network and interface decisions

The investigation established the following interface arrangement:

| Interface | Host endpoint or address | Purpose |
|---|---|---|
| HTTP forwarding | `127.0.0.1:18080` | Access Tasmota HTTP service |
| MQTT broker | `127.0.0.1:1883` | Host-side MQTT access |
| Guest gateway | `10.0.2.1` | Guest access to host-side services |
| Emulator guest | `10.0.2.2` | Emulated device network address |
| UART bridge | `127.0.0.1:5555` | UART console over TCP |
| Co-simulation | `127.0.0.1:5590` | Virtual GPIO observation |

UART TCP and co-simulation TCP are separate interfaces and must be configured independently.

### 15.3 Device behaviour

The selected device scenario is a generic ON/OFF smart switch.

The intended relationship between the firmware power state and the virtual GPIO output is:

| Firmware state | GPIO25 |
|---|---|
| OFF | LOW |
| ON | HIGH |

The GPIO observer is intended to watch the output without driving it.

### 15.4 Explicit exclusions

The approved architecture does not include:

- A thermal model.
- A virtual temperature sensor.
- A simulated heater.
- A physical relay.
- A physical appliance load.
- Physical voltage or relay-contact measurement.
- Physical hardware validation.
- BLE testing.
- A second emulator or simulator.
- Home Assistant integration.
- A production firmware development activity.

These exclusions preserve a focused and feasible firmware QA environment.

Any later addition must be treated as a proposed scope or architecture change and requires project-owner approval.

## 16. Phase 1 feasibility evidence matrix

The following matrix summarizes the investigation areas and the resulting feasibility conclusions.

| Investigation area | Finding |
|---|---|
| Firmware availability | Official Tasmota32 16.1.0 image identified |
| Firmware image inspection | ESP32 image and partition layout inspected |
| Emulator availability | ESP-EMU 1.6.0 selected |
| Firmware startup | Firmware booted in the emulator |
| HTTP access | Host-forwarded HTTP interface reached the firmware |
| HTTP diagnostics | Status 0 returned JSON status information |
| Device configuration | Generic ON/OFF switch configuration investigated |
| GPIO assignment | Relay1 assigned to GPIO25 |
| UART access | UART console made accessible through a TCP bridge |
| Co-simulation | Separate co-simulation interface identified |
| GPIO observation | Independent virtual GPIO observation approach investigated |
| MQTT broker | Mosquitto selected and run in Docker |
| MQTT connectivity | Firmware-to-broker communication established |
| MQTT control | Power command and firmware result/state topics identified |
| Availability | LWT availability topic identified |
| Recovery | Broker interruption and recovery behaviour investigated |
| Image management | Factory and configured working images distinguished |

The evidence established that the selected architecture was feasible for the intended virtual connected-device firmware QA scope.

## 17. Limitations and behaviour not demonstrated

The architecture was approved with explicit limitations.

### 17.1 Physical behaviour

The environment does not contain physical hardware.

Consequently, it cannot demonstrate:

- Actual electrical voltage at a physical GPIO pin.
- Physical relay-contact switching.
- Heater activation.
- Temperature rise or cooling.
- Appliance thermal performance.
- Electrical safety behaviour.
- Physical hardware timing or tolerance.

### 17.2 Virtual GPIO observation

The GPIO observer provides virtual GPIO pad-state information from the emulator.

It does not provide physical electrical measurements.

### 17.3 Firmware and emulator limitations

The selected firmware and emulator combination provides a virtual environment, not a complete physical ESP32 board.

Behaviour that depends on unsupported or inaccurately modelled hardware peripherals must not be assumed to match physical hardware.

### 17.4 Automated end-to-end testing

The investigation established the feasibility of the required communication and observation interfaces.

It did not deliver the final automated pytest end-to-end framework.

The integrated automated QA framework remained outside the Phase 1 investigation deliverable and was reserved for a later project phase.

## 18. Architecture approval and Phase 1 acceptance

The Phase 1 investigation established that the selected open-source architecture could support the project's intended virtual connected-device firmware QA activities.

The approved direction was:

- Official Tasmota32 16.1.0 firmware.
- ESP-EMU 1.6.0.
- ESP32 virtual target.
- Generic ON/OFF smart-switch configuration.
- Relay1 mapped to GPIO25.
- Mosquitto as the MQTT broker.
- Tasmota HTTP interface for status diagnostics; mutating HTTP control was not established.
- UART TCP bridge for firmware console access.
- Co-simulation TCP interface for independent virtual GPIO observation.

The architecture retained a clear boundary between virtual firmware behaviour and physical appliance behaviour.

Phase 1 was formally completed and accepted by the project owner on **23 December 2026**.

The Phase 1 acceptance record was committed as:

```text
87471d4 Record Phase 1 project acceptance
```

The Phase 1 pull request was reviewed and merged into `master`.

The merge commit was:

```text
803ab7ddce5e61add7220f3378dee555b3b8c37c
```

The annotated tag created for the accepted Phase 1 milestone was:

```text
phase-1-complete
```

The tag object was:

```text
ad4e48ea3541e71413772933f97b9484af4f3aee
```

The tag points to the Phase 1 merge commit.

## 19. Relationship to later project phases

This report records the Phase 1 investigation and the reasoning behind the approved architecture.

It must not be interpreted as evidence that every later environment implementation or integrated-readiness activity had already been completed during Phase 1.

The project follows the approved five-phase roadmap:

1. **Phase 1 — Feasibility Investigation and Architecture Approval:** completed and accepted.
2. **Phase 2 — Environment Implementation and Readiness:** subsequently implemented and formally accepted.
3. **Phase 3 — QA Strategy and Test Design:** to follow Phase 2 acceptance.
4. **Phase 4 — Automated Test Execution:** to follow the approved QA strategy and test design.
5. **Phase 5 — Final QA Assessment:** final assessment of the project results and limitations.

---

**End of Phase 1 Investigation Report**

