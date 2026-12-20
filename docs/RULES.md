# Ambit Audit Rules (`R001`–`R018`)

| Rule | Severity | Title | Description |
| --- | --- | --- | --- |
| `R001` | `error`/`warning` | Used but not declared | Variable read in code without a matching declaration. |
| `R002` | `warning` | Declared but unused | Variable declared in config/dotenv but never used in code. |
| `R003` | `info` | Undocumented variable | Declared in `.env` but missing from `.env.example` or docs. |
| `R004` | `warning` | Missing from `.env` | Listed in `.env.example` but missing from `.env`. |
| `R005` | `warning` | Duplicate key | Variable declared more than once in the same file. |
| `R006` | `info` | Naming convention | Variable name does not follow `UPPER_SNAKE_CASE`. |
| `R007` | `warning` | Near-miss typo | Undeclared variable closely resembles a declared name. |
| `R008` | `critical` | Client-exposed secret | Secret-looking name with `NEXT_PUBLIC_`, `VITE_`, `REACT_APP_`, etc. |
| `R009` | `critical` | Env file tracked by git | Real `.env` file present in git index (`git ls-files`). |
| `R010` | `error` | Env file not gitignored | Real `.env` file not matched by `.gitignore`. |
| `R011` | `error` | Real-looking example value | Example file entry has a `TOKEN_LIKE` value shape (value never shown). |
| `R012` | `error` | Hard-coded secret default | Secret-looking variable supplies a default in code (value never shown). |
| `R013` | `warning` | Environment dump | Code serializes or prints the entire environment mapping. |
| `R014` | `error` | Empty required value | Required variable has an empty value in `.env`. |
| `R015` | `warning` | Environment drift | Key-name mismatch across `.env.*` files (keys only). |
| `R016` | `error` | Dockerfile secret baking | `ENV` or `ARG` instruction declares a secret-looking variable. |
| `R017` | `warning` | Undeclared infra reference | CI, Compose, or Kubernetes references an undeclared variable. |
| `R018` | `info` | Deprecated annotation | Variable annotated as deprecated or expired in comments. |
