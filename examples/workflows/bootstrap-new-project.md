# Start an API in an empty repository

Install the [user-scoped lifecycle skills](../../GUIDE.md#installation) for the selected client. These examples use Claude's direct route. In a repository with existing owner instructions or native settings, start with `/rpi-adopt` and preserve them.

```sh
mkdir my-api
cd my-api
git init
claude
```

## Check the proposed setup

```text
You: /rpi-bootstrap Set up a local TypeScript API with a test runner. Show me the proposed files first.
Agent: The repository is empty. The plan selects the project workflows and testing guidance. The configuration changes and their capabilities are listed separately. It schedules no work.
You: Apply the reviewed plan for this local repository. Leave user settings alone.
Agent: The installed project paths match the receipt. I opened the installed research reference and checked the selected workflow in a fresh session.
```

A changed destination invalidates the plan. Inspect the new files, preserve owner changes and reconcile before applying a replacement. A second registration of the same skill needs a route decision.

## Build one usable slice

```text
You: /rpi-plan Create and list tasks. Keep them in memory. Document what happens after a restart.
Agent: One inline phase covers creating a task, listing the same ID and name, rejecting a blank name without changing the list, and starting again with an empty list.
You: /rpi-implement docs/plans/2026-02-22-tasks.md
Agent: The list test first returned no tasks after creation. Both handlers now use one store per application instance. An independent reviewer checked that two app instances cannot see each other's lists. I removed the unused storage adapter and ran the local gate.
You: /rpi-validate docs/plans/2026-02-22-tasks.md
Agent: Returning the first instance's store from the second failed the isolation assertion. Restoring instance ownership passed. Restarting loses tasks as agreed.
You: /rpi-describe-pr
Agent: Saved a local draft that calls out the lifetime of the data and the restart check.
```

A request to keep tasks across restarts would change the storage decision. Ask about retention and deletion before choosing a database.
