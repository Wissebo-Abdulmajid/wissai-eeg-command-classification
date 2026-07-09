# IoT Command Interface Blueprint

The Device/IoT Command Interface is a future plugin layer for accepted command
events. This document describes the intended architecture only. It does not
implement real device control.

## Architecture

```text
Replay or future live runtime
        |
        v
Command event source
        |
        v
Acceptance policy
  - allowed command label
  - confidence threshold
  - runtime mode
  - rejection handling
        |
        v
Device adapter interface
  - dry-run by default
  - allowlisted actions
  - safety interlock
  - manual override
        |
        v
Logs and audit events
```

## Command Event Source

The source should emit structured command events from replay-mode simulation now
and from future live BCI adapters later. Event payloads should identify the
predicted label, confidence, acceptance status, rejection reason, timestamp, and
runtime mode without exposing raw EEG rows.

## Accepted Commands Only

Device adapters should receive only accepted commands. Prediction events that
fail threshold, vocabulary, mode, or safety checks should be logged as rejected
and must not reach uncontrolled actuation code.

## Command Vocabulary

Each deployment should define a bounded command vocabulary. Example labels might
include `left`, `right`, `select`, `stop`, or `light_toggle` depending on the
simulation. Labels outside the configured vocabulary should be rejected.

## Device Adapter Interface

A future adapter should expose a narrow interface:

- `name`: stable adapter name.
- `supported_commands`: allowlisted command labels.
- `dry_run`: default enabled unless explicitly approved.
- `validate(command_event)`: checks adapter-specific safety rules.
- `execute(command_event)`: performs a bounded action or dry-run simulation.
- `stop()`: returns the adapter to a safe idle state.

## Safety Controls

- Dry-run mode should be the default.
- Commands must be allowlisted.
- A safety interlock should block execution unless the deployment explicitly
  enables the adapter.
- Manual override or stop control is required before real actuation.
- Audit logs should record accepted commands, rejected commands, adapter
  decisions, and operator overrides.
- Direct uncontrolled actuation is not allowed.

## Example Future Plugins

Smart-light simulation:

- Accepted command: `light_toggle`.
- Action: update simulated light state in memory or a test UI.
- Safety: dry-run by default, no direct external light control in public mode.

Cursor/control simulation:

- Accepted commands: `left`, `right`, `select`, `stop`.
- Action: move a simulated cursor within a bounded canvas.
- Safety: bounds checks and immediate stop command.

Accessibility switch simulation:

- Accepted commands: `select`, `stop`.
- Action: trigger a simulated switch event.
- Safety: cooldown, audit log, and manual override.

## Out Of Scope For Current Public Release

- Real IoT actuation.
- Safety-critical, medical, emergency, or assistive-device reliance.
- Live hardware streaming.
- Claims of production reliability.
