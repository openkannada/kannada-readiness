# Contributing to kannada-readiness

Thank you for helping. A wrong claim, a platform that changed, a bug or an idea for a better metric goes in [GitHub issues](https://github.com/openkannada/kannada-readiness/issues). For a wrong claim, give the platform, what you saw, and the page or device check that shows it. For a security problem, follow [SECURITY.md](SECURITY.md) instead.

## Sign off every commit (DCO)

Open Kannada uses the [Developer Certificate of Origin](https://developercertificate.org/) (DCO), not a contributor license agreement. Every commit needs a `Signed-off-by` line with your name and email. It certifies that you wrote the change, or otherwise have the right to submit it under this repository's licenses.

`git commit -s` adds the line from your Git settings:

```text
Signed-off-by: Your Name <you@example.com>
```

You keep the copyright in your work. It is licensed under the licenses of the files it changes, as the README's License section describes, and you join "The Open Kannada Authors".

## Making a change

[AGENTS.md](AGENTS.md) has the commands, the layout and the rules, for people and AI agents alike. Before you open a pull request, run:

```sh
uv run pytest
uv run ruff check . && uv run ruff format --check .
uvx reuse lint
```
