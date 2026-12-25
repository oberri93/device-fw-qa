# M3.2 --- QA Strategy Diagrams

**Project:** Virtual Connected-Device Firmware QA\
**Purpose:** Supporting diagrams for the M3.2 QA Strategy and Test
Architecture.\
**Status:** Approved supporting diagrams for M3.2

> These diagrams document the already-approved Phase 1/2 environment and
> M3.1 requirements. They do not authorize changes to the architecture
> or add new project components. Wi-Fi disconnection and access-point outage
> testing are excluded from the approved scope.

------------------------------------------------------------------------

## 1. System architecture and communication

This diagram shows the current virtual device, its communication paths,
and the independent GPIO observation path.

``` mermaid
flowchart TB
    subgraph HOST["Host machine"]
        MQTT["Mosquitto broker<br/>127.0.0.1:1883"]
        OBS["Python GPIO observer"]
        HTTP_ACCESS["HTTP host access<br/>127.0.0.1:18080"]
    end

    subgraph EMU["ESP-EMU — virtual ESP32 environment"]
        TASMOTA["Tasmota 16.1.0<br/>ESP32 virtual device"]
        GPIO["GPIO25<br/>OFF = LOW · ON = HIGH"]
        WIFI["Emulated network / Wi-Fi<br/>10.0.2.0/24"]
        TASMOTA --- GPIO
        TASMOTA --- WIFI
    end

    WIFI <-->|"MQTT TCP<br/>guest → 10.0.2.1:1883"| MQTT
    HTTP_ACCESS <-->|"Port forwarding<br/>host :18080 → guest :80"| TASMOTA
    OBS <-->|"GPIO co-simulation TCP<br/>127.0.0.1:5590"| GPIO

    CLIENT["Test client / pytest"] -->|"MQTT publish / subscribe"| MQTT
    CLIENT -->|"HTTP requests"| HTTP_ACCESS
    CLIENT -->|"Observer control / evidence"| OBS
```

### Communication-path notes

-   **MQTT:** Tasmota in the emulated guest network connects to the host
    Mosquitto broker at `10.0.2.1:1883`. The broker is also reachable
    from the host at `127.0.0.1:1883`.
-   **HTTP:** The host accesses the Tasmota HTTP service through
    `127.0.0.1:18080`, forwarded by ESP-EMU to guest port `80`.
-   **GPIO observation:** The Python observer connects to the ESP-EMU
    co-simulation TCP endpoint at `127.0.0.1:5590` and observes GPIO25.
    It does not drive the pin.
-   **Wi-Fi boundary:** The network is emulated. This setup does not
    provide physical RF, range, interference, or throughput validation.
-   **GPIO boundary:** The observer reports the virtual GPIO pad state,
    not physical voltage or relay-contact behaviour.

------------------------------------------------------------------------

## 2. Test-level architecture

This diagram follows the five test levels explicitly defined in the
approved Phase 3 `PLAN.md`. Test levels and functional test modules are
separate classifications.

``` mermaid
flowchart TB
    U["1. UNIT<br/>Verify project-owned Python logic independently<br/><br/>Example: observer parsing, validation and timeout-handling logic"]
    CI["2. COMPONENT / INTERFACE<br/>Verify individual project components and their interfaces<br/><br/>Examples: GPIO observer component; MQTT client ↔ broker boundary; HTTP client ↔ Tasmota boundary"]
    I["3. INTEGRATION<br/>Verify interactions between firmware, MQTT, emulator and observer<br/><br/>Example: MQTT command → Tasmota processing → GPIO25 → observer"]
    E["4. END-TO-END<br/>Verify the complete supported ON/OFF workflow<br/><br/>Example: issue command, check reported state and independently observed GPIO result"]
    R["5. RESILIENCE<br/>Verify relevant interruption and recovery behaviour<br/><br/>Examples: broker interruption, device unavailability and GPIO observer disconnection/recovery"]

    U --> CI --> I --> E --> R

    B["Behaviour coverage: positive · negative · fault injection · recovery"]
    B -. "consider at applicable levels" .-> U
    B -. "consider at applicable levels" .-> CI
    B -. "consider at applicable levels" .-> I
    B -. "consider at applicable levels" .-> E
    B -. "central focus" .-> R
```

### Interpretation

-   **Unit:** Tests project-owned Python logic in isolation. It does not
    mean modifying or unit-testing the unmodified Tasmota firmware
    source.
-   **Component / Interface:** Covers individual project components and
    their communication interfaces. Interface checks remain within this
    combined level, consistent with the approved plan.
-   **Integration:** Checks interactions among firmware, MQTT, emulator
    and observer.
-   **End-to-end:** Checks the complete supported ON/OFF workflow
    against its expected outcomes.
-   **Resilience:** Checks behaviour during relevant interruptions and
    after recovery.

Positive, negative and fault-injection scenarios should be included
wherever applicable. Recovery is explicitly covered by the Resilience
level and may also be relevant within integration or end-to-end
scenarios.

The levels above are the approved Phase 3 planning baseline. Detailed
test cases, requirement traceability and evidence/reporting specifications
are documented in `TEST-DESIGN.md`, `TRACEABILITY.md` and
`EVIDENCE-AND-REPORTING.md`.

------------------------------------------------------------------------

## 3. Automated test execution workflow

This workflow represents the approved CI/CD expectations at a strategy
level. Exact Jenkins stages, job configuration, test-suite contents, and
implementation details belong to the later automation work.

``` mermaid
flowchart TD
    TRIGGER["Pipeline trigger"]
    DECIDE{"Change type?"}
    SKIP["Documentation-only change<br/>Skip automated test execution"]
    START["Relevant code / test / configuration change<br/>or manual run"]
    PREP["Prepare execution environment"]
    READY["Environment readiness checks<br/>ESP-EMU · Mosquitto · HTTP · GPIO observer"]
    CHECK{"Environment ready?"}
    FAILREADY["Report readiness failure<br/>Collect diagnostics · Cleanup"]
    SELECT["Select requested test suite"]
    RUN["Execute pytest tests"]
    RESULT["Collect test results and evidence"]
    REPORT["Publish JUnit and human-readable HTML reports"]
    CLEAN["Cleanup, including after failures"]
    STATUS["Set accurate final pipeline status"]

    TRIGGER --> DECIDE
    DECIDE -->|"Documentation only"| SKIP
    DECIDE -->|"Relevant changes"| START
    DECIDE -->|"Manual execution"| START
    START --> PREP --> READY --> CHECK
    CHECK -->|"No"| FAILREADY --> STATUS
    CHECK -->|"Yes"| SELECT --> RUN --> RESULT --> REPORT --> CLEAN --> STATUS
    SKIP --> STATUS
```

### Workflow notes

-   Documentation-only changes skip automated test execution, according
    to the approved pipeline policy.
-   Relevant source-code, test-code, or configuration changes trigger
    the appropriate validation. Mixed documentation and relevant changes
    still trigger validation.
-   Manual execution remains available.
-   Readiness checks must establish that required services and
    interfaces are available before tests run.
-   Test results, logs, and useful failure evidence should be retained
    and reported.
-   Cleanup must be attempted even when readiness checks or tests fail.
-   The final pipeline status must accurately reflect success, failure,
    or abort.
-   The Jenkins controller and dedicated secured agent remain separate
    execution/security boundaries, even though both run locally.

------------------------------------------------------------------------

## Review notes and boundaries

1.  The system diagram documents the accepted virtual environment; it
    does not imply physical Wi-Fi or hardware validation.
2.  Wi-Fi disconnection and access-point outage testing are excluded
    from the approved scope. Only virtual Wi-Fi SSID visibility is included.
3.  Detailed test cases, requirement-to-test traceability, and
    individual test flowcharts are reserved for M3.3.
4.  Pytest implementation and Jenkins pipeline implementation are
    reserved for Phase 4.
