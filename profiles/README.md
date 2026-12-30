# Volunteer profiles

Every volunteer may keep a self-written profile here. It is optional — the structured data in [`data/volunteers.json`](../data/volunteers.json) (skills, interests, timezone) powers the [dashboard](../docs/index.html) and the [Hall of Fame](../HALL_OF_FAME.md).

## How to add yours

1. Copy [`_template.md`](_template.md) to `<your-github-login>.md` (lowercase).
2. Write a short intro, what you enjoy helping with, and one or two things you are proud of (with public links).
3. Open a PR adding the file. To also appear in the structured lists, add yourself to `data/volunteers.json` in the same PR and run `python scripts/build.py`.

Profiles are public. Keep them free of secrets, private contact details, and other people's personal information.
