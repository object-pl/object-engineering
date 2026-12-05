# Deployment: <project>

Agents read this page before any deployment work. Deployment to production waits for a human's confirmation in every project ([guide, chapter 8](https://github.com/object-pl/object-engineering/blob/main/guide/08-autonomy-limits.md)).

## Environments

| Environment | Address | Deployed by | When |
|---|---|---|---|
| <dev> | <url> | CI | <every merge to main> |
| <production> | <url> | <a human, or CI after a human's confirmation> | <on release> |

## Rollback

<How a change is rolled back in each environment, with the command or the pipeline, and how long it takes.>

## Secrets and access

<Where the secrets of each environment live and who can read them. Agents have no production credentials.>
