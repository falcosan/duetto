# Channels

A channel is a Claude Duet channel whose instructions are one YAML file from this folder. It runs only the jobs that file lists.

## Shape

```yaml
imports:
  lib: https://raw.githubusercontent.com/<owner>/<repo>/<sha>/lib.yaml
  power_name: https://raw.githubusercontent.com/<owner>/<repo>/<sha>/powers/<name>/power.yaml
jobs:
  - function_name
computers:
  ComputerName: system_name
rules:
  - the three rules of lib.yaml, word for word
```

| Key | Rule |
| --- | --- |
| `imports` | `lib` and every power the jobs use. Each url points to a full commit sha of this repo. |
| `jobs` | A function name, which runs that function alone, or a map of one job name to its list of steps. |
| `computers` | Only when a job has a `where: computer` step. Each name you use for a computer, with the name its operating system reports. |
| `rules` | Copied from `lib.yaml`, word for word. |

## Create a channel

1. Ask Claude in your Duet main chat to create a channel with the name you want.
2. Write `channels/<name>.yaml` with the shape above. Use the sha of a commit that already holds the powers.
3. For a computer job, set up Remote Control on each computer, and get its system name: `scutil --get ComputerName` on macOS, `hostname` on Windows, `uname -n` on Linux.
4. Keep the file under 2000 characters, with no tab, no `<` before a letter or a slash, and no `](` or `]:`. Instructions allow 2000 characters, and the instructions card refuses those characters.
5. Commit, and paste the file in the channel as its instructions, or send it to the channel and ask it to save it as its instructions.
6. Ask the channel for a job by its name. It plans, waits for your yes, runs and reports.

## Examples

- [optimize.yaml](optimize.yaml): one computer job, with two computers.
- [weekly.yaml](weekly.yaml): one cloud job, with no computer.
