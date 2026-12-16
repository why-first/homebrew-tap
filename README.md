# Why First Homebrew Tap

[![build](https://github.com/why-first/homebrew-tap/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/why-first/homebrew-tap/actions/workflows/ci.yml) [![license](https://img.shields.io/badge/license-Apache%202.0-3949ab.svg)](LICENSE)

Homebrew formulae for the MCP servers of Why First, on macOS and Linux, ARM and Intel.

## Install

[Why MCP](https://github.com/why-first/why-mcp) serves the Why of your repositories to coding agents:

```bash
brew install why-first/tap/why-mcp
```

[Agent Feedback MCP](https://github.com/why-first/agent-feedback-mcp) lets coding agents report friction after each iteration:

```bash
brew install why-first/tap/agent-feedback-mcp
```

The first install asks you to trust the formula, because it comes from a tap outside Homebrew. `brew upgrade` then brings new releases, usually within a day. To configure a server and register it with your agent, continue with its install guide: [Why MCP](https://github.com/why-first/why-mcp#install), [Agent Feedback MCP](https://github.com/why-first/agent-feedback-mcp#install).

Each formula also installs the server's review skill. It sits in `$(brew --prefix)/share/<server>/skills`, to copy or link into your agent's skills folder.

In a `Brewfile`:

```ruby
tap "why-first/tap"
brew "why-first/tap/why-mcp", trusted: true
brew "why-first/tap/agent-feedback-mcp", trusted: true
```

## Problems

Report a problem with a server in its repository, and a problem with installing it [here](https://github.com/why-first/homebrew-tap/issues).
