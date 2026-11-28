# Changelog

All notable changes to founder-pipeline.

## 0.2.0 - 2026-11-28

- Full launch stage: shipping cadence, spec template, bug triage, weekly
  metrics (as `founder launch ops`), plus founder-load audit, technical-debt
  review, security and compliance review, and growth channels with unit
  economics.
- Full scale stage: founder-bottleneck decision map, away-week simulation,
  delegation plan, codified founder knowledge, plus optional enterprise
  readiness, moat, lock-in audit and GTM engine.
- Claude Code plugin and Hermes skill packaging; agent mode (`founder next` /
  `founder prompt` / `founder submit`) runs the whole pipeline without an API
  key.
- Declarative playbook engine: every step and gate is data in
  `src/founder_pipeline/playbook.py`, evaluated by `engine.py`.
- README rewrite with banner and terminal screenshots; CI workflow;
  contributing guide.

## 0.1.0 - 2026-11-28

- Initial release: the four-stage pipeline (idea, mvp, launch, scale) with a
  pre-idea challenge, artifact gates on every stage, and a challenge before
  every advance.
- Anthropic, OpenAI-compatible and mock providers; non-interactive runs with
  `--answers-file`; `examples/demo.sh` end-to-end demo.
