# Observability Notes

## What tool was called first?
`get_ticket` — it runs immediately after the ticket ID trigger to fetch ticket context before any other work begins.

## What step took the longest?
The `e2e_test_generator` subagent invocation took the longest. It reads the ticket, generates ≥ 5 test cases, and writes the spec file in one delegation — this single step accounts for the majority of wall-clock time.

## One thing I'd optimize
The `term_verifier` subagent re-reads the full test file on every invocation. Passing the test file contents directly in the subagent prompt (instead of having it read the file itself) would save one tool call and reduce latency.
