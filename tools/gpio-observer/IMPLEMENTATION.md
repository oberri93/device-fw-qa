## Engineering Decision: GPIO Observer Technology Selection

### 1. Problem to Solve

The approved environment uses ESP-EMU to execute the Tasmota32 firmware.

The QA environment requires an observation mechanism capable of monitoring the virtual GPIO25 output independently of MQTT and HTTP-reported device state.

The required observer must:

- Connect to the existing ESP-EMU co-simulation interface.
- Request observation access to GPIO25.
- Avoid driving or modifying the GPIO pin.
- Read the initial GPIO level.
- Report subsequent GPIO level changes.
- Be maintainable within the project repository.
- Avoid introducing unnecessary dependencies or additional simulator components.

The solution must remain within the approved Phase 1 architecture and Phase 2 scope.

### 2. How the Selected Solution Was Identified

The GPIO observation mechanism was investigated through the co-simulation interface already provided by ESP-EMU.

During the investigation, the ESP-EMU co-simulation Python client was identified as an existing implementation capable of communicating with the emulator.

Its API provides the functionality needed by the observer:

- Device: provides the abstraction for a co-simulation device.
- Session: manages the co-simulation connection and execution.
- wire: provides the protocol functions, including GPIO claim and pin-level decoding.

The existing client made it possible to implement GPIO observation without developing a new communication protocol client.

A GPIO observation mechanism was then demonstrated using the co-simulation TCP interface.

The observer successfully used GPIO25 watch access, obtained the initial pin state and received subsequent GPIO changes during the earlier project investigation.

This behavior was revalidated using the maintained project component during Phase 2 Milestone 2.4:

- The observer connected to 127.0.0.1:5590.
- The initial GPIO25 level was LOW.
- An HTTP Power ON command caused the observer to report GPIO25 HIGH.
- An HTTP Power OFF command caused the observer to report GPIO25 LOW.
- The observer disconnected after Ctrl+C.

This confirms the maintained component can observe the approved GPIO mapping through the existing co-simulation interface.

The observed mapping was:

| Tasmota state | Virtual GPIO25 |
|---|---|
| OFF | LOW |
| ON | HIGH |

This demonstrated that the existing ESP-EMU co-simulation interface was suitable for the required QA observation.

### 3. Selected Technology

The selected implementation uses:

- Python for the project-maintained GPIO observer.
- ESP-EMU's existing Python co-simulation client.
- The co-simulation TCP interface at 127.0.0.1:5590.
- GPIO25 as the monitored output.

The observer uses the existing Device and Session abstractions and the GPIO protocol functions provided by the upstream client.

The GPIO claim uses:

    wire.gpio_claim(0, 1 << GPIO_PIN)

The drive mask is zero, while the watch mask selects GPIO25.

For GPIO25:

- Drive mask: 0
- Watch mask: 1 << 25 = 33554432 = 0x02000000
- Edge mask: 0

This allows observation without requesting GPIO drive access. The observer receives the initial pin levels through the registration acknowledgement and subsequent changes through GPIO-level events dispatched by the co-simulation client.

### 4. Why Python Was Selected

Python was selected primarily because ESP-EMU already provides the required Python co-simulation client.

This provides several concrete engineering advantages.

#### 4.1 Existing protocol implementation

The existing client already implements the communication required to interact with ESP-EMU's co-simulation interface.

The observer can reuse this implementation instead of developing a separate protocol client.

This reduces duplicated functionality and avoids unnecessary protocol implementation work.

#### 4.2 Direct API reuse

The existing Device, Session and wire interfaces provide the functionality required by the observer.

The project-maintained code therefore remains small and focused on GPIO observation rather than TCP communication and protocol handling.

#### 4.3 No additional third-party Python packages

The observer and the required vendored client modules use Python standard-library functionality.

No additional third-party Python package is required for this component.

#### 4.4 Maintainability

The observer can be maintained as a small project component.

The required upstream modules are included locally, preserving their original source notices and licensing information.

This removes the dependency on the original temporary import path under /tmp.

#### 4.5 Consistency with the existing dependency

Using the language and API already provided by ESP-EMU avoids introducing a second implementation of the co-simulation client solely for GPIO observation.

### 5. Why Rust Was Not Selected

Rust is a technically valid alternative for implementing a GPIO observer.

However, the decision was not based on a claim that Rust is unsuitable or inferior.

The relevant consideration was the existing ESP-EMU dependency.

ESP-EMU provides a Python co-simulation client that already implements the required communication and GPIO observation interfaces.

Selecting Rust would require an alternative integration approach, such as:

- Developing a Rust client for the ESP-EMU co-simulation TCP protocol.
- Integrating an independently available compatible implementation, if one exists.
- Maintaining the additional protocol integration and its compatibility with ESP-EMU.

This would introduce additional implementation and maintenance responsibilities.

It would also duplicate functionality already available through the Python client.

For the limited requirement of observing one virtual GPIO output, no demonstrated technical benefit justifies introducing that additional implementation effort.

Therefore, Python was selected because it provides the most direct reuse of the existing ESP-EMU co-simulation implementation.

This is a project-specific engineering decision, not a general comparison of Python and Rust.

No Rust implementation or comparative performance benchmark was conducted as part of this decision.

### 6. Alternatives and Decision Summary

| Consideration | Selected Python implementation | Separate Rust implementation |
|---|---|---|
| Existing ESP-EMU client | Directly reusable | Requires separate integration |
| Co-simulation protocol | Existing implementation | Requires compatible Rust client or new implementation |
| GPIO observation logic | Small project-maintained component | Must be implemented in Rust |
| Additional third-party dependencies | None required by the observer | Depends on the chosen integration |
| Maintenance | Observer plus vendored upstream modules | Observer plus separate protocol integration |
| Evidence for this project | Existing co-simulation mechanism demonstrated | No implementation or benchmark performed |

The Python implementation was selected because it reuses the existing supported integration path and satisfies the required GPIO observation behavior with limited additional code.

### 7. Decision Boundaries

The decision is limited to the current project requirement.

It does not establish that Python is universally preferable to Rust for embedded systems or firmware QA.

A different language could be justified by different requirements, such as an existing Rust-based test infrastructure or a requirement for a standalone Rust integration.

Neither requirement exists in the approved architecture.

The selected solution therefore remains Python-based unless a future project-owner-approved change establishes a concrete technical reason to reconsider it.

### 8. Source Attribution and Maintenance Ownership

The project component contains the following source files:

| File | Origin and ownership |
|---|---|
| gpio_observer.py | Project-maintained implementation |
| cosim_tcp/__init__.py | Copied from ESP-EMU 1.6.0 distribution |
| cosim_tcp/device.py | Copied from ESP-EMU 1.6.0 distribution |
| cosim_tcp/wire.py | Copied from ESP-EMU 1.6.0 distribution |
| LICENSE | License text copied from ESP-EMU distribution |

The original copyright, SPDX and Apache-2.0 notices in the upstream Python files are retained.

The upstream modules are included locally to avoid dependence on a temporary ESP-EMU source path. They remain upstream code and should not be represented as original project implementation.

The project is responsible for maintaining gpio_observer.py and preserving the attribution and licensing information of the copied upstream modules.

### 9. Final Engineering Decision

The project uses a Python GPIO observer integrated with the ESP-EMU 1.6.0 co-simulation client.

The decision is supported by:

- An existing ESP-EMU Python client.
- Reusable Device, Session and GPIO protocol interfaces.
- Demonstrated GPIO25 observation through the co-simulation interface.
- No additional third-party Python package requirement.
- A small and maintainable project-owned observer.
- Avoidance of unnecessary protocol reimplementation.

The three upstream co-simulation modules remain attributed to ESP-EMU. Only gpio_observer.py is the project-maintained observer implementation.

This solution satisfies the approved GPIO observation requirement without introducing another emulator, simulator or communication architecture.
