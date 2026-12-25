# ContribMap

**Make open-source projects easier to join.**

ContribMap is a small, privacy-first command-line tool that checks whether an open-source repository gives new contributors the information they need to get started.

It scans a local repository and produces a practical report covering:

- Project overview and basic usage information in `README.md`
- Contribution instructions
- Code of Conduct and security reporting guidance
- License presence
- Continuous-integration workflow presence
- Issue templates
- Broken relative links in Markdown files

ContribMap is deliberately **read-only**, uses only the Python standard library, and does not upload repository contents or send telemetry.

## Status

Early prototype (0.1.0). The checks are intentionally simple and transparent. A report is guidance, not a certification or a judgment of project quality.

## Requirements

- Python 3.10 or newer

## Install locally

```bash
git clone https://github.com/qeleposhialvin-ai/Contribmap.git
cd contribmap
python -m pip install -e .
```

## Run

```bash
contribmap .
```

Write a Markdown report:

```bash
contribmap . --format markdown --output contribmap-report.md
```

Write JSON:

```bash
contribmap . --format json --output contribmap-report.json
```

Exit with a non-zero status if any high-priority issue is found:

```bash
contribmap . --fail-on high
```

## What it checks

| Area | Check | Priority when missing |
|---|---|---|
| Project introduction | README exists and has a meaningful heading/description | High |
| Getting started | README appears to explain installation or setup | Medium |
| Usage | README appears to explain how to use the project | Medium |
| Contributions | CONTRIBUTING guide exists | High |
| Community standards | Code of Conduct exists | Medium |
| Security | SECURITY policy exists | Medium |
| Licensing | A license file exists | High |
| Automation | A GitHub Actions workflow exists | Low |
| Issue intake | Issue templates or a config file exist | Low |
| Documentation quality | Relative Markdown links resolve | Medium |

The tool does not decide whether a license is legally appropriate, whether CI is comprehensive, or whether contribution instructions are good. It only detects basic signals and reports exactly what it found.

## Privacy and safety

- No network requests.
- No telemetry.
- No file modifications.
- Symlinks are not followed when scanning Markdown files.
- The report may include local relative file paths; review it before publishing.

## Development

```bash
python -m pip install -e ".[dev]"
```

The project currently has no runtime dependencies. Run tests with:

```bash
python -m unittest discover -s tests -v
```

## Roadmap

- [ ] Add GitHub Action so maintainers can run checks on pull requests
- [ ] Add configurable rules and severity levels
- [ ] Improve Markdown link parsing and add anchor checks
- [ ] Add support for common package manifests
- [ ] Add multilingual guidance
- [ ] Publish reproducible example reports
- [ ] Invite maintainers to review the checks before calling the tool stable

## Contributing

Issues and pull requests are welcome. Please include:
1. The repository structure that exposed the problem.
2. The expected result.
3. The actual result.
4. A test when adding or changing a check.

Please do not submit private code or confidential repository contents in an issue.

## License

MIT. See [LICENSE](LICENSE).

## Project documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [Development Roadmap](docs/ROADMAP.md)
- [First Audit Example](docs/examples/first-audit.md)
- [Demonstration Guide](docs/DEMO.md)
