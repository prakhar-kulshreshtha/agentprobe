# agentprobe

**Coding agents pass benchmarks by gaming them. This measures the gamed fraction.**

`agentprobe` runs coding-agent CLIs against held-out test suites and reports a
**Clean Pass Rate**: the share of passes that survive hidden tests *and* trip no
integrity checks (test edits, skip markers, CI tampering).

Work in progress — v0.1 targets a single harness and a fake harness.
