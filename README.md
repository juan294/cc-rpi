# cc-rpi

A Research, Plan, Implement, and Validate blueprint for Claude Code and Codex.

[![CI](https://github.com/juan294/cc-rpi/actions/workflows/validate.yml/badge.svg)](https://github.com/juan294/cc-rpi/actions/workflows/validate.yml)
[![Version: v3.0.1](https://img.shields.io/badge/Version-v3.0.1-orange.svg)](https://github.com/juan294/cc-rpi/releases/tag/v3.0.1)
[![MIT license](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

Give coding agents a repeatable way to understand a repository, agree on changes, and verify the result. One shared workflow source supplies native skills and project rules for both clients.

<a href="https://chapa.thecreativetoken.com/u/juan294"><img src="https://chapa.thecreativetoken.com/u/juan294/badge.svg" alt="Juan González’s Chapa impact badge" width="100%" /></a>

## Get started

You need Git, Python 3.11 or newer, and Claude Code or Codex. The version badge can refer to a release in preparation. After cloning, compare `version` in [the distribution manifest](templates/distribution.json) with the [tested versions](docs/compatibility.md).

```sh
git clone https://github.com/juan294/cc-rpi.git
cd cc-rpi
bash scripts/install.sh --check
```

Follow the [installation guide](GUIDE.md#installation) to choose a direct or plugin install. Use `rpi-bootstrap` for a new project or `rpi-adopt` for an existing project. Review the plan before applying it.

## Documentation

- [Workflow guide](GUIDE.md), [audit and repair evidence](GUIDE.md#implementation-and-audit-discipline), [examples](examples/README.md) and [3.0 migration notes](docs/migrations/v3.md)
- [Client compatibility](docs/compatibility.md) and [migration from v1](docs/migrations/v2.md)
- [Methodology](methodology/README.md), [contributing](CONTRIBUTING.md), and [changelog](CHANGELOG.md)
- [GitHub Discussions](https://github.com/juan294/cc-rpi/discussions) for questions and ideas

## License

[MIT](LICENSE). The RPI method builds on [HumanLayer’s ACE-FCA work](https://humanlayer.dev/).
