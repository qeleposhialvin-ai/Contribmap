# ContribMap

### Make every repository easier to contribute to.

ContribMap is an open-source Python command-line tool designed to help maintainers understand how approachable their repositories are for new contributors.

## The problem

A repository can contain valuable software but still be difficult for newcomers to approach. Important information may be missing, setup instructions may be unclear, or contribution guidelines may be difficult to find.

These obstacles can discourage people from making their first contribution.

## The solution

ContribMap inspects repository documentation and selected GitHub project files, then reports practical signals related to contributor readiness.

Its purpose is to help maintainers identify documentation and onboarding improvements. It is not a code-quality or security certification tool.

## Current capabilities

The current implementation includes checks related to:

- README and introductory documentation.
- Setup and usage guidance.
- CONTRIBUTING documentation.
- Code of Conduct.
- Security policy documentation.
- License files.
- GitHub Actions workflows.
- GitHub issue templates.
- Relative links in Markdown files.

Reports can be rendered in Markdown and JSON.

## Design principles

- Local repository inspection.
- Read-only auditing.
- Clear and useful reporting.
- Transparent limitations.
- Automated tests.

## Project direction

ContribMap aims to evolve into an evidence-based Contributor Readiness Audit.

Future findings should explain:
- What was detected.
- Where it was detected.
- Why it matters to contributors.
- What could be improved.
- How to verify the improvement.

These are development goals, not claims that every feature is already implemented.

## Repository

https://github.com/qeleposhialvin-ai/contribmap
