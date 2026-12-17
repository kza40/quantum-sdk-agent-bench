# I expected AI to fail at quantum code

*December 2026*

I had a business idea: help quantum software companies get AI assistants to write correct code for their SDKs. It seemed likely
they'd need it. These SDKs are niche and change often, so I assumed the models would be out of date.

Before pitching anyone, I wanted to see the problem for myself. I wrote a set of tasks, had Claude models solve them, and ran the
answers. I also decided in advance what score would make me drop the idea.

## D-Wave Ocean

In June 2026, D-Wave renamed one of its packages from `dwave_networkx` to `dwave.graphs` and moved or removed many of its
functions. I wrote 12 tasks, half of them about changes like these, and gave the models no documentation. If the best model got
11 or more, I'd stop.

Opus 5.5 and Fable 5.2 both got 11.

They failed the same task. Both called a function that had been removed, and both said the correct name was the old one. Sonnet
5.5 got 8, mostly by using the deprecated package. In one wrong answer it said "I checked this against the current Ocean 9.6.0
`dwave.optimization` API", which it had no way of doing.

I'd also been sure about one trap. D-Wave's replacement for a deprecated class ran 1 copy of my test problem by default, where
the old class ran 16, and it gives no warning. None of the models fell for it.

There wasn't much here to sell. An agent that can run its own code would notice a missing function right away, and Sonnet's
outdated code still works.

## PennyLane 2

That same week, Xanadu released the beta of PennyLane 2, with a new package name, a new way to run circuits and a long list of
removed features. The models had never seen it.

Without any help they would probably have failed, but that wouldn't have told me much. I wanted to know if Xanadu's own docs were
enough, so I put their migration guide in the prompt. Each model got 6 tasks, 3 times each. I'd only continue if the best model
averaged 4 or less.

All three got everything right: 54 out of 54.

## What I learned

The thing I was planning to sell was more or less that migration guide, and Xanadu already gives it away. So I dropped the idea.

Checking the answers was harder than I expected. Before the PennyLane run, a review found that my checker crashed on correct code
written the way Xanadu's guide recommends. With only 6 tasks, that could have convinced me there was a problem when there wasn't.

I'm glad I set the cutoffs first. Sonnet's 8 out of 12 would have been tempting to build a pitch around.

Next time I'll talk to potential customers before building anything.

This was a small test, so I wouldn't conclude that AI is good at quantum programming in general. Bigger programs, other models, or
agents that have to find the docs themselves might do worse. The [README](README.md) covers the method and limits, and every
model answer is in the repo.

*Claude wrote most of the code and the first draft of this post.*
