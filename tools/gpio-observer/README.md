# GPIO25 Observer

## 1. Purpose

The GPIO25 Observer is a Python utility used to monitor the virtual GPIO25 output of the ESP32 emulated by ESP-EMU.

It connects to the ESP-EMU co-simulation TCP interface and reports:
- The initial GPIO25 level when the observer connects.
- Subsequent GPIO25 level changes.
- Whether the observed level is HIGH or LOW.

The observer operates independently of MQTT and does not drive or control GPIO25.

## 2. Directory Structure

tools/
└── gpio-observer/
    ├── gpio_observer.py
    ├── cosim_tcp/
    │   ├── __init__.py
    │   ├── device.py
    │   └── wire.py
    ├── LICENSE
    ├── README.md
    └── IMPLEMENTATION.md

## 3. Requirements

- Linux environment.
- Python 3.
- ESP-EMU 1.6.0.
- Approved Tasmota32 16.1.0 firmware image.
- ESP-EMU launched with its co-simulation TCP listener enabled.

The observer connects to 127.0.0.1:5590.

ESP-EMU must be launched with:

--cosim-tcp 127.0.0.1:5590

## 4. Dependencies

### Python standard library

The observer uses Python standard-library modules:
- sys
- types.SimpleNamespace

The vendored co-simulation client also uses Python standard-library modules.

No additional third-party Python packages are required.

### ESP-EMU co-simulation client

The following Python modules are copied from the ESP-EMU 1.6.0 distribution and maintained locally within this project:

- cosim_tcp/__init__.py
- cosim_tcp/device.py
- cosim_tcp/wire.py

They provide the device/session abstractions and protocol functions required by the observer.

These files are upstream ESP-EMU client code, not original project implementation. Their original copyright and licensing notices are retained. See LICENSE for the Apache License 2.0 text.

The project-maintained implementation is gpio_observer.py.

ESP-EMU itself remains a separately installed and executed dependency.

## 5. GPIO Configuration

The observer monitors GPIO25, which is mapped to Relay1 in the approved Tasmota smart-switch configuration.

The verified active-high mapping is:

| Device state | GPIO25 level |
|---|---|
| OFF | LOW |
| ON | HIGH |

The observer does not configure the relay or generate state changes. It only monitors the GPIO output exposed by ESP-EMU.

## 6. Starting the Environment

Before starting the observer:

1. Start Mosquitto according to the approved environment procedure.
2. Start ESP-EMU using the approved firmware image and startup configuration.
3. Ensure the startup command includes --cosim-tcp 127.0.0.1:5590.
4. Confirm that the firmware has booted successfully.
5. Start the GPIO observer.

The UART TCP bridge and co-simulation TCP listener are separate interfaces:

| Interface | Host endpoint | Purpose |
|---|---|---|
| UART TCP bridge | 127.0.0.1:5555 | ESP-EMU UART0 console access |
| Co-simulation TCP | 127.0.0.1:5590 | GPIO observation |

The GPIO observer uses port 5590, not the UART bridge on port 5555.

## 7. Starting the Observer

Run from the repository root:

python3 tools/gpio-observer/gpio_observer.py

The script imports the local cosim_tcp package. It does not require a temporary ESP-EMU installation path.

### Expected startup output

Connecting to ESP-EMU on 127.0.0.1:5590...
GPIO25 initial level: LOW

The initial level depends on the current firmware state.

### Expected transition output

When GPIO25 changes, the observer reports the new level:

GPIO25 changed: HIGH
GPIO25 changed: LOW

The observer reports events received from ESP-EMU. It does not issue commands to cause them.

The initial GPIO level is obtained from the ESP-EMU registration acknowledgement. Subsequent GPIO level changes are received through co-simulation GPIO events and dispatched to the observer callback.

## 8. Stopping the Observer

Stop the observer using Ctrl+C.

Stop ESP-EMU separately using its documented controlled shutdown procedure.

Stopping the observer does not shut down ESP-EMU or Mosquitto.

## 9. Troubleshooting

### Connection refused

Check that:
- ESP-EMU is running.
- Its startup command includes --cosim-tcp 127.0.0.1:5590.
- The observer is connecting to 127.0.0.1 on port 5590.

### No GPIO changes reported

Check that:
- The observer successfully connected.
- The firmware is running.
- GPIO25 is configured as the Relay1 output.
- A command that changes the relay state was issued.

The observer reports changes; it does not generate GPIO transitions.

### Python import error

Confirm that these files exist:

tools/gpio-observer/cosim_tcp/__init__.py
tools/gpio-observer/cosim_tcp/device.py
tools/gpio-observer/cosim_tcp/wire.py

Run the observer from the repository root using the command in Section 7.

## 10. Observation Limitations

The observer monitors the virtual GPIO pad level exposed by ESP-EMU.

It does not:
- Measure physical voltage.
- Validate physical relay contacts.
- Validate an appliance load.
- Validate actual heating or other physical device behavior.
- Drive GPIO25.
- Replace MQTT, HTTP, or UART diagnostics.

The GPIO observation is an emulator-level signal.

Although it is separate from MQTT-reported device state, both observations originate from the same emulated firmware environment. They are not independent physical measurements.

## 11. Project Scope

This component supports the approved Virtual Connected-Device Firmware QA architecture.

Its scope is limited to monitoring GPIO25 through the ESP-EMU co-simulation interface.

It does not introduce additional emulators, physical hardware, thermal models, virtual temperature sensors, BLE testing, Home Assistant integration, or additional firmware features.

Any extension beyond the approved scope requires explicit project-owner approval.

## 12. Related Documentation

- README.md — project overview.
- ARCHITECTURE.md — approved project architecture.
- TROUBLESHOOT.md — general environment troubleshooting.
- docs/phase-1/PROGRESS.md — Phase 1 investigation and accepted evidence.
- docs/phase-2/PLAN.md — approved and frozen Phase 2 plan.
- docs/phase-2/PROGRESS.md — Phase 2 progress record.
- docs/phase-2/NETWORK-DIAG.md — network and communication diagnostics.
- IMPLEMENTATION.md — GPIO observer implementation details.
