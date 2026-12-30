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

## Reporting a security problem

- **In an upstream project**: report it to that project's maintainers following its security policy. Do not file a public issue for a vulnerability.
- **In this repository's tooling or workflows**: use GitHub's private vulnerability reporting (**Security → Report a vulnerability**) or contact the maintainers privately. Please include steps to reproduce and the impact you expect.
- **In a community interaction**: see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Data in this repository

`data/contributions.json` and `data/volunteers.json` only contain public GitHub logins, public links, and optional self-written profiles. You can ask for your own entry to be corrected or removed at any time by opening an issue or contacting the maintainers.
