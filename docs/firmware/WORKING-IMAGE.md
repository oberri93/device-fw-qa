# Tasmota32 Firmware Images

## 1. Purpose

This document records the provenance, contents, integrity and intended use of the two Tasmota32 images maintained by this project.

Both images are intentionally version-controlled:

- The baseline image provides a clean firmware starting point.
- The configured working image provides a reusable emulator state with the project environment configuration already saved.

The working image is not a custom firmware build. It is the saved flash state of the official, unmodified Tasmota firmware running in ESP-EMU.

## 2. Image inventory

| Image | Repository path | Purpose |
|---|---|---|
| Factory image | `firmware/baseline/tasmota32.factory.bin` | Pristine baseline |
| Working image | `firmware/configured/tasmota32-working.bin` | Persisted project configuration |

### 2.1 Baseline image

- Firmware: Official Tasmota 16.1.0.
- Target: Original dual-core ESP32 (Xtensa LX6).
- Source: Official Tasmota release distribution.
- Download URL: https://ota.tasmota.com/tasmota32/release-16.1.0/tasmota32.factory.bin
- File size: 3,160,224 bytes.
- SHA-256: `3a41b7aa509979882ffba406a9576b1cbe390a4ed3799609d3a086c0fb87749f`

This image is retained unchanged as the clean baseline.

### 2.2 Configured working image

- Firmware: Official Tasmota 16.1.0.
- Target: Original dual-core ESP32 (Xtensa LX6).
- Emulator: ESP-EMU 1.6.0.
- File size: 4,194,304 bytes.
- SHA-256: `41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`

The working image was created from a separate copy of the factory image. It was configured during the Phase 1 feasibility investigation and saved using ESP-EMU's `--save-state` option.

On clean emulator termination, ESP-EMU reported:

`Flash state saved to 'firmware/tasmota32-working.bin'`

The same working image was subsequently relaunched and its persisted configuration verified.

## 2.3 Configuration changes from the factory baseline

The factory image is retained as the clean, unconfigured baseline. The
working image contains the following project-specific configuration:

| Configuration | Factory baseline | Working image |
|---|---|---|
| Wi-Fi station | No project network configured | Configured station network |
| Guest IP | No project network configuration | `10.0.2.2` |
| Gateway | No project network configuration | `10.0.2.1` |
| MQTT broker | No project broker configured | `10.0.2.1:1883` |
| GPIO25 | No project relay assignment | Assigned to Relay1 |
| TelePeriod | Factory default | `300` seconds |

These are configuration changes, not firmware source-code modifications.
The working image continues to use the official, unmodified Tasmota 16.1.0
firmware.

HTTP API troubleshooting configuration is not included in this comparison
until its persistence across a clean restart has been verified.

## 3. Configuration represented in the working image

The following configuration was verified after saving and relaunching the working image:

| Setting | Configured value |
|---|---|
| Tasmota version | 16.1.0 |
| ESP32 target | Original ESP32 |
| Wi-Fi | Configured station network |
| Guest IP address | `10.0.2.2` |
| Guest gateway | `10.0.2.1` |
| MQTT broker address | `10.0.2.1` |
| MQTT broker port | `1883` |
| GPIO25 | Relay1 |
| TelePeriod | `300` seconds |

Wi-Fi credential values are intentionally excluded from this document.

The MQTT broker is an external host-side Mosquitto service. The Python GPIO observer is also host-side infrastructure. Neither is installed inside the Tasmota image.

The temporary TelePeriod value of 10 seconds used during MQTT recovery investigation was restored to 300 seconds before the working image was saved and reverified.

## 4. Persistence and reuse

ESP-EMU's `--save-state` option saves the emulated flash state when the emulator exits.

For normal QA runs, start ESP-EMU without `--save-state`. Runtime changes must not be intentionally persisted to the working image. Use `--save-state` only for an explicitly intended configuration update, followed by configuration verification, SHA-256 recalculation and documentation update.

To preserve the configured environment:

1. Start ESP-EMU using the configured working image.
2. Perform the required configuration or investigation.
3. Terminate the emulator cleanly.
4. Confirm the emulator reports that flash state was saved.
5. Relaunch using the same working image.
6. Verify the required settings after startup.

The factory image must remain unchanged. Configuration changes intended to be retained must be made against the working image.

A clean emulator shutdown is required for the documented save procedure. Do not assume that changes are persisted automatically after every command or test.

## 5. Integrity verification

Run the following from the repository root:

```bash
sha256sum \
  firmware/baseline/tasmota32.factory.bin \
  firmware/configured/tasmota32-working.bin
```

Expected SHA-256 values:

| Image | Expected SHA-256 |
|---|---|
| Factory | `3a41b7aa509979882ffba406a9576b1cbe390a4ed3799609d3a086c0fb87749f` |
| Working | `41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5` |

A hash mismatch means the image differs from the recorded version and must be investigated before it is used as the approved project image.

### 5.1 Filesystem protection

The following permissions were applied and verified during Phase 2 Milestone 2.5:

| Item | Permissions | Purpose |
|---|---:|---|
| Factory image | `444` | Read-only factory baseline |
| Factory directory | `755` | Prevent ordinary group and other users from writing |
| Working image | `664` | Owner and group can update the working image |
| Configured-image directory | `775` | Owner and group can manage the working image |

Verify permissions from the repository root:

    ls -l firmware/baseline/tasmota32.factory.bin firmware/configured/tasmota32-working.bin
    ls -ld firmware/baseline firmware/configured

These permissions guard against ordinary accidental modification, not intentional changes by the owner or privileged processes.

Git does not preserve the complete filesystem permission values. Verify them separately after checkout or recovery.

### 5.2 Git-based recovery verification

Both firmware images are tracked in Git.

The following recovery checks were completed:

- Extracted the factory image from the committed Git revision to a temporary file and verified its SHA-256.
- Extracted the working image from the committed Git revision to a temporary file and verified its SHA-256.
- Restored the working image from the committed Git revision directly to `firmware/configured/tasmota32-working.bin`.
- Verified the restored image at its actual repository path against the approved working-image SHA-256.

Verified working-image SHA-256 after restoration:

`41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`

This verifies in-place working-image recovery from the committed revision. It does not establish persistence of every Tasmota runtime setting across emulator restarts.

For the complete recovery procedure, refer to `docs/phase-2/ENVIRONMENT-LIFECYCLE.md`.

## 6. Comparison limitations

The factory and working images have different file sizes:

- Factory image: 3,160,224 bytes.
- Working image: 4,194,304 bytes.

The size difference does not represent the size of the configuration changes. The files represent different image/state representations, so a raw byte comparison or percentage difference must not be interpreted as a measure of how much firmware was modified.

The working image is a saved emulator flash state, not evidence of a recompiled or source-modified Tasmota firmware build.

## 7. Security and sharing considerations

The working image contains persisted network configuration. Treat it as potentially containing Wi-Fi credentials or other environment-specific values.

Excluding credentials from documentation does not remove them from a binary image. Before sharing the image with colleagues or pushing it to a remote repository, verify that its persisted contents do not expose credentials or other sensitive environment data.

A private repository is not a substitute for secret management. If the image contains credentials that must not be shared, prepare and verify a sanitized reusable image before distributing it.

## 8. Image revision policy

The two images have distinct roles and must remain separate.

- Do not overwrite the baseline image with a configured image.
- Preserve the working image when its configuration is the approved reusable project state.
- When intentionally changing the working image, verify its configuration, calculate its new SHA-256 hash, and update this document.
- Record meaningful image revisions through the repository's normal reviewed Git workflow.
- Do not silently replace an image while leaving its old hash documented.

The Git history is the record of approved image revisions.



## 9. Integrated Milestone 2.6 integrity check

Following the integrated environment verification on 24 December 2026,
the working-image SHA256 was checked again.

The user confirmed that the command output ended in `5b5`, matching
the suffix of the approved working-image hash:

`41ae89532a4813d0a19da3cac7597d0819fdf9aa27d80df905dbb083a1ef35b5`

The complete command output was not retained in the evidence record.
Accordingly, this is recorded as the user's confirmation of the
expected hash suffix, not as an independently preserved full hash
transcription.

The integrated ESP-EMU run used no `--save-state` option.

Detailed verification context is recorded in
`docs/phase-2/INTEGRATED-READINESS.md`.
