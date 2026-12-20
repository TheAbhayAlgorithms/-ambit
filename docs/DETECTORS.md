# Ambit Language Detectors

Every detector uses pinned, pre-installed `tree-sitter` grammars (zero runtime downloads), enforces file size limits and syntax-depth/time bounds, records only a `has_default` boolean flag (never default values), and falls back to `scan_literal_fallback` if a grammar is missing.

| Language | Patterns Detected |
| --- | --- |
| Python | `os.environ[]`, `os.environ.get`, `os.environ.setdefault`, `os.getenv`, `config()`, `env.*()` |
| JavaScript | `process.env.X`, `process.env[]`, destructuring, `import.meta.env`, `Deno.env.get`, `Bun.env`, `\|\|`/`??` |
| TypeScript / TSX | Same as JS plus `!`, `as`, and parenthesized type assertions |
| Go | `os.Getenv`, `os.LookupEnv`, struct tags (`env:"X"`, `envconfig:"X"`, `envDefault:`) |
| Ruby | `ENV[]`, `ENV.fetch` (with default/block), `\|\|` |
| Java | `System.getenv`, Spring `@Value("${VAR:default}")`, `orElse`/`getOrDefault` |
| Kotlin | `System.getenv`, Spring `@Value`, Elvis `?:` defaults |
| PHP | `getenv()`, `$_ENV[]`, Laravel `env()`, `??` |
| Rust | `std::env::var`, `std::env::var_os`, `env!`, `option_env!`, `unwrap_or*` |
| C# | `Environment.GetEnvironmentVariable`, `??` |
| Shell / Bash | `$VAR`, `${VAR:-default}` (filters local assignments and shell builtins) |
