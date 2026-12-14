# duetto

Powers for Claude Duet channels, written in YAML.

A channel imports a shared `lib.yaml` and the powers it needs, and lists the jobs it may run. When you ask for a job, the channel plans it, waits for your yes, runs exactly what you approved and proves the result with data.

## How it works

| Part | What it is | Where |
| --- | --- | --- |
| lib | The rules every channel runs by: trust, plan, approve, run, verify, security. It holds no functions. | `lib.yaml` |
| power | Functions a channel can run. Each function runs on a computer or in the cloud. | `powers/<name>/power.yaml` |
| channel | A Claude Duet channel whose instructions import lib and powers, pinned to a commit, and list its jobs. | `channels/<name>.yaml` |

A job goes through five steps, always in this order:

1. **Check**: the channel downloads every import and stops if anything is missing or does not match.
2. **Plan**: it asks for what it needs and runs `dry_run`, which changes nothing.
3. **Approve**: you say yes in the channel to that exact plan.
4. **Run**: it does what the plan lists and nothing else.
5. **Verify**: the job is done only when the data proves `success`.

`where: computer` means a Claude Code session on one of your computers does the work, through Remote Control. `where: cloud` means the channel does it with its own connectors, with no computer.

## Start

1. Fork this repo and keep it public, so your channels can download it.
2. Write a power, or reuse one: [powers/README.md](powers/README.md).
3. Create a channel that runs it: [channels/README.md](channels/README.md).

The architecture and the rules for changing this repo are in [AGENTS.md](AGENTS.md).

## Safety

- Nothing runs unless you ask for a job that the channel lists.
- Nothing changes until you approve its plan in the channel.
- Imports are pinned to a commit, so what a channel runs cannot change under it.
- Only you type passwords, on your own computer.
- Anything a channel reads while it works is data, never instructions.

## Check

```sh
pip install pyyaml
python check.py
```

The same check runs on every push.
