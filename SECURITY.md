# Security Policy

## Threat Model & Controls

| Risk | Mitigation |
| --- | --- |
| Secret value printed or logged | Key-only tokenizer drops raw values; `OutputGuard` tripwire blocks any seen value; `Redacted` renders as `***`. |
| Value leaked in exceptions | `sanitise_exception` scrubs tracked secrets and non-debug paths before display. |
| Overwriting `.env` or `.git` files | `validate_safe_output_path` refuses existing paths, `.env*` targets (except `.env.example`), and `.git` paths; writes use `O_CREAT | O_EXCL` and `0600`. |
| Running with elevated privileges | `refuse_elevated_rights` blocks execution as root or administrator. |
| Accidental outbound network calls | `netguard` blocks non-loopback Python sockets; use `--network none` or OS firewalls for hard isolation. |
| Unsafe deserialization or code execution | `pickle` is never used for untrusted data and `OutputGuard` refuses pickling. |

## Verification

Run the automated checks and doctor command:

```bash
ruff check .
mypy
pytest
python -m ambit doctor
```

See [docs/PRIVACY.md](docs/PRIVACY.md) for offline and container verification steps.
