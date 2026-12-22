# Built-in Rules

Run `dotenv-doctor rules` at any time to see the live list from your installed version.

## Lint Rules

| Rule ID | Severity | Default | Description |
| --- | --- | --- | --- |
| `invalid-line` | `error` | enabled | Line is not blank, a `#` comment, or a valid `KEY=VALUE` assignment. |
| `unclosed-quote` | `error` | enabled | Quoted value is missing its matching closing quote. |
| `trailing-junk-after-quote` | `error` | enabled | Unexpected characters appear after a quoted value's closing quote. |
| `invalid-key` | `error` | enabled | Key does not match `^[A-Za-z_][A-Za-z0-9_]*$`. |
| `duplicate-key` | `error` | enabled | Same key is defined more than once in the same file. |
| `secret-in-example` | `error` | enabled | Likely real credential found in a `.env.example`, `.env.sample`, `.env.template`, or `.env.dist` file. |
| `whitespace-around-equals` | `warning` | enabled | Whitespace immediately before or after `=`. |
| `trailing-whitespace` | `warning` | enabled | Unquoted value ends with trailing spaces or tabs. |
| `unquoted-space` | `warning` | enabled | Unquoted value contains whitespace, which breaks shell `source` loading. |
| `empty-value` | `warning` | enabled | Key is assigned an empty value (ignored on example/template files). |
| `lowercase-key` | `info` | enabled | Key contains lowercase characters instead of `UPPER_SNAKE_CASE`. |
| `unsorted-keys` | `info` | opt-in | Keys are not sorted alphabetically. Enable via `--enable unsorted-keys`. |
| `port-out-of-range` | `warning` | opt-in | Require `PORT` and `*_PORT` to be decimal integers from 1 to 65535. Empty values and placeholders such as `<CHANGE_ME>` are skipped. Enable with `--enable port-out-of-range`. |

## Diff Findings

Emitted by `dotenv-doctor diff <target> <example>`:

| Rule ID | Severity | Description |
| --- | --- | --- |
| `missing-key` | `error` | Key exists in the reference example file but is missing from the target `.env`. |
| `empty-required-key` | `warning` | Key exists in the target `.env` but has an empty value. |
| `extra-key` | `info` | Key exists in the target `.env` but is not documented in the example file. |
