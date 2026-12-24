# GPIO25 Observer

## 1. Purpose

The GPIO25 Observer is a Python utility that monitors the virtual GPIO25 output of the ESP32 emulated by ESP-EMU.

It reports:

- The initial GPIO25 level when the observer connects.
- Subsequent GPIO25 level changes.
- Whether the observed level is HIGH or LOW.

The observer operates independently of MQTT-reported state. It watches GPIO25 but does not drive or control it.

## 2. Requirements

- Linux environment.
- Python 3.
- ESP-EMU 1.6.0.
- Approved Tasmota32 16.1.0 firmware image.
- ESP-EMU running with its co-simulation TCP listener enabled.

The observer connects to:

```text
127.0.0.1:5590
```

ESP-EMU must be launched with:

```text
--cosim-tcp 127.0.0.1:5590
```

Refer to `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` for the complete environment startup procedure.

## 3. Dependencies and Implementation

### Python standard library

The observer and its co-simulation client use Python standard-library modules. No additional third-party Python packages are required.

### ESP-EMU co-simulation client

The following modules are copied from the ESP-EMU 1.6.0 distribution and maintained locally in this project:

```text
cosim_tcp/__init__.py
cosim_tcp/device.py
cosim_tcp/wire.py
```

They provide the device/session abstractions and protocol functions required by the observer.

These files are upstream ESP-EMU client code, not original project implementation. Their original copyright and licensing notices are retained. See `LICENSE` for the Apache License 2.0 text.

The project-maintained implementation is:

```text
gpio_observer.py
```

ESP-EMU itself remains a separately installed and executed dependency.

## 4. GPIO Configuration

The observer monitors GPIO25, which is mapped to Relay1 in the approved Tasmota configuration.

The verified active-high mapping is:

| Device state | GPIO25 level |
|---|---|
| OFF | LOW |
| ON | HIGH |

The observer does not configure the relay or generate state changes. It monitors the GPIO output exposed by ESP-EMU.

## 5. Starting the Observer

Run the following command from the repository root:

```bash
python3 tools/gpio-observer/gpio_observer.py
```

The script imports the local `cosim_tcp` package. It does not require a temporary ESP-EMU installation path.

### Expected startup output

```text
Connecting to ESP-EMU on 127.0.0.1:5590...
GPIO25 initial level: LOW
```

The initial level depends on the current firmware state.

### Expected transition output

When GPIO25 changes, the observer reports the new level:

```text
GPIO25 changed: HIGH
GPIO25 changed: LOW
```

The initial GPIO level is obtained from the ESP-EMU registration acknowledgement. Subsequent changes are received through co-simulation GPIO events and dispatched to the observer callback.

The observer reports events received from ESP-EMU. It does not issue commands to cause them.

## 6. Stopping the Observer

Stop the observer using:

```text
Ctrl+C
```

Stopping the observer does not shut down ESP-EMU or Mosquitto. Stop those components separately using the approved environment shutdown procedure.

## 7. Troubleshooting

### Connection refused

Check that:

- ESP-EMU is running.
- Its startup command includes `--cosim-tcp 127.0.0.1:5590`.
- The observer is connecting to `127.0.0.1` on port `5590`.
- No other process or port conflict is preventing the connection.

### No GPIO changes reported

Check that:

- The observer successfully connected.
- The firmware is running.
- GPIO25 is configured as the Relay1 output.
- A command that changes the relay state was issued.

The observer reports changes; it does not generate GPIO transitions.

### Python import error

Confirm that these files exist:

```text
tools/gpio-observer/cosim_tcp/__init__.py
tools/gpio-observer/cosim_tcp/device.py
tools/gpio-observer/cosim_tcp/wire.py
```

Run the observer from the repository root using the command in Section 5.

## 8. Observation Limitations

The observer monitors the virtual GPIO pad level exposed by ESP-EMU.

It does not:

- Measure physical voltage.
- Validate physical relay contacts.
- Validate an appliance load.
- Validate actual heating or other physical device behaviour.
- Drive GPIO25.

Although GPIO observation is separate from MQTT-reported device state, both observations originate from the same emulated firmware environment. They are not independent physical measurements.

The GPIO observation must therefore be reported as emulator-level evidence.

## 9. Related Documentation

- `README.md` — project overview and roadmap.
- `ARCHITECTURE.md` — approved architecture and scope boundaries.
- `docs/phase-2/ENVIRONMENT-LIFECYCLE.md` — environment startup and shutdown procedures.
- `docs/phase-2/INTEGRATED-READINESS.md` — integrated verification evidence.
- `docs/phase-2/NETWORK-DIAG.md` — MQTT and network diagnostics.
- `TROUBLESHOOT.md` — documented environment issues and recovery guidance.
- `IMPLEMENTATION.md` — GPIO observer implementation details.
