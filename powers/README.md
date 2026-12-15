# Powers

A power is a file of functions that a channel can run. Each power lives in its own folder: `powers/<name>/power.yaml`.

## Shape

```yaml
schema: call/v14

functions:
  function_name:
    where: computer
    start: [user]
    params:
      param_name:
        type: list[item]
        ask: what to read to get the options
    dry_run: |
      What to read. What plan to state. It changes nothing.
    run: |
      Limits first. Then what to do, in plain words, with no numbered steps.
    success: one statement that data proves true or false
    data:
      field: what it holds, read after the work
```

`schema` is always the schema of `lib.yaml`.

## Keys

| Key | Rule |
| --- | --- |
| `where` | `computer` when the work needs one of your computers. `cloud` when the channel can do it with its connectors. Prefer `cloud` when both work. |
| `start` | What may start a job with this function. `user`, a message from you in the channel, is always listed. Add `schedule` only for a `cloud` function that should also start from a scheduled task you set up in the channel. A scheduled start only plans: nothing changes without your yes. |
| `params` | Every param has `type` and `ask`. `type` is `item` or `list[item]`. `ask` lists the options or says what to read to get them. When you write the value in your own words, such as a name or a description, `ask` is a map of `text` to the question. There are no defaults. |
| `dry_run` | Reads and plans, and changes nothing. The plan lists every change, and any text to send or publish in full. |
| `run` | Limits first, such as what it must never touch. Then the work. It does only what the approved plan lists. |
| `success` | One statement that `data` alone can prove. |
| `data` | Every field `success` needs, read after the work, never assumed. |

## Write a power

1. Create `powers/<name>/power.yaml` with the shape above.
2. Give each function a name that no other power uses.
3. On a computer, say what to do when the operating system is not the one the function needs.
4. Push to `main`. Every channel that imports the power runs the new version at its next job, with no change to its instructions. For a few minutes after a push, `raw.githubusercontent.com` can still serve the previous version. To run it in a channel that does not import it yet, add it to that channel's imports and jobs, as [channels/README.md](../channels/README.md) says.

## Examples

- [optimize](optimize/power.yaml): `where: computer`. Cleans the apps that run in the background on macOS, keeping the ones you choose.
- [weekly](weekly/power.yaml): `where: cloud`. Drafts the weekly status update of your Linear projects and publishes only what you approve.
- [creator](creator/power.yaml): `where: cloud`. Writes a new power or a new channel in this repo, shows you the full file, and commits it only after your yes. For a channel it also creates the Claude Duet channel and sends it the file for its instructions card.
