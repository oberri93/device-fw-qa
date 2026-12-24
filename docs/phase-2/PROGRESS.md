# Phase 2 Progress

**Project:** Virtual Connected-Device Firmware QA
**Phase:** Phase 2 — Environment Implementation and Readiness
**Last updated:** 23 December 2026

## Current status

Milestones 2.1, 2.2, 2.3, 2.4, and 2.5 have been completed and formally accepted.

Milestone 2.5 — Environment Control and Diagnostics — is the latest accepted milestone.

Milestone 2.6 — Integrated Environment Readiness Verification — has not started. Phase 2 remains in progress. Phase 3 has not been authorized.

## Completed work

- **Milestone 2.1:** Environment baseline established and accepted.
- **Milestone 2.2:** Firmware and emulator startup established and accepted.
- **Milestone 2.3:** Network and communication readiness established and accepted.
- **Milestone 2.4:** GPIO observation readiness established and accepted.
- **Milestone 2.5:** Environment lifecycle, recovery, protection, and diagnostics documented and verified as applicable.

## Latest milestone evidence — 2.5

The environment lifecycle procedure documents normal startup, controlled shutdown, working-image recovery, protection, and diagnostic access.

The normal ESP-EMU startup procedure was exercised with the approved firmware image, HTTP forwarding, UART TCP bridge, and GPIO co-simulation listener. UART console access and GPIO observer attachment were verified.

The working firmware image was restored in place from the committed Git revision. Its SHA256 matched the approved working-image hash:

`41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`

The factory image's filesystem protection and integrity were checked. This protection guards against ordinary accidental modification, not deliberate changes by a privileged user.

The normal emulator lifecycle was completed, and the UART and co-simulation listeners were confirmed released after shutdown.

## Known limitation

Persistence of the `HTTP_API` setting across a clean emulator restart has not been verified. It remains an explicitly documented limitation and is not considered a passed verification.

## Current stopping point

Milestone 2.5 has been formally accepted. Its lifecycle and troubleshooting documentation, together with related project documentation updates, have been published on the `phase-2` branch.

This progress record reflects the current accepted milestone status. Milestone 2.6 has not started.

## Related documentation

- `docs/phase-2/ENVIRONMENT-LIFECYCLE.md`
- `docs/phase-2/TROUBLESHOOT.md`
- `docs/phase-2/NETWORK-DIAG.md`
- `docs/firmware/WORKING-IMAGE.md`
