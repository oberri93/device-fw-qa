# Approved Technical Architecture

**Project:** Virtual Connected-Device Firmware QA
**Architecture status:** Approved
**Architecture approval date:** 22 December 2026

---

## 1. Purpose

This document defines the approved technical architecture for a hardware-free QA exercise targeting an existing Tasmota32 firmware image running in an ESP32 emulator.

The system under test (SUT) is Tasmota32 configured as a simple ON/OFF smart switch with one relay output. The architecture provides:

- An existing, precompiled firmware image.
- An ESP32 virtual execution environment.
- Network connectivity between the virtual device and host services.
- HTTP access to the firmware's web interface.
- MQTT command and telemetry paths.
- UART access for console interaction and configuration.
- Independent observation of the emulated relay GPIO through ESP-EMU co-simulation.
- A host-side Python environment for future QA automation.

This architecture defines a virtual connected-device firmware QA environment. The approved device behaviour is limited to a generic ON/OFF switch. It does not include cooktop, heater, temperature-control, or thermal-model functionality.

## 2. Architectural principles

1. **Existing firmware is the SUT.** Use the official precompiled Tasmota32 image without source modification or custom firmware builds.
2. **Keep responsibilities separate.** Firmware, emulator, broker, observation helper, and future test automation are distinct components.
3. **Observe outputs independently.** Firmware command responses are not sufficient proof of GPIO output behaviour.
4. **Prefer open and free tooling.** The architecture does not depend on paid cloud services or physical hardware.
5. **Preserve a clean baseline.** Keep the original factory image separate from the configured working image.
6. **Treat virtual evidence accurately.** Emulator observations establish behaviour within the virtual environment; they do not establish physical-device behaviour.
7. **Keep test automation outside the firmware.** Python/pytest interacts with the SUT through exposed interfaces and does not become part of the firmware.

## 3. High-level component architecture

```text
                         HOST: Ubuntu Linux
+------------------------------------------------------------------+
|                                                                  |
|  +----------------------+       +-----------------------------+  |
|  | Future Python/pytest |------>| Test interfaces / clients   |  |
|  | QA automation        |       | HTTP, MQTT, UART, GPIO       |  |
|  +----------------------+       +-----------------------------+  |
|              |                         |          |              |
|              | HTTP                    | MQTT     | UART         |
|              v                         v          v              |
|  +----------------------+    +----------------+  +------------+  |
|  | Host port forwarding  |    | Mosquitto      |  | UART TCP   |  |
|  | 127.0.0.1:18080       |    | 127.0.0.1:1883 |  | :5555      |  |
|  +----------------------+    +----------------+  +------------+  |
|              |                         ^          ^              |
|              |                         |          |              |
|  +-----------v-------------------------|----------|------------+ |
|  |                    ESP-EMU 1.6.0                           | |
|  |                                                            | |
|  |  +------------------------------------------------------+  | |
|  |  | ESP32 virtual machine                                |  | |
|  |  |                                                      |  | |
|  |  | Official Tasmota32 16.1.0 firmware                   |  | |
|  |  |                                                      |  | |
|  |  | Wi-Fi station / HTTP server / MQTT client            |  | |
|  |  |                                                      |  | |
|  |  | Tasmota POWER function -> Relay1 -> GPIO25            |  | |
|  |  +------------------------------------------------------+  | |
|  |                                                            | |
|  |  Co-simulation TCP listener: 127.0.0.1:5590                 | |
|  +------------------------------^-----------------------------+ |
|                                 |                               |
|                    +------------+-------------+                 |
|                    | Python GPIO observer     |                 |
|                    | watches GPIO25; no drive |                 |
|                    +--------------------------+                 |
|                                                                  |
+------------------------------------------------------------------+
```

The diagram represents logical responsibilities and communication paths. The host-forwarded HTTP endpoint, UART bridge, MQTT broker, and co-simulation listener are separate access paths.

## 4. Component definitions and responsibilities

### 4.1 Device under test: Tasmota32

| Property | Approved selection |
|---|---|
| Firmware | Tasmota 16.1.0 |
| Firmware family | Tasmota32 |
| Target | Original ESP32, Xtensa LX6 |
| Image | Official `tasmota32.factory.bin` |
| Firmware modification | None |
| Device role | Configured ON/OFF switch |
| Relay function | Relay1 |
| Relay GPIO | GPIO25 |
| Output polarity observed | Active-high: OFF = LOW, ON = HIGH |

Tasmota is responsible for device-level behaviour: processing commands, maintaining logical power state, driving its configured relay output, serving its HTTP interface, and publishing/receiving MQTT messages.

Tasmota is generic device firmware. It is not a pre-existing cooktop application and does not, by itself, provide the project's excluded temperature regulation or heater-control model.

### 4.2 ESP-EMU

| Property | Approved selection |
|---|---|
| Emulator | ESP-EMU |
| Version | 1.6.0 |
| Emulated target | ESP32 |
| Network backend | User-mode networking |
| Virtual subnet | `10.0.2.0/24` |
| Guest gateway | `10.0.2.1` |
| Tasmota guest address observed | `10.0.2.2` |
| UART TCP endpoint | `127.0.0.1:5555` |
| Co-simulation TCP endpoint | `127.0.0.1:5590` |
| HTTP host-forward endpoint | `127.0.0.1:18080` to guest port 80 |

ESP-EMU executes the selected ESP32 firmware and provides the virtual device environment. It also provides user-mode networking, UART TCP bridging, GPIO co-simulation, and optional flash-state saving.

The emulator is not a physical ESP32 board. Its virtual GPIO and network behaviour must be interpreted within the emulator's supported model.

### 4.3 Host MQTT broker

| Property | Approved selection |
|---|---|
| Broker | Eclipse Mosquitto |
| Container image | `eclipse-mosquitto:2` |
| Container name used | `mosquitto` |
| Host bind | `127.0.0.1:1883` |
| Address used by guest | `10.0.2.1:1883` |

Mosquitto provides the MQTT broker external to the virtual device. Tasmota acts as an MQTT client. Host-side clients and future automated tests can publish commands and subscribe to telemetry/status topics.

The broker is a host service, not part of the Tasmota firmware or the ESP32 virtual machine.

### 4.4 Python GPIO observer

A small host-side Python helper uses the co-simulation API supplied with the ESP-EMU source tree. It requests watch access to GPIO25 and reports the initial level and subsequent GPIO changes.

The observer:

- Connects as a TCP client to `127.0.0.1:5590`.
- Claims GPIO25 for observation.
- Does not claim GPIO25 for driving.
- Reports HIGH/LOW changes independently of Tasmota command responses.

The observer is a test/measurement component. It is not firmware, does not modify ESP-EMU, and does not replace the emulator's GPIO implementation.

### 4.5 UART console path

ESP-EMU exposes UART0 through a host TCP endpoint:

```text
127.0.0.1:5555
```

The UART path is used for serial console access, observing boot/runtime logs, and configuration operations where the HTTP interface's security handling prevents a mutating request.

UART is separate from the HTTP and MQTT interfaces.

### 4.6 Future Python/pytest automation

Python and pytest are the intended host-side QA automation technologies. Automated tests may use the interfaces defined in this architecture to stimulate the SUT and collect evidence.

The architecture does not place Python code inside Tasmota. Test code runs on the host and communicates with the virtual device through HTTP, MQTT, UART, and the GPIO observer as appropriate.

## 5. Network and interface architecture

### 5.1 Virtual network

The selected ESP-EMU user-mode network uses:

| Element | Address |
|---|---|
| Virtual subnet | `10.0.2.0/24` |
| Virtual gateway | `10.0.2.1` |
| Tasmota guest | `10.0.2.2` |
| Host MQTT listener | Host loopback `127.0.0.1:1883`; guest reaches it through `10.0.2.1:1883` |

The guest uses the virtual gateway to initiate a connection to the host broker. This is distinct from host-to-guest access, which uses explicit host port forwarding.

#### 5.1.1 Communication layers and interface types

The interfaces in this architecture operate at different levels and must not be treated as interchangeable:

| Item | Type / role | Use in this architecture |
|---|---|---|
| IP | Network-layer protocol | Provides guest/host addressing and routing, including the virtual guest subnet and gateway |
| TCP | Transport-layer protocol | Carries HTTP, MQTT, the UART bridge stream, and the co-simulation connection |
| HTTP | Application-layer protocol | Provides access to Tasmota's web/status interface |
| MQTT | Application-layer messaging protocol | Carries device commands, results, state, and telemetry through Mosquitto |
| UART0 | Serial hardware interface | Carries the ESP32 serial console stream; ESP-EMU exposes that stream to the host through a TCP bridge |
| GPIO25 | Digital hardware input/output interface | Carries the emulated relay output level (LOW or HIGH); it is not a network protocol |
| ESP-EMU co-simulation | Emulator-provided interface and protocol | Exposes emulator/device interactions, including GPIO observation, to a host-side client over TCP |

TCP is the transport used by several separate services; it does not make those services the same protocol. For example, MQTT and HTTP both use TCP in this setup but have different application-level message formats and purposes. Similarly, the UART data remains a serial-console stream even though the host reaches the UART bridge through a TCP connection.

The ESP-EMU co-simulation interface is provided by the emulator. The Python observer is a client that uses ESP-EMU's supplied Python helper API and connects to the co-simulation TCP endpoint. Python does not create the emulator's co-simulation facility or turn GPIO into a network protocol.

#### 5.1.2 Host and guest loopback/addressing context

The address `127.0.0.1` always refers to the loopback interface of the system/network namespace in which it is used. In this architecture:

- `127.0.0.1:1883` is the host-side Mosquitto listener.
- Tasmota does not use its own `127.0.0.1` to reach that host broker. It connects to `10.0.2.1:1883`, using the ESP-EMU virtual gateway path.
- `127.0.0.1:18080` is the host-side HTTP forwarding endpoint. ESP-EMU forwards that connection to TCP port 80 inside the guest.
- `127.0.0.1:5555` and `127.0.0.1:5590` are separate host-side endpoints for the UART bridge and co-simulation listener respectively.

These addresses describe different endpoints and must be interpreted from the host or guest perspective stated above.

#### 5.1.3 Wi-Fi association and virtual IP networking

The wireless relationship and the IP transport relationship are related but distinct parts of the emulated environment:

- Tasmota operates in Wi-Fi station (STA) mode when it joins the wireless network presented by ESP-EMU.
- ESP-EMU supplies the virtual network environment; this is not a physical Wi-Fi access point or a real radio connection.
- Once associated, Tasmota uses its guest-side IP configuration (`10.0.2.2/24`) and the virtual gateway (`10.0.2.1`) to reach host-side services exposed through the user-mode network.
- The host-side broker listener remains `127.0.0.1:1883`; from the guest, the corresponding reachable broker address is `10.0.2.1:1883`.

The terms AP and STA describe Wi-Fi roles; they do not replace the IP addresses or application protocols used after association. Likewise, successful virtual association and IP connectivity do not demonstrate physical Wi-Fi radio performance.

#### 5.1.4 Network topology and communication paths

```text
HOST: Ubuntu Linux
+-------------------------------------------------------------------+
|                                                                   |
|  Host MQTT clients / future pytest                                |
|       |                                                           |
|       v                                                           |
|  Mosquitto broker                                                 |
|  127.0.0.1:1883                                                   |
|       ^                                                           |
|       | guest reaches broker via 10.0.2.1:1883                      |
|       |                                                           |
|  HTTP client                                                      |
|  127.0.0.1:18080 -- ESP-EMU port forward --> guest TCP port 80    |
|                                                                   |
|  UART terminal/client <--> 127.0.0.1:5555                         |
|                           (UART0 serial stream bridge)             |
|                                                                   |
|  Python GPIO observer --> 127.0.0.1:5590                           |
|                           (ESP-EMU co-simulation TCP listener)     |
|                           |                                       |
|  +------------------------|------------------------------------+  |
|  | ESP-EMU 1.6.0 user-mode virtual network                   |  |
|  |                                                          |  |
|  | ESP-EMU virtual Wi-Fi environment                        |  |
|  |       |                                                  |  |
|  |       | Wi-Fi association (Tasmota in STA mode)           |  |
|  |       v                                                  |  |
|  | Tasmota32 guest: 10.0.2.2/24                              |  |
|  |                                                          |  |
|  | Virtual IP gateway: 10.0.2.1                              |  |
|  |   - MQTT client                                           |  |
|  |   - HTTP server                                           |  |
|  |   - UART0 console                                         |  |
|  |   - Relay1 mapped to GPIO25                               |  |
|  +----------------------------------------------------------+  |
+-------------------------------------------------------------------+
```

The paths above are independent interfaces, not one combined protocol:

| Path | Initiator → destination | Purpose |
|---|---|---|
| MQTT | Host client → Mosquitto → Tasmota guest | ON/OFF command; firmware result/state and telemetry return through the broker |
| HTTP | Host client → `127.0.0.1:18080` → guest port 80 | Web and status access through ESP-EMU port forwarding |
| UART | Host terminal/client ↔ `127.0.0.1:5555` ↔ UART0 | Boot/runtime logs and serial-console interaction |
| GPIO co-simulation | Python observer → `127.0.0.1:5590` → ESP-EMU | Independent observation of the emulated GPIO25 level |

The MQTT guest-to-host path uses the virtual gateway address. The HTTP path uses explicit host port forwarding. UART and co-simulation use their own separately enabled TCP listeners. These paths must not be conflated.

### 5.2 HTTP

The HTTP server is provided by Tasmota inside the virtual device.

Host access is exposed through:

```text
http://127.0.0.1:18080/
```

which is forwarded to guest TCP port 80.

The interface is intended for web/status checks and supported HTTP command interactions. The observed implementation has a security/Referer restriction for mutating requests; see Section 10. HTTP mutating control must not be assumed to work merely because read-only status requests work.

### 5.3 MQTT

Tasmota connects to the host Mosquitto broker using:

```text
Broker address from guest: 10.0.2.1
Broker port:               1883
```

The investigated topic pattern is:

| Purpose | Topic pattern |
|---|---|
| Commands | `cmnd/tasmota_000010/...` |
| Status/results | `stat/tasmota_000010/...` |
| Telemetry | `tele/tasmota_000010/...` |

The power command topic is:

```text
cmnd/tasmota_000010/POWER
```

The device publishes command results and state under the `stat` namespace and telemetry under the `tele` namespace. The Last Will and Testament topic observed was:

```text
tele/tasmota_000010/LWT
```

The client/device identifier shown during the investigation was `tasmota_000010` in the topic hierarchy, with MQTT client ID `DVES_000010`.

### 5.4 UART

The UART bridge is exposed at:

```text
127.0.0.1:5555
```

This is a host TCP endpoint that exposes the ESP32 UART0 serial stream. The underlying interface is UART (serial communication); TCP is only the mechanism used by ESP-EMU to make that stream accessible to a host process. It provides access to boot messages and runtime logs, and a route for console interaction. It is separate from the HTTP and MQTT application interfaces and should be treated as a distinct evidence/control channel.

### 5.5 GPIO co-simulation

The ESP-EMU co-simulation listener is exposed at:

```text
127.0.0.1:5590
```

ESP-EMU provides the co-simulation interface and protocol. The Python observer is a host-side client that uses the Python helper API supplied with the ESP-EMU source tree; it connects to this TCP endpoint and requests watch access to GPIO25. The observer receives the emulated GPIO level/events and does not drive the pin. The Python code is therefore a client of the emulator's co-simulation facility, not the implementation of that facility.

ESP-EMU must be started with:

```text
--cosim-tcp 127.0.0.1:5590
```

The UART bridge is independently enabled with:

```text
--uart-tcp 127.0.0.1:5555
```

Enabling UART TCP does not implicitly enable co-simulation TCP.

## 6. Device configuration

The approved virtual device configuration is:

| Setting | Value |
|---|---|
| Tasmota module | ESP32-DevKit (module identifier 1 observed) |
| Relay function | Relay1 |
| GPIO assignment | GPIO25 |
| GPIO function code | `224` (`Relay`) |
| Logical OFF output | GPIO25 LOW |
| Logical ON output | GPIO25 HIGH |
| Wi-Fi SSID placeholder used during investigation (dummy value) | `myssid` |
| MQTT host | `10.0.2.1` |
| MQTT port | `1883` |
| Tasmota guest IP observed | `10.0.2.2` |
| Telemetry period restored after recovery test | 300 seconds |

The Wi-Fi SSID and password used during the feasibility experiment are environment configuration values, not architectural secrets or credentials to hard-code into test source. The secondary Wi-Fi SSID slot was empty in the inspected status output.

GPIO25 is the selected virtual relay output. No physical relay, heater, temperature sensor, or appliance load is attached.

## 7. Firmware image and persistence model

Two image roles are defined:

1. **Factory baseline:** the official downloaded `tasmota32.factory.bin`, kept as the clean reference image.
2. **Working image:** a separate copy used for device configuration and persisted emulator state.

ESP-EMU's `--save-state` option writes emulated flash state to the working image when the emulator exits. The working image therefore changes as persistent device configuration is saved.

The factory baseline must not be treated as the working-state file. A backup of the working image is appropriate before operations that may alter its persisted state.

The architecture relies on two different persistence mechanisms:

- Tasmota configuration is stored in the emulated device flash/NVS.
- ESP-EMU saves the emulated flash state back to the working image when `--save-state` is used and the emulator exits.

A Tasmota software restart and a full emulator process shutdown/relaunch are different lifecycle events.

## 8. Control and observation model

The architecture intentionally separates **command acceptance**, **reported firmware state**, and **independent output observation**.

For an ON command:

1. A test client sends a command to Tasmota, using MQTT as the demonstrated remote control path.
2. Tasmota processes the command and publishes a result/state message.
3. Tasmota updates its Relay1 output assignment on GPIO25.
4. ESP-EMU exposes the emulated GPIO level through co-simulation.
5. The Python observer reports GPIO25 HIGH.

For an OFF command, the expected relationship is the reverse: logical OFF and GPIO25 LOW.

The demonstrated ON/OFF path can be read as the following sequence:

1. A host-side client publishes `ON` or `OFF` to the Tasmota POWER command topic on Mosquitto.
2. Mosquitto forwards the message to the connected Tasmota MQTT client.
3. Tasmota processes the command and updates its logical POWER state and configured Relay1 output.
4. The relay output is reflected as a level on emulated GPIO25 (HIGH for ON, LOW for OFF in the observed configuration).
5. Tasmota publishes its command result and reported POWER state through MQTT.
6. Independently, ESP-EMU's co-simulation interface makes the GPIO25 level observable to the Python observer.

The MQTT result/state and GPIO observation are separate evidence paths. A successful MQTT response does not, by itself, establish that the GPIO level changed. The sequence describes the externally observed interaction and evidence paths; it is not intended to assert undocumented internal firmware scheduling or instruction-level timing.

The same interaction can be represented as two parallel evidence paths:

```text
CONTROL / FIRMWARE-REPORTED PATH
Host publisher -> Mosquitto -> Tasmota POWER command
                              |
                              +-> Relay1 / GPIO25 output update
                              |
                              +-> MQTT RESULT and POWER state -> Mosquitto -> host subscriber

INDEPENDENT OUTPUT-OBSERVATION PATH
GPIO25 emulated pad -> ESP-EMU co-simulation -> Python observer
```

For ON, the observed GPIO25 level is HIGH; for OFF, it is LOW. The GPIO observer watches the emulated pad and does not drive it.

The evidence channels serve different purposes:

| Evidence channel | What it establishes |
|---|---|
| MQTT command result | Firmware processed/reported the command |
| MQTT state/telemetry | Firmware-reported state and device telemetry |
| UART logs | Boot/runtime events and console evidence |
| HTTP status response | Web/API reachability and returned status |
| GPIO observer | Independent emulated GPIO pad level |

A test should not treat an MQTT result alone as proof of the physical or virtual output state. Where output behaviour is under test, correlate firmware-reported state with the independent GPIO observer.

## 9. Intended QA capability boundaries

The architecture is intended to support QA of:

- Firmware startup and boot logging.
- Basic ON/OFF control and state query.
- HTTP reachability and supported status/API checks.
- MQTT command handling, responses, and telemetry.
- Independent GPIO25 output-level observation.
- Invalid or unsupported command handling.
- Malformed request handling where the interface permits controlled input.
- MQTT broker interruption and reconnection.
- Network interruption/recovery scenarios supported by the emulator.
- Repeated ON/OFF switching.
- Tasmota configuration persistence across restart and emulator relaunch.
- Evidence collection through logs, protocol responses, and GPIO observation.

This is a capability definition, not a claim that an automated test suite already exists or that every scenario has been implemented.

## 10. Detailed limitations and risks

### 10.1 Emulator is not physical hardware

ESP-EMU models an ESP32 execution environment. It does not reproduce every electrical, timing, analog, RF, thermal, or peripheral characteristic of a physical ESP32 board.

Consequences:

- GPIO observation is a digital emulated signal, not a voltage measurement.
- No physical relay contact or load is switched.
- No current, voltage, power, or thermal measurements are available.
- Physical reset circuitry, brownouts, flash wear, board-level faults, and electrical noise are not validated.
- Results must be reported as virtual/emulated test evidence.

### 10.2 Wi-Fi and networking are virtualized

The guest uses ESP-EMU user-mode networking. The successful connection to the host broker proves that the configured guest-to-host network path works in this virtual environment.

It does not prove:

- Real Wi-Fi radio performance or range.
- Antenna behaviour, interference tolerance, roaming, or coexistence.
- Behaviour across arbitrary routers, access points, VLANs, or enterprise Wi-Fi.
- RF disconnection and reconnection characteristics of physical hardware.

The virtual gateway address and host-forwarding behaviour are emulator-specific configuration details.

### 10.3 HTTP mutating requests have an observed security restriction

Read-only HTTP status access through the host-forwarded port was demonstrated. Mutating requests were rejected with a Referer/security message during the investigation, including an attempted API-enable command and a mutating MQTT configuration request.

Therefore:

- HTTP reachability is part of the architecture.
- Read-only status retrieval is supported by the observed evidence.
- General mutating HTTP control/configuration is not an established capability.
- Do not assume that adding a Referer header resolves all mutating operations.
- UART was used for configuration operations in the feasibility work.
- Any future HTTP mutation test must first establish the supported authentication/security requirements without weakening the device security model.

### 10.4 GPIO observation is limited to the emulated pad

The Python observer watches GPIO25 through the ESP-EMU co-simulation interface. It does not drive the pin.

This provides independent digital output evidence, but it cannot prove:

- Actual voltage/current at a physical pin.
- Electrical loading or drive strength.
- Relay coil energization or contact closure.
- Isolation, switching transients, or appliance load behaviour.

The observed active-high relationship applies to the selected firmware configuration and emulator session.

### 10.5 Co-simulation listener is an explicit launch dependency

The Python observer cannot connect unless ESP-EMU is launched with:

```text
--cosim-tcp 127.0.0.1:5590
```

The UART listener is separate:

```text
--uart-tcp 127.0.0.1:5555
```

If the co-simulation option is omitted, no listener is expected on port 5590. This is a launch/configuration dependency, not necessarily an observer defect.

The observer uses ESP-EMU's Python helper API from the emulator source tree. Changes in ESP-EMU versions or helper protocol may require corresponding compatibility work.

### 10.6 MQTT behaviour depends on broker and configuration

The host broker is an external dependency. MQTT tests require:

- The Mosquitto container to be running.
- The expected host port binding.
- Guest routing to the host gateway.
- Correct Tasmota MQTT host/port configuration.
- Correct topic names and device identity.

A broker stop/start is not the same as stopping the emulator. An emulator timeout or process exit also disconnects the MQTT client and can cause LWT Offline. Test analysis must distinguish the two causes.

Periodic telemetry is controlled by `TelePeriod`. A 300-second period can make a successful recovery appear silent if a test expects an immediate periodic STATE message. Recovery assertions must account for configured reporting intervals or deliberately set a shorter interval for a controlled test and restore it afterward.

The feasibility work did not establish exhaustive MQTT QoS, retained-message, authentication, TLS, broker clustering, or high-load behaviour.

### 10.7 Emulator process lifetime and state persistence

ESP-EMU can be launched with a finite timeout. If it exits, the virtual device stops. This can create broker LWT Offline events unrelated to a firmware defect.

`--save-state` writes emulated flash state when ESP-EMU exits. It is not equivalent to a continuous real-device flash implementation and must be used deliberately. The working image is modified by state saving; the factory baseline must remain separate.

The architecture does not claim to model physical flash wear, power-failure atomicity, or all persistence edge cases.

### 10.8 Firmware and feature scope

Tasmota is generic firmware. The approved setup uses its relay/power feature as a simple switch.

Not included:

- Cooktop temperature regulation.
- Thermal inertia or heat-transfer model.
- Heater control or over-temperature protection.
- DS18B20 or MAX31855 sensor behaviour.
- Product-specific cooktop state machine.
- Home Assistant integration.
- Full validation of all Tasmota drivers, modules, commands, or integrations.

A future change to include such behaviour would require a separately reviewed scope and architecture decision. It must not be assumed to exist in the current SUT.

### 10.9 BLE is not an approved test interface

BLE was considered in the early exploration, but it is not part of the approved architecture or acceptance scope. No BLE capability is claimed or relied upon.

### 10.10 Security and environment realism

The investigated host broker was bound to host loopback and used within the local virtual environment. The feasibility work does not establish production security properties.

The architecture does not claim validation of:

- Production MQTT credentials and certificate lifecycle.
- TLS hardening or mutual TLS.
- Secure boot or signed firmware update flows.
- Production network segmentation or firewall policy.
- Penetration resistance or formal security certification.

Credentials used for local experimentation must be handled as environment configuration and should not be embedded in source code or committed documentation.

### 10.11 Automation maturity

A small Python GPIO observer was demonstrated, and manual HTTP/MQTT/UART operations were exercised. This does not mean the complete end-to-end pytest framework is already implemented.

In particular, the architecture does not claim that a complete automated sequence from test stimulus through firmware processing to independently observed GPIO and telemetry has been built, stabilized, or measured.

### 10.12 Reliability and coverage limits

The feasibility experiments demonstrated selected functions and recovery paths. They do not constitute exhaustive reliability testing, long-duration soak testing, complete negative testing, or full Tasmota feature coverage.

Test conclusions must be limited to the scenarios, firmware image, emulator version, and configuration actually used.

## 11. Explicit exclusions

The following are outside this approved architecture:

- Physical ESP32 boards or other physical hardware.
- Physical relays, heaters, cooktop surfaces, or electrical loads.
- Temperature sensors and thermal models.
- Custom firmware development, compilation, or source modification.
- Custom emulator development or emulator source changes.
- Rust/WASM observer components.
- Home Assistant integration.
- BLE validation.
- Paid cloud infrastructure.
- Exhaustive Tasmota feature validation.

## 12. Architecture change control

This document represents the approved architecture. Changes to the SUT, firmware version, emulator, target MCU, network model, control interfaces, output-observation method, or scope exclusions should be treated as architecture changes and discussed explicitly before implementation.

The approved architecture is intentionally limited to a Tasmota32-based virtual ON/OFF switch with MQTT, HTTP reachability/status, UART, and independent emulated GPIO observation.
