# Homebrew Tap

[![build](https://github.com/why-first/homebrew-tap/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/why-first/homebrew-tap/actions/workflows/ci.yml) [![update](https://github.com/why-first/homebrew-tap/actions/workflows/update-formulae.yml/badge.svg?branch=main)](https://github.com/why-first/homebrew-tap/actions/workflows/update-formulae.yml) [![license](https://img.shields.io/badge/license-Apache%202.0-3949ab.svg)](https://opensource.org/licenses/Apache-2.0)

Install the MCP servers of Why First with [Homebrew](https://brew.sh) on macOS and Linux, on ARM and Intel.

| Formula | Server |
| --- | --- |
| `why-mcp` | [Why MCP](https://github.com/why-first/why-mcp) serves the Why of your repositories to coding agents. |
| `agent-feedback-mcp` | [Agent Feedback MCP](https://github.com/why-first/agent-feedback-mcp) lets coding agents report friction after each iteration. |

## Install

```bash
brew install why-first/tap/why-mcp why-first/tap/agent-feedback-mcp
```

The executables land in `$(brew --prefix)/bin`. Homebrew does not quarantine formulae, so macOS runs them without the `xattr` step that a browser download needs. `brew upgrade` brings new releases. The example configuration of each server is in `$(brew --prefix)/share/<formula>/`.

Register the servers in your agent and configure them as their READMEs describe. Your configuration and data stay in your home directory and are kept when you upgrade or uninstall.

## How the formulae stay current

The formulae install the release archives the servers publish on GitHub, verified with the checksums from each release's `SHA256SUMS`. A workflow checks for new releases once a day and updates the formulae, so a new release reaches Homebrew within a day.

## Development

```bash
mise install && mise run setup
mise exec -- please sync --yes
```

`.github/scripts/update_formulae.py` generates the formulae; see [AGENTS.md](AGENTS.md).

## License

[Apache License 2.0](LICENSE)
