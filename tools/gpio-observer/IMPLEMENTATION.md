# GPIO Observer — Engineering Decision

## 1. Decision Context

The approved architecture requires independent observation of the virtual GPIO25 output exposed by ESP-EMU.

The observer must:

- Connect to the existing ESP-EMU co-simulation interface.
- Request observation access to GPIO25 without driving it.
- Obtain the initial GPIO level.
- Report subsequent GPIO level changes.
- Remain maintainable within the project repository.
- Avoid unnecessary dependencies or additional simulator components.

The solution must remain within the approved architecture and project scope.

## 2. Investigation and Technical Finding

The investigation identified an existing Python co-simulation client supplied with ESP-EMU 1.6.0.

Its interfaces provide the functionality required by the observer:

- `Device` — abstraction for a co-simulation device.
- `Session` — manages the co-simulation connection and execution.
- `wire` — provides protocol functions, including GPIO claim and pin-level decoding.

The existing client made it possible to implement GPIO observation without developing a separate communication protocol client.

GPIO25 observation was demonstrated during the project investigation and subsequently revalidated during Phase 2 Milestone 2.4.

The maintained observer connected through the co-simulation TCP interface, obtained the initial GPIO level, and reported the corresponding output changes.

The verified mapping is:

| Tasmota state | Virtual GPIO25 |
|---|---|
| OFF | LOW |
| ON | HIGH |

This confirms that the existing ESP-EMU co-simulation interface supports the project's GPIO observation requirement.

## 3. Selected Technology and Implementation

The selected implementation uses:

- Python for the project-maintained observer.
- ESP-EMU 1.6.0's existing Python co-simulation client.
- The co-simulation TCP endpoint `127.0.0.1:5590`.
- GPIO25 as the monitored output.

The observer reuses the existing `Device`, `Session` and `wire` interfaces.

### GPIO access configuration

The GPIO claim is:

```python
wire.gpio_claim(0, 1 << GPIO_PIN)
```

The drive mask is zero, while the watch mask selects GPIO25.

For GPIO25:

| Parameter | Value |
|---|---|
| Drive mask | `0` |
| Watch mask | `1 << 25` |
| Decimal watch mask | `33554432` |
| Hexadecimal watch mask | `0x02000000` |
| Edge mask | `0` |

This requests observation without requesting GPIO drive access.

The initial pin level is obtained from the registration acknowledgement. Subsequent changes are received through GPIO-level events dispatched by the co-simulation client.

## 4. Why Python Was Selected

Python was selected because ESP-EMU already provides the required Python co-simulation client.

This provides several engineering advantages.

### 4.1 Existing protocol implementation

The existing client implements the communication required to interact with the ESP-EMU co-simulation interface.

The observer can reuse it rather than developing a separate protocol client.

### 4.2 Small project-maintained component

The existing `Device`, `Session` and `wire` interfaces handle the co-simulation integration.

The project-maintained code therefore focuses on GPIO observation rather than TCP communication and protocol implementation.

### 4.3 No additional third-party Python packages

The observer and the required vendored client modules use Python standard-library functionality.

No additional third-party Python package is required for this component.

### 4.4 Maintainability

The observer is maintained as a small project component.

The required upstream modules are included locally, with their original source notices and licensing information retained.

This avoids dependence on a temporary import path under `/tmp`.

### 4.5 Consistency with the existing dependency

Using the Python client already supplied by ESP-EMU avoids introducing a second implementation of the co-simulation protocol solely for GPIO observation.

## 5. Why Rust Was Not Selected

Rust is a technically valid alternative for implementing a GPIO observer.

The decision was not based on a claim that Rust is unsuitable or inferior.

The relevant consideration was the existing ESP-EMU dependency: it provides a Python client that already implements the required communication and GPIO observation interfaces.

A separate Rust implementation would require an alternative integration approach, such as:

- Developing a Rust client for the ESP-EMU co-simulation TCP protocol.
- Finding and integrating a compatible existing implementation, if available.
- Maintaining that integration and its compatibility with ESP-EMU.

This would introduce additional implementation and maintenance responsibilities while duplicating functionality already available through the Python client.

For the limited requirement of observing one virtual GPIO output, no demonstrated technical benefit justifies that additional effort.

Python was therefore selected because it provides the most direct reuse of the existing ESP-EMU integration.

This is a project-specific engineering decision, not a general comparison of Python and Rust. No Rust implementation or comparative performance benchmark was conducted.

## 6. Alternatives and Decision Summary

| Consideration | Python implementation | Separate Rust implementation |
|---|---|---|
| Existing ESP-EMU client | Directly reusable | Requires separate integration |
| Co-simulation protocol | Existing implementation | Requires compatible Rust client or new implementation |
| GPIO observation logic | Small project-maintained component | Must be implemented in Rust |
| Additional third-party dependencies | None required by the observer | Depends on the chosen integration |
| Maintenance | Observer plus vendored upstream modules | Observer plus separate protocol integration |
| Evidence for this project | Existing co-simulation mechanism demonstrated | No implementation or benchmark performed |

The Python implementation was selected because it reuses the existing integration path and satisfies the GPIO observation requirement with limited additional code.

## 7. Decision Boundaries

The decision applies only to the current project requirement.

It does not establish that Python is universally preferable to Rust for embedded systems or firmware QA.

A different language could be justified by different requirements, such as an existing Rust-based test infrastructure or a requirement for a standalone Rust integration.

Neither requirement exists in the approved architecture.

The selected solution remains Python-based unless a future project-owner-approved change establishes a concrete technical reason to reconsider it.

## 8. Source Attribution and Maintenance Ownership

The component contains the following source files:

| File | Origin and ownership |
|---|---|
| `gpio_observer.py` | Project-maintained implementation |
| `cosim_tcp/__init__.py` | Copied from ESP-EMU 1.6.0 distribution |
| `cosim_tcp/device.py` | Copied from ESP-EMU 1.6.0 distribution |
| `cosim_tcp/wire.py` | Copied from ESP-EMU 1.6.0 distribution |
| `LICENSE` | License text copied from ESP-EMU distribution |

The original copyright, SPDX and Apache-2.0 notices in the upstream Python files are retained.

The upstream modules are included locally to avoid dependence on a temporary ESP-EMU source path. They remain upstream code and must not be represented as original project implementation.

The project is responsible for maintaining `gpio_observer.py` and preserving the attribution and licensing information of the copied upstream modules.

## 9. Final Engineering Decision

The project uses a Python GPIO observer integrated with the ESP-EMU 1.6.0 co-simulation client.

The decision is supported by:

- An existing ESP-EMU Python client.
- Reusable device, session and GPIO protocol interfaces.
- Demonstrated GPIO25 observation through the co-simulation interface.
- No additional third-party Python package requirement.
- A small project-maintained observer.
- Avoidance of unnecessary protocol reimplementation.

Only `gpio_observer.py` is the project-maintained observer implementation. The three co-simulation modules remain attributed to ESP-EMU.
