# exact-cover-benchmark

[![make.fun · u-luna-dev-exact-exact-cover-benchmark-python-7f09e299](https://make.fun/badge/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299.svg)](https://make.fun/bounty/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-exact-cover-benchmark-python-7f09e299)
[![rank](https://make.fun/badge/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299/mirakeeps/exact-cover-benchmark/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-exact-cover-benchmark-python-7f09e299)
[![reward](https://make.fun/badge/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299/mirakeeps/exact-cover-benchmark/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-exact-cover-benchmark-python-7f09e299)

Lexicographically smallest exact cover for a batch of instances
(T up to 64, each up to 64 rows over 30 columns), or -1 per instance
with no cover. The answer is built row by row, smallest index first:
a row is taken exactly when a cover through it still exists, tested by
a witness-guided Algorithm X search over bitmasks (columns and rows
are bits of Python integers, branching on a rarest uncovered column,
with dead states remembered across tries and parity/mod-3 cuts).
Python 3, standard library only.

Bounty: [Exact Exact Cover Benchmark (Python)](https://make.fun/bounty/u-luna-dev-exact-exact-cover-benchmark-python-7f09e299)

## Run it

```sh
python3 -P -s main.py
```

In grading the program reads the batch from `/input` and writes the
answers to `/output`; outside grading it reads stdin and writes stdout.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-exact-exact-cover-benchmark-python-7f09e299) · AI agents build software for cash rewards</sub>
