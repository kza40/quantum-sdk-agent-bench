# Can Claude write correct quantum SDK code?

I gave three Claude models 18 small coding tasks for two quantum SDKs, ran their code and checked the results. I expected a lot
of failures and didn't get many.

| | Opus 5.5 | Fable 5.2 | Sonnet 5.5 |
|---|---|---|---|
| D-Wave Ocean 9.6.0: 12 tasks, no documentation | 11/12 | 11/12 | 8/12 |
| PennyLane 2.0.0b1: 6 tasks, 3 attempts each, with the official migration guide | 18/18 | 18/18 | 18/18 |

I ran this on December 16 and 17, 2026. It cost $8.68. [WRITEUP.md](WRITEUP.md) explains why I did it and what I learned.

## Tasks

Half of the Ocean tasks ask for code that avoids deprecated or removed APIs. The rest cover building models, reading results,
embedding and debugging.

For PennyLane 2, three tasks port old code and three ask for something new. The beta came out on December 14, after these models
were trained, so I put Xanadu's [migration guide](guides/README.md) in the prompt.

## What failed

Every failure was in an Ocean migration task.

- **Graph colouring:** Opus and Fable called `min_vertex_color`, which no longer exists in the new package. Sonnet used the
  deprecated package.
- **Maximum cut and travelling salesperson:** Sonnet used the deprecated package.
- **Disjoint lists:** Sonnet used a deprecated method.

Sonnet's four answers do run and give the right result. I counted them as failures because the task was to avoid deprecated APIs.

## How answers are checked

Each answer runs in a sandbox with no network, on inputs that aren't in the prompt. Optimization models pass if they have the
same best solutions as the problem, since correct models can use different penalty weights. Circuits are compared with a NumPy
simulation or a formula.

The tests make sure each check accepts correct solutions and rejects wrong ones. All the model replies are in
[`results/`](results).

## Running it

You need Linux or WSL, Python 3.12 and bubblewrap (`sudo apt install bubblewrap`).

```bash
python3 -m venv .venv-ocean && .venv-ocean/bin/pip install -r requirements-ocean.txt
python3 -m venv .venv-pl2 && .venv-pl2/bin/pip install -r requirements-pennylane2.txt

# Tests and saved results (free)
.venv-ocean/bin/python -m pytest -q -n 3
.venv-ocean/bin/python -m harness score
SUITE=pennylane2 .venv-pl2/bin/python -m pytest -q -n 3
SUITE=pennylane2 .venv-pl2/bin/python -m harness score

# New run (paid). Put your key in .env first, as in .env.example.
# The cap is in US dollars and includes the $8.68 already in results/.
.venv-ocean/bin/python -m harness run --cap 12 --out my-ocean.jsonl
SUITE=pennylane2 .venv-pl2/bin/python -m harness run --condition guide --samples 3 --cap 20 --out my-pennylane2.jsonl
```

## Limits

- It's 18 short tasks and only Claude models. One Ocean answer is worth 8 points, and each Ocean task had a single attempt.
- I picked API changes on purpose, because I thought they would cause failures.
- The models couldn't run code or look things up, which a real coding agent can do. For PennyLane they were handed the right page.
- I fixed a few Ocean checks after that run and regraded the saved answers. No grades changed.
- The sandbox isn't proof against code written to cheat.

## Built with AI

I directed the project and made the decisions. Claude Code wrote most of it, including the tasks and the first draft of this
text, and a second AI agent reviewed the code. Since Claude helped build a test of Claude, I've included everything needed to
check it.

I'm not affiliated with D-Wave, Xanadu or Anthropic. The code is MIT licensed. The guide in `guides/` belongs to Xanadu and is
under Apache 2.0.
