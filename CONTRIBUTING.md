# Contribution workflow

Keep main stable. Start work from develop, open a pull request into develop, test and review, then promote develop to main for releases. Use short-lived branches and delete them after merging.

| Prefix | Example |
|---|---|
| feature/ | feature/docker-compose |
| fix/ | fix/prediction-validation |
| hotfix/ | hotfix/authentication (from main; merge back into develop) |
| refactor/ | refactor/training-pipeline |
| docs/ | docs/setup-guide |
| release/ | release/v0.1.0 |

Use Conventional Commits: feat(api): add batch prediction; fix(auth): handle expired token; docs: update setup; refactor(ml): extract features; test: add inference checks; chore: update dependencies.

Before merging: run tests, verify notebook changes, check for secrets and generated data, document limitations. Never commit .env, model binaries or datasets. Do not rewrite shared history.
