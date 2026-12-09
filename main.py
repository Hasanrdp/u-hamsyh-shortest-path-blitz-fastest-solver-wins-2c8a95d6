# Shortest Path Blitz: one Dijkstra run per distinct query source.
#
# Reads the single case in /input/<id>.in, writes one answer per query to
# /output/<id>.out. Exact integer weights (never floats), parallel edges and
# zero-weight cycles all handled by plain Dijkstra with lazy deletion.
# Two search cores share the same grouping and early-stop logic:
#  - heapq when the largest edge weight is big (general case);
#  - Dial's buckets when every weight is at most 64, where all queued
#    distances sit within one window of 65, so a circular bucket array
#    replaces the heap. A source's search stops once its last target
#    settles, and repeated (source, target) pairs are answered once.
import os
from collections import deque
from heapq import heappop, heappush

INF = 1 << 62
DIAL_MAX_WEIGHT = 64


def main():
    in_dir = "/input"
    name = None
    for f in os.listdir(in_dir):
        if f.endswith(".in"):
            name = f
            break
    with open(os.path.join(in_dir, name), "rb") as fh:
        nums = list(map(int, fh.read().split()))

    n, m, q = nums[0], nums[1], nums[2]
    adj = [[] for _ in range(n)]
    us = nums[3:3 + 3 * m:3]
    vs = nums[4:3 + 3 * m:3]
    ws = nums[5:3 + 3 * m:3]
    maxw = 0
    for u, v, w in zip(us, vs, ws):
        adj[u].append((v, w))
        if w > maxw:
            maxw = w

    ans = [-1] * q
    by_src = {}
    p = 3 + 3 * m
    for qi, (s, t) in enumerate(zip(nums[p::2], nums[p + 1::2])):
        if s == t:
            ans[qi] = 0
            continue
        want = by_src.get(s)
        if want is None:
            by_src[s] = {t: [qi]}
        else:
            lst = want.get(t)
            if lst is None:
                want[t] = [qi]
            else:
                lst.append(qi)

    dist = [INF] * n
    touched = []
    tgt = bytearray(n)
    if maxw <= DIAL_MAX_WEIGHT:
        nb = maxw + 1
        for s, want in by_src.items():
            for t in want:
                tgt[t] = 1
            dist[s] = 0
            touched.append(s)
            buckets = [deque() for _ in range(nb)]
            buckets[0].append((0, s))
            queued = 1
            cur = 0
            idx = 0
            left = len(want)
            while left and queued:
                while not buckets[idx]:
                    idx += 1
                    if idx == nb:
                        idx = 0
                    cur += 1
                d, u = buckets[idx].popleft()
                queued -= 1
                if d != dist[u]:
                    continue
                if tgt[u]:
                    tgt[u] = 0
                    for qi in want[u]:
                        ans[qi] = d
                    left -= 1
                    if not left:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        buckets[nd % nb].append((nd, v))
                        queued += 1
            for u in touched:
                dist[u] = INF
            touched.clear()
            for t in want:
                tgt[t] = 0
    else:
        push = heappush
        pop = heappop
        for s, want in by_src.items():
            for t in want:
                tgt[t] = 1
            dist[s] = 0
            touched.append(s)
            heap = [(0, s)]
            left = len(want)
            while heap and left:
                d, u = pop(heap)
                if d != dist[u]:
                    continue
                if tgt[u]:
                    tgt[u] = 0
                    for qi in want[u]:
                        ans[qi] = d
                    left -= 1
                    if not left:
                        break
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if dist[v] == INF:
                            touched.append(v)
                        dist[v] = nd
                        push(heap, (nd, v))
            for u in touched:
                dist[u] = INF
            touched.clear()
            for t in want:
                tgt[t] = 0

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(map(str, ans)))
        fh.write("\n")


if __name__ == "__main__":
    main()
