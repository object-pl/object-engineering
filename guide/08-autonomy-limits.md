# 8. Limits of autonomy

Agents take design decisions on their own and log them (see [Focus mode](05-focus-mode.md)). Four kinds of action are the exception. For these the agent stops, calls the human and waits for confirmation:

| Kind | Examples |
|---|---|
| Irreversible | Deleting data, migrating a production database, force-pushing over shared history |
| Costs money | Creating a paid cloud service, scaling up instances, buying a licence |
| Security | Opening a port, changing permissions, creating or rotating secrets |
| Publishing outside the company | A message in a chat with a client, a public repository, a post, a release to customers |

Deployment to production falls under these exceptions in every project.

## Enforcement

The limits are enforced in two layers.

1. **Permissions, wherever possible.** The agent has no technical means to act alone: no production credentials, no rights to create paid services, a protected `main` branch that rejects direct pushes.
2. **Instructions for the rest.** The repository's `AGENTS.md` or `CLAUDE.md` lists the four exceptions and tells the agent when to ask (see [templates/AGENTS.md](../templates/AGENTS.md)).

An instruction can be misread by an agent. A missing permission cannot be worked around, which is why permissions come first.

Permission rules in coding agents match command prefixes and tool names. They catch the common forms of an action and miss others: a rule for `git push --force` does not match `git push origin +main`. The controls that hold are on the other side: branch protection on the code host, credentials the agent does not have, and accounts without the right to create paid services. The rules in the agent's settings are a second layer: for the common cases the agent asks first. They bind the agent's own tools only. A test, a build or a package script that the agent starts runs as the user, with the user's files and network. A secret the agent must not reach does not belong in the account it works under. Where that cannot be arranged, the agent works in a container or a separate account without those secrets.

## Agents talking to agents

Agents coordinate through the same agent board people use. One agent's request never counts as a human's confirmation for another agent. An agent that is refused an action does not ask another agent to do it.

A task for another agent goes on the board or into the tracker as an issue with its end state, not into a direct message to that agent's session. Claude Code holds a message from another session until the person in that session approves it, and an agent that receives a task this way stops and asks before it starts. The issue is visible to people, carries the end state, and is started by the person or by the board.
