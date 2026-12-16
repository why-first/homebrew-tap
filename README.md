# Why First Homebrew Tap

[![build](https://github.com/why-first/homebrew-tap/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/why-first/homebrew-tap/actions/workflows/ci.yml) [![license](https://img.shields.io/badge/license-Apache%202.0-3949ab.svg)](https://opensource.org/licenses/Apache-2.0)

Homebrew formulae for the MCP servers of Why First, on macOS and Linux.

Trust the tap once, so that `brew upgrade` keeps the servers current:

```bash
brew trust why-first/tap
```

## Why MCP

Serves the Why of your repositories to coding agents. See [why-mcp](https://github.com/why-first/why-mcp) for configuration and registration.

```bash
brew install why-first/tap/why-mcp
```

## Agent Feedback MCP

Lets coding agents report friction after each iteration. See [agent-feedback-mcp](https://github.com/why-first/agent-feedback-mcp) for configuration and registration.

```bash
brew install why-first/tap/agent-feedback-mcp
```
