# Phase 1 — Feasibility Investigation and Progress Record

**Project:** Tasmota32 Firmware QA
**Phase:** Phase 1 — Feasibility Investigation and Architecture Approval
**Record date:** 22 December 2026
**Phase 1 outcome:** Architecture approved by the project owner
**Implementation status:** Phase 2 has not started

---

## 1. Purpose of this record

This document records how the project moved from an initial hardware-free embedded QA idea to the approved Tasmota32 / ESP-EMU architecture. It is an investigation history, not the technical architecture specification. The approved design and its limitations are documented separately in `ARCHITECTURE.md`.

The record distinguishes:

- **Observed evidence:** behaviour actually demonstrated during the investigation.
- **Decision:** a project choice made from that evidence or from explicit scope constraints.
- **Not yet demonstrated:** a capability that must not be represented as proven.

The chronology below reconstructs the investigation from the project discussions and command outputs available in the project record. Commands are included where their exact form was retained; otherwise, the operation is described rather than inventing a command or output.

## 2. Starting objective and constraints

The objective was to create a credible embedded-firmware QA exercise without owning physical hardware. The focus was to test an existing firmware image as the system under test (SUT), not to develop firmware.

The initial investigation constraints were:

- Use free and open-source tools.
- Avoid requiring physical hardware.
- Prefer an existing/prebuilt firmware image.
- Keep firmware, device simulation, test automation, and any external model conceptually separate.
- Use Python and pytest for QA automation.
- Investigate realistic embedded interfaces: GPIO, network connectivity, HTTP, MQTT, UART, and potentially other interfaces where justified.
- Treat virtual results as evidence about the emulator/firmware combination, not proof of physical-device behaviour.
- Do not begin implementation before architecture approval.
- Preserve the frozen five-phase order.

The frozen project roadmap is:

1. Phase 1 — Feasibility Investigation and Architecture Approval.
2. Phase 2 — Environment Implementation and Readiness.
3. Phase 3 — QA Strategy and Test Design, after Phase 2 exit criteria.
4. Phase 4 — Automated Test Execution.
5. Phase 5 — Final QA Assessment.

The roadmap is recorded here as project history/context. It is not part of the architecture specification.

## 3. Investigation chronology

### 3.1 Initial concept: a virtual smart-appliance QA target

The first concept was a virtual smart appliance, with a cooktop-like use case providing understandable device behaviour. The investigation considered an ESP32-class target, existing firmware, virtual I/O, Python automation, and network interfaces.

The early concept included possible cooktop-specific behaviour such as temperature sensing, a heater/relay output, and a thermal model. The intention was to make QA scenarios meaningful while avoiding the need to build a real appliance.

**Reason for investigating this direction:** it offered an embedded-style SUT with observable inputs and outputs, network control paths, and opportunities for functional, negative, recovery, persistence, and reliability testing.

**Important distinction identified early:** generic device firmware does not automatically become a cooktop application. Cooktop-specific temperature regulation and safety behaviour would need additional application logic or a separate model. The project therefore had to avoid claiming that generic firmware alone implements a complete cooktop.

### 3.2 Initial simulator and firmware exploration

Wokwi was considered as a possible virtual hardware environment, with Tasmota32 and ESP32 as candidate firmware/target components. The feasibility questions included:

- Could the selected firmware run on the proposed virtual target?
- Could virtual sensors and relay/GPIO signals be stimulated and observed?
- Could Python interact with the environment repeatably?
- Could HTTP and MQTT be used as realistic device interfaces?
- Could logs and output signals provide independent evidence?
- Could the simulator support useful fault and recovery scenarios?

The initial architecture discussion also considered a virtual temperature sensor, a relay/heater output, and a separate Python thermal model. Optional BLE was part of the exploratory interface list, not an approved project requirement.

**Finding from the architecture investigation:** a cooktop thermal model and sensor integration would expand the project beyond the core goal of QA of an existing firmware image. Tasmota itself should not be represented as containing a ready-made cooktop control application.

**Decision:** narrow the target to a simple ON/OFF smart-switch behaviour using existing Tasmota32 firmware and a configured relay GPIO. Temperature control, thermal simulation, and sensor-specific testing were removed from the approved scope.

### 3.3 Selecting a concrete prebuilt firmware target

The project selected the official, precompiled Tasmota32 release as the firmware candidate:

- Firmware: Tasmota 16.1.0.
- Target: original ESP32, Xtensa LX6.
- Image: official `tasmota32.factory.bin`.
- Release source:
  `https://ota.tasmota.com/tasmota32/release-16.1.0/tasmota32.factory.bin`

The downloaded image's locally calculated SHA-256 fingerprint was:

```text
3a41b7aa509979882ffba406a9576b1cbe390a4ed3799609d3a086c0fb87749f
```

This fingerprint records the investigated local file. It was not independently authenticated against a publisher-provided checksum.

The image was inspected using `esptool` 5.7.0 from the project's tools virtual environment. Inspection identified an ESP32 image and showed the image/partition information. The factory image was treated as a merged flash image rather than as a single application binary.

The partition layout extracted during inspection was:

```text
# Name,    Type, SubType, Offset,   Size, Flags
nvs,       data, nvs,     0x9000,   20K,
otadata,   data, ota,     0xe000,   8K,
safeboot,  app,  factory, 0x10000,  832K,
app0,      app,  ota_0,   0xe0000,  2880K,
spiffs,    data, spiffs,  0x3b0000, 320K,
```

The `safeboot` image was reported as 851,968 bytes, with six segments and entry point `0x40081230`. The `app0` application image was reported as 2,242,720 bytes, with six segments and entry point `0x40082c5c`. Both were identified as ESP32 images; the inspected image metadata indicated 4 MB flash and ESP-IDF 5.5.5.

**Decision:** use the official prebuilt image unchanged as the SUT. Do not build custom firmware or modify the firmware source.

### 3.4 Selecting ESP-EMU

The investigation moved to Espressif's ESP32 emulator, ESP-EMU 1.6.0, as the execution environment for the selected ESP32 firmware.

The source checkout used for interface inspection was:

```text
/tmp/esp-emulator-v1.6.0
```

The inspected source revision was:

```text
4e3f2e00b798f093b1a1fab2edeacc90db3e7384
```

The installed command reported ESP-EMU version 1.6.0. The environment was an Ubuntu 22.04.3 x86_64 ThinkPad T480, with Python 3.10.12. The emulator executable was installed at:

```text
/home/berrima/.local/bin/esp-emu
```

The emulator's user-mode networking was investigated. The selected network configuration used a virtual subnet:

```text
10.0.2.0/24
```

with the guest-side gateway:

```text
10.0.2.1
```

and the Tasmota device later received:

```text
10.0.2.2
```

The emulator's user-mode networking allows the guest to initiate outbound TCP/UDP connections through the virtual gateway. This was important for connecting Tasmota to a broker running on the host. Host-to-guest access was handled separately using a host-forward rule.

**Decision:** use ESP-EMU 1.6.0 with user-mode networking. This avoided requiring a manually configured TAP interface for the investigated use case.

### 3.5 First firmware boot

The official factory image was launched in ESP-EMU. The boot output showed a real Tasmota startup sequence, including:

```text
rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
HDW: ESP32-D0WDQ6-V3 v3.0 (PSRAM)
UFS: FlashFS mounted ...
CFG: Use defaults
Project tasmota - Tasmota Version 16.1.0(release-tasmota32)-3.3.12(2026-12-17T15:32:06)
WIF: WifiManager active for 3 minutes
HTP: Web server active ... IP address 192.168.4.1
```

This demonstrated that the selected Tasmota32 image could boot in the selected emulator.

At this point the firmware was in its Wi-Fi manager / access-point configuration state. This was not yet proof of a working station connection to the host network or broker.

**Finding:** firmware startup in the emulator was demonstrated.

### 3.6 HTTP access and the difference between read-only and mutating requests

The emulator was launched with a host-forward rule mapping host loopback port 18080 to guest port 80:

```text
hostfwd=tcp:127.0.0.1:18080-:80
```

A request to the forwarded root path:

```bash
curl -i http://127.0.0.1:18080/
```

returned HTTP 302 and redirected to the Tasmota access-point address.

A read-only status request:

```bash
curl -i "http://127.0.0.1:18080/cm?cmnd=Status%200"
```

returned HTTP 200 with JSON status information. It showed Tasmota 16.1.0, BootCount 1, an unassigned station IP at that point, and MQTT not configured.

The investigation then tried HTTP configuration/control requests. Tasmota rejected mutating requests without the required Referer/security handling. The response included:

```text
HTP: Referer '' denied. Use 'SO128 1' for HTTP API commands. 'Webpassword' is recommended.
```

An attempt to enable the HTTP API through the same route was also denied. A read-only `Status 6` request with a Referer header succeeded, but a mutating `MqttHost` request was still denied.

**Finding:** host-to-firmware HTTP reachability and read-only status retrieval were demonstrated. General mutating HTTP control/configuration was not established during this investigation.

**Decision:** do not misrepresent HTTP as a proven mutating control path. Use UART for the investigated configuration operations and MQTT for the demonstrated remote ON/OFF control path. HTTP remains an interface in the QA scope for supported/read-only checks and for further controlled investigation where appropriate.

### 3.7 Establishing a relay output in Tasmota

The first `Power ON` attempt did not operate a relay because no relay GPIO had been assigned.

The Tasmota module query returned:

```json
{"Module":{"1":"ESP32-DevKit"}}
```

The GPIO listing initially showed GPIOs as unassigned (`None`). The Tasmota GPIO capability map identified the relay function as:

```json
"Relay":224
```

The investigation considered a GPIO pin suitable for output use. GPIO25 was selected as the candidate relay output. It is a general-purpose ESP32 GPIO and avoids the ESP32 input-only GPIO range and common strapping-pin concerns.

GPIO25 was selected as a practical, output-capable general-purpose pin for the virtual Relay1 signal. It was not selected because it is the only suitable ESP32 pin or because it has a special project-specific status; the important requirement was to use a pin that could be configured as an output and independently observed in the emulator.

The relay function was assigned to GPIO25 using the Tasmota command:

```bash
curl -i --max-time 5 \
  "http://127.0.0.1:18080/cm?cmnd=GPIO25%20224"
```

The response confirmed:

```json
"GPIO25":{"Relay1":224}
```

After assignment, Tasmota accepted `Power ON` and `Power OFF` commands and reported the corresponding logical state.

**Finding:** Tasmota's logical power function could be associated with a real emulated GPIO output.

**Decision:** GPIO25 is the selected relay output for this virtual test target. This is a virtual relay-output signal, not a physical relay or heater.

### 3.8 Investigating GPIO configuration persistence

The GPIO assignment initially appeared to reset when the emulator was restarted using the factory image. The investigation distinguished between:

1. A Tasmota software restart.
2. Terminating the emulator process and starting it again.
3. Persisting the emulated flash/NVS contents between emulator runs.

After assigning GPIO25, Tasmota was restarted internally:

```bash
curl -i --max-time 5 \
  "http://127.0.0.1:18080/cm?cmnd=Restart%201"
```

The GPIO listing after the Tasmota restart still showed:

```json
"GPIO25":{"Relay1":224}
```

This established persistence across a Tasmota restart within the running emulator.

The emulator's `--save-state` option was then investigated. The project kept a separate working image rather than relying on the original downloaded factory image. A backup was created:

```text
firmware/tasmota32-working.backup.bin
```

ESP-EMU was run against the working image with `--save-state`. On clean termination with Ctrl+C, it reported:

```text
[INFO cli::run] Flash state saved to 'firmware/tasmota32-working.bin'
```

The same working image was relaunched. After the fresh emulator process start, Tasmota status checks confirmed:

- `Status 3`: configured Wi-Fi network, `TelePeriod` 300.
- `Status 5`: IP address `10.0.2.2`, gateway `10.0.2.1`.
- `Status 6`: MQTT host `10.0.2.1`, port 1883.
- GPIO listing: GPIO25 assigned to Relay1.

**Finding:** Tasmota configuration survived a full emulator shutdown/relaunch when the emulator's flash state was saved and the same working image was reused.

**Decision:** use a separate working firmware image for persistent test configuration. Preserve the pristine factory image as the baseline. Saving emulator state is an explicit operation on emulator exit; it must not be confused with an automatic save after every test.

### 3.9 Independent GPIO observation: choosing Python rather than Rust

A key architecture requirement was independent observation of the relay GPIO. A Tasmota command response such as `{"POWER":"ON"}` is evidence of logical firmware state, but by itself it does not prove that the emulated GPIO output changed.

Rust/WASM was explored as a possible route during the emulator investigation. The user challenged the choice of Rust because the project needed a Python-based independent observer and did not require emulator development.

The ESP-EMU 1.6.0 source was inspected. It contained a TCP co-simulation interface and Python helper modules:

```text
tools/cosim_tcp/wire.py
tools/cosim_tcp/device.py
tools/cosim-tcp.py
```

The source showed that:

- `gpio_claim()` can request observation of selected GPIO pins.
- `Device` provides callbacks including `claims()`, `attached()`, `gpio()`, and `closed()`.
- `Session` connects to the emulator's co-simulation TCP endpoint and dispatches GPIO events.
- `wire.gpio_level()` decodes GPIO-level events.
- `wire.pin_levels()` reads the initial pin-level bitmask.

The relevant claim function in the source was:

```python
def gpio_claim(drive_pins, watch_pins=0, edge_pins=0):
    g = field(1, varint(drive_pins)) + field(2, varint(watch_pins))
    if edge_pins:
        g += field(4, varint(edge_pins))
    return ld(1, g)
```

This demonstrated that the official emulator already exposed a Python-accessible observation interface. No Rust component or emulator source modification was required.

A small temporary Python observer was created outside the repository at:

```text
/tmp/gpio_observer.py
```

It used the ESP-EMU Python co-simulation helper, claimed GPIO25 for watching (not driving), printed the initial level, and printed subsequent changes. The script passed:

```bash
python3 -m py_compile /tmp/gpio_observer.py
```

The emulator was launched with the co-simulation listener:

```text
--cosim-tcp 127.0.0.1:5590
```

The Python observer connected to `127.0.0.1:5590`. The observer printed the initial GPIO25 level as HIGH in the tested state. When Tasmota was commanded OFF, the observer reported GPIO25 LOW. When commanded ON, it reported GPIO25 HIGH.

The resulting relationship was:

| Tasmota logical state | Observed GPIO25 level |
|---|---|
| OFF | LOW |
| ON | HIGH |

This demonstrated active-high GPIO behaviour for the selected relay configuration in the emulator.

**Finding:** independent GPIO pad-level observation using Python was demonstrated. The observer was a host-side test/measurement helper, not firmware code and not a modified emulator.

**Decision:** use the ESP-EMU co-simulation TCP interface and a Python observer for independent relay-output evidence. Do not introduce Rust/WASM into the approved architecture.

**Measurement boundary:** this is observation of the emulated GPIO signal. It is not measurement of a physical pin voltage, current, relay contact, heater, or appliance load.

### 3.10 Co-simulation connection failure and diagnosis

During the GPIO observer work, the Python observer could not connect to the emulator. The investigation checked the running emulator command line and the host listening sockets:

```bash
pgrep -af esp-emu
ss -lntp | grep ':5590'
```

The process command line contained the UART TCP option:

```text
--uart-tcp 127.0.0.1:5555
```

but did not contain:

```text
--cosim-tcp 127.0.0.1:5590
```

The socket check showed no listener on port 5590. The issue was therefore not a Python protocol or observer implementation defect: the emulator had not been started with its co-simulation listener enabled.

The emulator was stopped cleanly and restarted with both options:

```text
--uart-tcp 127.0.0.1:5555
--cosim-tcp 127.0.0.1:5590
```

The observer then connected successfully.

**Finding:** the co-simulation endpoint exists only when ESP-EMU is launched with the corresponding option.

**Documentation action requested:** record this diagnostic and correction in a future `TROUBLESHOOTING.md` when the repository documentation is organized.

### 3.11 Host Mosquitto broker and local broker validation

A Mosquitto broker was already available on the host in Docker:

- Container: `mosquitto`.
- Image: `eclipse-mosquitto:2`.
- Host binding: `127.0.0.1:1883`.
- Host MQTT command-line clients: `mosquitto_pub` and `mosquitto_sub`.

The host broker was first checked locally; the local publish/subscribe test passed (`MQTT_TEST_OK`).

The emulator's user-mode network gateway was then used as the broker address from the guest. Tasmota was configured to use:

```text
MqttHost 10.0.2.1
```

The guest Tasmota station was configured using the investigated environment's Wi-Fi credentials. Credential values are intentionally excluded from this record. After reconnect/restart, the UART output showed Wi-Fi connected, Tasmota's web server active at `10.0.2.2`, and MQTT connection established.

The logs included:

```text
WIF: Connected
HTP: Web server active ... IP address 10.0.2.2
MQT: Attempting connection...
MQT: Connected
MQT: tele/tasmota_000010/LWT = Online (retained)
```

A host subscriber received Tasmota telemetry, including LWT and INFO messages and a STATE payload. The STATE payload included the firmware's reported `POWER` state and guest IP address.

The investigated topic structure was:

```text
tele/tasmota_000010/...
cmnd/tasmota_000010/POWER
stat/tasmota_000010/...
```

The host published an OFF command:

```bash
mosquitto_pub -h 127.0.0.1 -p 1883 \
  -t 'cmnd/tasmota_000010/POWER' -m 'OFF'
```

Tasmota returned:

```text
MQT: stat/tasmota_000010/RESULT = {"POWER":"OFF"}
MQT: stat/tasmota_000010/POWER = OFF
```

ON and OFF commands were tested through MQTT, and the user confirmed that the control path worked smoothly. GPIO observation was also available independently through the co-simulation observer.

**Finding:** Tasmota-to-host Mosquitto connectivity, telemetry reception, and host-to-Tasmota MQTT ON/OFF control were demonstrated.

**Decision:** MQTT is an approved primary remote control and telemetry interface for the virtual device.

### 3.12 MQTT broker interruption and recovery

The next investigation checked whether Tasmota recovered after the broker became unavailable and returned.

The broker's initial container state was checked:

```text
NAMES       STATUS      PORTS
mosquitto   Up 8 days   127.0.0.1:1883->1883/tcp
```

A subscriber monitored:

```text
tele/tasmota_000010/#
```

The broker was stopped:

```bash
docker stop mosquitto
```

The subscriber observed the retained Last Will and Testament state changing to Offline. Tasmota's UART output showed connection attempts/disconnection behaviour.

The broker was restarted:

```bash
docker start mosquitto
```

The subscriber observed the LWT state returning to Online. Initially, a fresh STATE message was not immediately observed. The investigation queried Tasmota's telemetry period and found:

```json
{"TelePeriod":300}
```

This explained why periodic STATE telemetry was not expected immediately: the configured reporting interval was 300 seconds. An initial attempt was also affected by the emulator's 5-minute timeout expiring, which caused another Offline event. This was identified as emulator process termination, not evidence of a Tasmota reconnection defect.

The emulator was relaunched with a longer timeout:

```text
--timeout 600s
```

For the controlled recovery check, `TelePeriod` was temporarily changed to 10 seconds. After broker restart, Tasmota reconnected, LWT returned Online, and periodic STATE telemetry resumed. The telemetry period was restored to 300 seconds afterward.

**Finding:** broker interruption and subsequent reconnection were demonstrated. LWT reflected the disconnected/connected state, and periodic telemetry resumed after reconnection.

**Decision:** include broker outage/recovery and telemetry resumption in the QA scope. Account for configured telemetry intervals and emulator lifetime when interpreting observations.

### 3.13 Emulator lifetime and state-saving behaviour

The broker recovery experiment exposed an important test-environment issue: the emulator had a finite timeout. When the emulator process ended, Tasmota necessarily disappeared from the network and the broker observed the client as Offline.

This was distinguished from a broker-only interruption. Subsequent recovery tests used a longer emulator timeout (`600s`) to avoid the emulator expiring during the test.

The `--save-state` behaviour was also verified as described in Section 3.8. The project therefore identified two separate lifecycle controls:

- Emulator timeout controls how long the virtual device process runs.
- `--save-state` controls whether modified emulated flash state is written back when the emulator exits.

**Finding:** environment lifecycle events can produce MQTT Offline messages that must not be misdiagnosed as firmware defects.

### 3.14 Consolidating the approved scope

As evidence accumulated, the target was deliberately narrowed to what could be demonstrated reliably with the chosen firmware/emulator combination.

The final approved SUT is an existing Tasmota32 image configured as a simple ON/OFF switch with one relay output. The project is not a complete cooktop product simulation.

The following candidate features were excluded from the approved scope:

- Temperature regulation and thermal modelling.
- DS18B20 or MAX31855 sensor simulation.
- Heater power/thermal behaviour.
- Home Assistant integration.
- Physical hardware and physical RF validation.
- Custom firmware builds or firmware source changes.
- Custom emulator development.
- Rust/WASM observer development.
- Exhaustive validation of all Tasmota features.
- BLE testing as a required acceptance capability.

The approved test scope remains focused on startup, ON/OFF behaviour, HTTP interface checks, MQTT command/response/telemetry, independent GPIO output observation, invalid inputs, network/MQTT interruption and recovery, repeated switching, and configuration persistence.

### 3.15 Formal Phase 1 approval

On 22 December 2026, the project owner explicitly approved the Phase 1 architecture and its limitations.

The approval did **not** authorize Phase 2 implementation to begin. The project owner explicitly instructed that Phase 2 must not start yet. The next activities are repository organization and a project Q&A session. Phase 2 can begin only after the project owner explicitly directs it.

This record documents the Phase 1 architecture approval and preserves the current project gate. Formal Phase 1 closure remains pending completion of repository organization and the planned project Q&A session.

**Phase 1 architecture: approved. Formal Phase 1 closure: pending. Phase 2: not started.**

### 3.16 Post-approval networking Q&A clarifications (23 December 2026)

The project Q&A reviewed the communication paths already investigated in this phase. This section records the resulting conceptual clarifications; it does not claim new experiments or extend the approved architecture.

#### Network addressing and host/guest paths

- The virtual network is `10.0.2.0/24`.
- Tasmota is the guest device and was observed at `10.0.2.2`.
- `10.0.2.1` is the virtual gateway used by the guest to reach the host-side broker.
- Mosquitto listens on host loopback `127.0.0.1:1883`; Tasmota reaches it through `10.0.2.1:1883`.
- The host's `127.0.0.1` and a guest's `127.0.0.1` refer to different loopback interfaces. Loopback is local to the system/network namespace using the address.
- Host-to-guest HTTP access is a separate path: host `127.0.0.1:18080` is forwarded by ESP-EMU to guest TCP port 80.

#### Protocol and interface distinctions

The Q&A distinguished the role of each interface:

| Technology | Role in the project |
|---|---|
| IP | Network addressing and routing between the guest and virtual gateway |
| TCP | Transport used by HTTP, MQTT, the UART bridge, and the co-simulation connection |
| HTTP | Application protocol used for Tasmota web/status requests |
| MQTT | Application messaging protocol used for commands, results, state, and telemetry |
| UART0 | ESP32 serial console interface, exposed to the host through ESP-EMU's TCP bridge |
| GPIO25 | Digital emulated output carrying the Relay1 LOW/HIGH level; not a network protocol |
| ESP-EMU co-simulation | Emulator-provided interface/protocol used by a host client to observe emulator signals such as GPIO |

The fact that HTTP, MQTT, UART bridging, and co-simulation use TCP connections in this environment does not make them the same protocol or interface. In particular, UART remains a serial interface; TCP is the bridge used to expose its stream to the host.

#### Co-simulation and Python observer

ESP-EMU provides the co-simulation facility and TCP listener. The Python observer is a client that uses ESP-EMU's supplied Python helper API to connect to that listener and request observation of GPIO25. The observer does not implement the co-simulation facility and does not drive GPIO25.

The co-simulation listener at `127.0.0.1:5590` must be enabled explicitly with `--cosim-tcp 127.0.0.1:5590`. The UART bridge at `127.0.0.1:5555` is separately enabled with `--uart-tcp 127.0.0.1:5555`; enabling one does not enable the other.

#### ON/OFF interaction and evidence

The demonstrated remote control path is:

1. A host client publishes an ON/OFF command to the Tasmota POWER topic on Mosquitto.
2. Mosquitto forwards the message to the connected Tasmota client.
3. Tasmota processes the command and updates its logical power state and configured Relay1 output.
4. The emulated GPIO25 output changes (LOW for OFF, HIGH for ON in the observed configuration).
5. Tasmota publishes its result/state through MQTT.
6. The Python observer independently receives the GPIO25 level through ESP-EMU co-simulation.

The evidence sources answer different questions: the MQTT result shows the firmware's command result; MQTT state/telemetry shows what the firmware reports; GPIO co-simulation independently observes the emulated output level. An MQTT response alone is not proof of the GPIO transition. None of these virtual observations proves physical pin voltage, relay contacts, or appliance behaviour.

This Q&A consolidated the interpretation of the already documented interfaces and observations. It did not add a new test result, change the approved architecture, close Phase 1 formally, or authorize Phase 2.

## 4. Consolidated evidence matrix

| Area | Evidence obtained | What the evidence supports | Boundary |
|---|---|---|---|
| Firmware image | `esptool image-info` and partition inspection | Selected image is a valid ESP32 factory image | Local fingerprint is not an authenticated publisher checksum |
| Boot | Tasmota 16.1.0 startup log in ESP-EMU | Firmware boots in the selected emulator | Does not prove physical ESP32 boot behaviour |
| HTTP | Host-forwarded HTTP 302 and HTTP 200 `Status 0` JSON | Host can reach the emulated web server and read status | Mutating HTTP control was blocked by Referer/security handling |
| Relay configuration | GPIO25 assigned Relay1; Power ON/OFF accepted | Tasmota logical power function is configured | Logical state alone is not independent output proof |
| GPIO observation | Python co-sim observer reports GPIO25 LOW/OFF and HIGH/ON | Independent emulated GPIO pad observation works | Not physical voltage or relay-contact measurement |
| MQTT connectivity | Tasmota connected to host Mosquitto via `10.0.2.1` | Guest-to-host broker connectivity works | Depends on emulator user-mode networking and host broker |
| MQTT control | Host publish to `cmnd/.../POWER`; Tasmota result/state received | Host-to-device MQTT ON/OFF works | Does not validate every MQTT feature/QoS/security configuration |
| MQTT telemetry | Host subscriber received LWT, INFO, STATE | Device-to-host telemetry works | Periodic STATE depends on `TelePeriod` |
| MQTT recovery | Broker stop/start, LWT Offline/Online, STATE resumed | Reconnection and telemetry resumption demonstrated | Emulator timeout must be controlled separately |
| Persistence | `--save-state`, fresh emulator relaunch, status/GPIO checks | Selected Tasmota settings survive emulator process restart | Requires reuse of the same saved working image |
| Co-sim startup | `pgrep` and `ss` identified missing listener option | Diagnosed launch configuration dependency | Observer cannot connect if emulator listener is omitted |

## 5. Decisions and rationale

| Decision | Rationale |
|---|---|
| Use official Tasmota32 16.1.0 | Existing, precompiled firmware; avoids firmware development |
| Use original ESP32 target | Matches the selected Tasmota32 image |
| Use ESP-EMU 1.6.0 | Demonstrated boot and relevant networking/co-simulation interfaces |
| Use a simple ON/OFF switch | Keeps the target aligned with demonstrated firmware capabilities |
| Assign Relay1 to GPIO25 | Provides an observable output suitable for the virtual target |
| Use Python co-simulation observer | Official ESP-EMU Python API supports independent GPIO observation |
| Do not use Rust/WASM | Unnecessary for the required observer; Python is sufficient |
| Use host Mosquitto via `10.0.2.1` | Demonstrated guest-to-host MQTT connectivity and bidirectional control/telemetry |
| Use UART for configuration operations during investigation | Mutating HTTP requests were rejected by the observed HTTP security handling |
| Keep pristine factory and working saved image separate | Protects the baseline and allows persistent configuration |
| Exclude thermal/cooktop-specific logic | Requires application behaviour beyond generic Tasmota switch firmware |
| Keep Phase 2 gated | Project owner explicitly requested repository organization and Q&A first |

## 6. Known investigation issues and lessons

### 6.1 HTTP Referer/security handling

Read-only HTTP status requests worked, but mutating requests were rejected. The project must not claim that full HTTP control was proven. The observed restriction is documented as a limitation, not silently bypassed or treated as resolved.

### 6.2 GPIO observer cannot connect

The co-simulation listener must be enabled when ESP-EMU starts. If the Python observer cannot connect, inspect the process command line and listener:

```bash
pgrep -af esp-emu
ss -lntp | grep ':5590'
```

The launch must include:

```text
--cosim-tcp 127.0.0.1:5590
```

The UART bridge and co-simulation listener are separate options.

### 6.3 MQTT telemetry interval

A missing immediate STATE message after broker recovery did not mean recovery had failed. `TelePeriod` was 300 seconds. The interval was temporarily reduced to 10 seconds for the controlled recovery observation and then restored.

### 6.4 Emulator timeout

An emulator timeout can terminate the virtual device and cause the broker to report the client Offline. Test evidence must distinguish a broker interruption from an emulator process exit.

### 6.5 Save-state semantics

`--save-state` writes emulated flash state when ESP-EMU exits. The project must use the working image and understand that the saved file is modified. The pristine factory image should remain the clean baseline.

## 7. Items deliberately not claimed as proven

The following are not Phase 1 achievements and must not be stated as proven:

- Physical ESP32 electrical behaviour.
- Real relay contacts, load switching, heater behaviour, or temperature control.
- Wi-Fi radio performance, range, interference, or RF coexistence.
- BLE functionality.
- Full mutating HTTP API operation.
- Complete Tasmota feature coverage.
- Firmware security certification or production readiness.
- Automated pytest coverage of the complete REST/HTTP-to-firmware-to-GPIO/MQTT path.
- Long-duration reliability beyond the bounded experiments performed.
- Physical power-loss behaviour or real flash wear characteristics.

## 8. Previous handover point (superseded 23 December 2026)

At the time this handover point was recorded, Phase 1 architecture approval was complete, while repository organization and the planned project Q&A session remained pending.

Both activities were subsequently completed on 23 December 2026. Their completion is recorded in Section 9.

No Phase 2 implementation was authorized by the earlier architecture approval.

## 9. Phase 1 closure assessment (23 December 2026)

### 9.1 Completion summary

The Phase 1 feasibility investigation and architecture definition activities are complete.

The following work has been completed:

- The feasibility of using ESP-EMU to investigate existing connected-device firmware without physical hardware was assessed.
- Tasmota32 16.1.0 running on ESP-EMU 1.6.0 was selected as the approved firmware and emulator combination.
- The Phase 1 architecture was reviewed and approved on 22 December 2026.
- The architecture documentation was updated to describe the system components, network topology, communication paths, UART interface, GPIO observation and ESP-EMU co-simulation.
- The documented evidence and investigation results were reviewed, with demonstrated behaviour distinguished from assumptions and unproven capabilities.
- The factory firmware image and configured working image are maintained separately.
- Project repository organization and the planned project Q&A session were completed on 23 December 2026.

### 9.2 Scope boundaries and limitations

Phase 1 approval and closure assessment do not establish that every planned QA activity has been implemented or executed.

The following limitations and unproven areas remain explicit:

- Physical relay, heater, temperature sensor or appliance-load behaviour.
- Physical electrical measurements and real-world heating or temperature-control validation.
- Real Wi-Fi or Bluetooth RF behaviour; BLE testing is outside the approved scope.
- Full mutating HTTP API operation, which was restricted in the investigated setup.
- Complete Tasmota feature coverage.
- Firmware security certification or production readiness.
- Automated pytest coverage of the complete REST/HTTP-to-firmware-to-GPIO/MQTT path.
- Long-duration reliability beyond the bounded experiments performed.
- Physical power-loss behaviour or real flash wear characteristics.

These limitations must remain visible in subsequent QA planning and reporting. Emulator observations must not be presented as proof of physical hardware behaviour.

### 9.3 Phase gate and handover

The repository organization and project Q&A activities previously listed as pending in Section 8 have now been completed.

Current project state:

- **Phase 1 architecture:** Approved on 22 December 2026.
- **Phase 1 closure assessment:** Prepared; pending project-owner review and acceptance.
- **Phase 2 — Environment Implementation and Readiness:** Not started and not authorized.
- **Phase 3 — QA Strategy and Test Design:** Not started; remains gated by successful completion and acceptance of Phase 2 exit criteria.
- **Phases 4 and 5:** Not started.

No Phase 2 implementation, environment build-out, QA strategy authoring or automated test-suite implementation is authorized by this closure assessment alone.

Formal Phase 1 closure and the corresponding project milestone will be recorded only after project-owner acceptance and completion of the agreed repository review and Git workflow.
