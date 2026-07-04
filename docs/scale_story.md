# Scale story

The hackathon demo uses a small trading-system repo, but the same workflow scales to much larger enterprise systems.

## Larger codebases

For a real C++/Python/q/Java trading stack, we would replace the demo scanner with:

- AST indexing via tree-sitter,
- symbol graph / call graph extraction,
- code embeddings over functions, comments, configs, and test files,
- incremental indexing from CI events,
- dependency graph linking code, configs, data schemas, and runtime services.

## Safer patching

Real deployment would never write to production directly. It would:

- create a branch,
- apply changes only inside approved file scope,
- open a PR,
- run selected tests,
- require human review from quant dev + risk owner,
- record audit evidence.

## Reliability

The system should recover from messy or ambiguous tickets by asking for clarification, showing confidence levels, and allowing the user to remove files from scope.

## Enterprise controls

- role-based access to repos,
- branch protection,
- test evidence,
- audit logs,
- integration with Jira/GitHub/GitLab/CI,
- policy-based restrictions on code paths the agent can modify.
