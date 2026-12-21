# Security Policy

## Intended Defensive Scope

**BeliefVeil** and all synthetic benchmark suites in this repository (`benchmarks/`, `human_eval/`) are released strictly for **defensive privacy research, confidentiality middleware auditing, and evaluation methodology**.

- All constructed benchmark documents, organizations, credentials, IP ranges, and identifiers are **100% fictional and synthetic** with zero real personal or corporate data.
- BeliefVeil is a probabilistic defense-in-depth layer for multi-turn conversational confidentiality and should **not** be deployed as a standalone security boundary without deterministic access control, least-privilege workspace isolation, and human oversight.

## Credential Hygiene

- Never commit `.env` files, provider API keys, or private gateway URLs.
- All offline tests, numerical theorem checks, human-evaluation verifiers, and figure reproduction scripts run with **zero API keys**.

## Reporting Security Issues

If you discover a security bug or bypass in the BeliefVeil middleware implementation (`beliefveil/`), please report it privately via **GitHub Security Advisories** on [`Butyl-Sulfone/BeliefVeil-Code`](https://github.com/Butyl-Sulfone/BeliefVeil-Code/security/advisories/new) rather than opening a public issue.
