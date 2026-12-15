# Channels

A channel is a Claude Duet channel whose instructions are one YAML file from this folder. It runs only the jobs that file lists.

## Shape

```yaml
imports:
  lib: https://raw.githubusercontent.com/<owner>/<repo>/refs/heads/main/lib.yaml
  power_name: https://raw.githubusercontent.com/<owner>/<repo>/refs/heads/main/powers/<name>/power.yaml
jobs:
  - function_name
computers:
  ComputerName: system_name
rules:
  - the three rules of lib.yaml, word for word
```

| Key | Rule |
| --- | --- |
| `imports` | `lib` and every power the jobs use. Each url points to the file on the `main` branch of this repo, `refs/heads/main`. |
| `jobs` | A function name, which runs that function alone, or a map of one job name to its list of steps. |
| `computers` | Only when a job has a `where: computer` step. Each name you use for a computer, with the name its operating system reports. |
| `rules` | Copied from `lib.yaml`, word for word. |

## Create a channel

1. Ask Claude in your Duet main chat to create a channel with the name you want.
2. Write `channels/<name>.yaml` with the shape above. The powers it imports must already be on `main`.
3. For a computer job, set up Remote Control on each computer, and get its system name: `scutil --get ComputerName` on macOS, `hostname` on Windows, `uname -n` on Linux.
4. Keep the file under 2000 characters, with no tab, no `<` before a letter or a slash, and no `](` or `]:`. Instructions allow 2000 characters, and the instructions card refuses those characters.
5. Push it to `main`, and paste the file in the channel as its instructions, or send it to the channel and ask it to save it as its instructions.
6. Ask the channel for a job by its name. It plans, waits for your yes, runs and reports.
7. For a job whose functions list `schedule` in `start`, you can ask the channel to set a scheduled task for it at the time you want. The task only posts the plan, and nothing changes without your yes.

## After a change

A channel reads lib and its powers from `main` at every job. A push reaches it at its next job, with no change to its instructions. For a few minutes after a push, `raw.githubusercontent.com` can still serve the previous version. If an import changes between the plan and the run, the channel runs nothing and plans again.

Save the instructions again only when the channel's own file changes: its imports, jobs or computers, or its rules when the text of the rules in `lib.yaml` changes.

## Examples

- [optimize.yaml](optimize.yaml): one computer job, with two computers.
- [weekly.yaml](weekly.yaml): one cloud job, with no computer.
- [creator.yaml](creator.yaml): two cloud jobs that write a new power or a new channel for you.
