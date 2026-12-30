# Security and Privacy

## What not to post

Everything in this repository and its issues is **public**. Never post:

- API keys, access tokens, passwords, private SSH keys, cookies, or `.env` contents
- Company-internal code, unreleased designs, customer data, or private chat logs
- Personal information belonging to other people (addresses, phone numbers, ID numbers, private emails)
- Screenshots that expose any of the above

If you need to share a reproduction, scrub secrets and personal data first. Prefer a minimal reproduction over a full log dump.

## If you accidentally published a secret

1. **Revoke or rotate the secret immediately.** Removing the post is not enough — assume it was copied.
2. Delete or edit the post where possible.
3. If it was posted in this repository, contact the maintainers privately (see below) so we can remove or hide the content promptly.

## Secret scanning and placeholders

This repository runs [Gitleaks](https://github.com/gitleaks/gitleaks) locally and in CI, and GitHub secret scanning with push protection is enabled on the repository.

- **Use explicit placeholders, never key-shaped literals.** Write `YOUR_GOOGLE_API_KEY`, `YOUR_GITHUB_TOKEN`, `YOUR_OPENAI_API_KEY`, `YOUR_AWS_ACCESS_KEY`, etc. in docs, logs, examples and test data.
- **Build test fixtures at runtime.** If a test needs a credential-shaped value, assemble it from placeholder text at run time (see `test/engine.test.js` in the devrescue contribution for an example) instead of committing a literal that looks like a real key.
- **Before committing**: install the hook once with either
  `pip install pre-commit && pre-commit install` (uses `.pre-commit-config.yaml`) or
  `git config core.hooksPath .githooks` (uses `.githooks/pre-commit`, which requires `gitleaks` on `PATH`).
  The hook scans staged changes and blocks commits containing secrets.
- **CI**: `.github/workflows/gitleaks.yml` scans both the full git history and the working tree on every push to `main`, every pull request, and on demand.
- **If a scanner alert appears**: confirm whether the value is a real credential. If real, revoke/rotate it immediately, remove it from the repository, and tell the maintainers privately. If it is synthetic test data, replace it with a placeholder in the current tree, check whether older commits still contain it, and ask the repository owner to resolve the GitHub alert. Do not rewrite git history or force-push without owner approval.

## Reporting a security problem

- **In an upstream project**: report it to that project's maintainers following its security policy. Do not file a public issue for a vulnerability.
- **In this repository's tooling or workflows**: use GitHub's private vulnerability reporting (**Security → Report a vulnerability**) or contact the maintainers privately. Please include steps to reproduce and the impact you expect.
- **In a community interaction**: see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Data in this repository

`data/contributions.json` and `data/volunteers.json` only contain public GitHub logins, public links, and optional self-written profiles. You can ask for your own entry to be corrected or removed at any time by opening an issue or contacting the maintainers.
