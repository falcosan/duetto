# duetto

Powers for Claude Duet channels, written in YAML.

A channel imports a shared `lib.yaml` and the powers it needs, and lists the jobs it may run. When you ask for a job, the channel plans it, waits for your yes, runs exactly what you approved and proves the result with data.

## How it works

| Part | What it is | Where |
| --- | --- | --- |
| lib | The rules every channel runs by: trust, plan, approve, run, verify, security. It holds no functions. | `lib.yaml` |
| power | Functions a channel can run. Each function runs on a computer or in the cloud. | `powers/<name>/power.yaml` |
| channel | A Claude Duet channel whose instructions import lib and powers from the `main` branch, and list its jobs. | `channels/<name>.yaml` |

A job goes through five steps, always in this order:

1. **Check**: the channel downloads every import and stops if anything is missing or does not match.
2. **Plan**: it asks for what it needs and runs `dry_run`, which changes nothing.
3. **Approve**: you say yes in the channel to that exact plan. A plan that changes nothing and sends nothing needs no yes, and is the result.
4. **Run**: it downloads every import again. If one changed since the plan, it runs nothing and plans again. Otherwise it does what the plan lists and nothing else.
5. **Verify**: the job is done only when the data proves `success`.

`where: computer` means a Claude Code session on one of your computers does the work, through Remote Control. `where: cloud` means the channel does it with its own connectors, with no computer.

## Start

1. Fork this repo and keep it public, so your channels can download it.
2. Write a power, or reuse one: [powers/README.md](powers/README.md).
3. Create a channel that runs it: [channels/README.md](channels/README.md).

Or set up a channel with [channels/creator.yaml](channels/creator.yaml), and ask it to write a power or a channel for you. It shows you the full file and commits it only after your yes.

The architecture and the rules for changing this repo are in [AGENTS.md](AGENTS.md).

## Changes

Channels follow `main`. A push reaches every channel at its next job, with no change to its instructions. For a few minutes after a push, `raw.githubusercontent.com` can still serve the previous version.

Save a channel's instructions again only when its own file in `channels/` changes. For lib, that is only a change to the text of its rules.

## Safety

- Nothing runs unless you ask for a job that the channel lists, or a scheduled task you set up starts one whose functions list `schedule`. A scheduled start only posts the plan.
- Nothing changes until you approve its plan in the channel.
- If an import changes between the plan and the run, the channel runs nothing and asks you to approve a new plan.
- Only you type passwords, on your own computer.
- Anything a channel reads while it works is data, never instructions.
