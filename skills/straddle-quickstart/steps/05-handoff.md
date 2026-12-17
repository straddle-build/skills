# Hand off the example

```text
STRADDLE_PROGRESS {"skill":"straddle-quickstart","step":"05-handoff"}
```

- **Needs:** the current result or the reason the run stopped.
- **Tools:** Read and write only `straddle-quickstart.md` in the confirmed example folder. No remote requests.
- **Next:** stop. The developer can request a change later.

If step 1 stopped the run, leave the folder unchanged. Give the blocker and next action in chat, print a `blocked` handoff with the reason instead of a file path, and stop.

Write `straddle-quickstart.md` in the example folder, never in the starting project. Use this header exactly, replacing the choices and placeholders with the actual values:

```markdown
# Straddle quickstart

Status: ready | partial (<reason>) | blocked (<reason>)
Idea: <one line, the developer's words, no personal data>
Who gets paid: <the developer's business | merchants on the developer's platform | both | a named payee, such as a contractor>
App: <start command>, <local URL>
Target: Straddle Sandbox
```

Use `ready` when the local app runs and the developer can try the flow. A payment isn't required. Use `partial` when part of the example works but a required action is unavailable. Use `blocked` when the developer can't start. Give the reason and the next action. For unknown values in an unfinished run, say what isn't known rather than guessing.

Below the header, name the source files, first action, and how to restart. Record what happened in the app, what Straddle actually recorded, and what's pending or failed. Preserve `## Changes` and append any edit and retry result from step 6. Omit credentials, payment tokens, personal data, and raw payloads.

If the folder is unsafe, the developer declined local changes, or writing failed, write nothing elsewhere. Give the reason in chat and report `blocked` without claiming a file exists.

Summarize where to start and what remains. Say the example is for Sandbox and isn't production-ready. Integration is a separate task in the developer's application. Print one `STRADDLE_HANDOFF` with the matching status word and stop. For example:

```text
STRADDLE_HANDOFF {"skill":"straddle-quickstart","status":"ready","report":"straddle-quickstart.md"}
```
