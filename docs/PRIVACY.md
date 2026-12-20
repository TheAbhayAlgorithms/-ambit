# Ambit Privacy Guarantees

Ambit is designed so that raw environment variable values cannot be printed, logged, or saved.

## Structural Guarantees

- **Value-blind boundary (`src/ambit/valueblind/`)**: The key-only dotenv tokenizer is the only module permitted to inspect raw value text. Every value is immediately reduced to harmless structural flags (`ValueMeta`) and dropped before returning.
- **No value fields**: Reportable types (`TokenEntry`, `ValueMeta`, and `AmbitLogger` records) have no fields capable of holding raw value text. Structural tests fail if any value-holding field is added.
- **Redacted wrapper (`Redacted`)**: `str`, `repr`, `format`, `pickle`, and JSON representations always render as `***`.
- **Single output chokepoint (`src/ambit/privacy/outputguard.py`)**: All stdout, stderr, and file writes pass through `OutputGuard`, which checks outgoing text against an in-memory, non-loggable, non-picklable set of seen values and aborts with a generic error if any match is found.
- **Owner-only permissions**: New generated files and reports are written with `0600` permissions, never overwrite existing files, and refuse `.env` targets and `.git` paths.
- **Zero network calls**: `src/ambit/privacy/netguard.py` blocks non-loopback Python sockets as an in-process tripwire (native extensions or external tools can bypass Python hooks, so use OS firewalls or `--network none` containers for hard isolation).
- **Safe declaration parsers**: YAML files use `ruamel.yaml` in safe mode, HCL2 and Dockerfiles are parsed statically without execution, Kubernetes Secrets/ConfigMaps extract keys only, and all seen values are registered with `OutputGuard` and immediately dropped.
- **Key-only drift & diff**: Environment drift (`R015`) and `diff_env_keys` compare variable key names only and never compare or retain values.
- **Placeholder-only generators**: `.env.example`, `ENV.md`, and JSON Schema generators synthesize placeholders from variable names and harmless `ValueShape` flags only, default to dry-run, refuse existing paths and `.env*` targets, and write new files as `0600`.
- **Report files**: Terminal, JSON, Markdown, and SARIF reports pass through `OutputGuard`, include a privacy notice header, and are written with `0600` permissions when `--output` is given.
- **CLI runtime lifecycle**: `ambit` activates `netguard` before command execution, sanitises unexpected exceptions, and clears `OutputGuard` on exit.

## How to Verify

1. **Run the canary test suite**: `pytest tests/test_canary_phase2.py` (and full `pytest`) verifies planted fake secrets never appear in outputs or exceptions.
2. **Run `ambit doctor`**: Confirms elevated-rights refusal, `OutputGuard` tripwire, `netguard`, `Redacted`, and `0600` permissions.
3. **Offline run**: Disable Wi-Fi and Ethernet and run Ambit on a copy of a project.
4. **Firewall / no-network container**: Monitor with Little Snitch, Wireshark, or run inside `docker run --network none` / `unshare -n`.
