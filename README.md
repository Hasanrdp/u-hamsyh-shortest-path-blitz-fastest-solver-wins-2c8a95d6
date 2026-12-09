[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Hasanrdp/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/Hasanrdp/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Fastest shortest-path solver for Shortest Path Blitz

A Python 3.13 program that answers single-source shortest path queries on
large sparse directed graphs with non-negative integer edge weights, for the
[make.fun Shortest Path Blitz competition](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).

`main.py` reads one case from `/input/<id>.in` and writes one exact integer
answer per query to `/output/<id>.out`: the least total weight from `s` to
`t`, or `-1` when `t` is unreachable. Standard library only, no network.

## How it is fast

- **One search per distinct source, never per query.** Queries are grouped
  by source, repeated `(source, target)` pairs are answered once, and a
  search stops the moment its last target settles.
- **Two search cores.** A `heapq` Dijkstra for the general case, and
  Dial's bucket queue when every edge weight is at most 64 (the
  many-ties test): all queued distances then sit within one window of 65,
  so a circular bucket array replaces the heap.
- **No per-source allocation.** One distance array is reused across
  sources; only the nodes a search touches are reset, so hundreds of
  small sources cost no fresh `N`-sized list each.
- **Fast I/O.** The whole input is parsed with one C-level `split` +
  `map(int, ...)`, edges and queries are sliced out of the number list,
  and the answers are written in a single `join`.
- **Exact integers throughout.** No floats anywhere, so answers past
  2^53 stay exact, and zero-weight edges and cycles are handled by plain
  Dijkstra (non-negative weights only).

## Local results

The kit's own sealed scorer on the four public examples: `passed=1`,
`score=100`, `tests_passed=4`, `tests_total=4`. On this machine
(Python 3.12, 4 vCPU) the practice case takes about 0.13–0.18 s wall
including interpreter start; the other examples take about 0.03–0.04 s.
