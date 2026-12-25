# Contributing to Jetda Tech

Thank you for your interest in contributing to repositories maintained under **Jetda Tech (`@jetda-tech`)**.

## Engineering Principles

- **Clean L1 boundaries**: Shared kernels and UI primitives must stay business-agnostic and white-label.
- **Root-cause fixes**: Prefer minimal, verified fixes over workarounds, shims, or silent fallbacks.
- **Reproducible verification**: Every pull request should describe how the change was tested and pass all automated repository checks.

## Submitting Changes

1. Open an issue first for substantial features or architectural changes so scope and boundaries align before implementation.
2. Fork the repository, create a focused branch from `main`, and keep commits clean and atomic.
3. Include tests covering the happy path and key edge cases.
4. Ensure all CI gates (lint, static analysis, compatibility checks, and tests) pass before requesting review.

## Communication

All contributors and maintainers are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md).
