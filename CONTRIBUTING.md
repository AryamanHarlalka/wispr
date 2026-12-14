# Contributing to Wispr

Thanks for taking the time to help.

## Before you start

- For a bug, open an issue with the steps to reproduce it, what you expected and what happened.
- For a new feature, open an issue first so we can agree on the approach before you write code.
- For a security problem, do not open an issue. Follow [SECURITY.md](SECURITY.md).

## Making a change

1. Fork the repository and create a branch from `main`.
2. Follow the setup in the README's Quick start.
3. Keep the change focused on one thing.
4. Run the checks listed below and make sure they pass.
5. Open a pull request and fill in the template.

## Checks

```bash
python3 -m unittest discover -s tests
```

## Ground rules

- Never commit secrets, `.env` files, recordings or personal data. Use `.env.example` for new settings.
- Write commit messages in the imperative: "Add export button", not "Added export button".
- Be kind. This project follows the [Code of Conduct](CODE_OF_CONDUCT.md).

By contributing, you agree that your contributions are licensed under the project's license.
