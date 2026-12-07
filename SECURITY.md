# Security
Development preview, not compliance certified. Do not submit real personal data or secrets in public issues. Use private vulnerability reporting if enabled; otherwise request a private contact without sensitive details. CSV unique keys consume memory proportional to distinct values.

JSON/XML have configurable positive byte and nesting limits (2 MiB and 64 by default). JSON nesting is checked after parsing, with recursion errors rejected. XML uses Expat callbacks, rejects DTDs and declared entities and does not fetch remote resources. Keep Python and its linked Expat library patched. These controls are not a security certification or a substitute for process-level resource limits on untrusted workloads.
