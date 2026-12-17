"""32 Road Networks: fastest multi-source shortest paths (make.fun).

Reads the single case in /input/<id>.in (MAKEFUN_INPUT_DIR overrides the
directory, as grade-local's process driver sets it) and writes one line
per map to /output/<id>.out (MAKEFUN_OUTPUT_DIR likewise): the number of
nodes reachable from any hub and the sum of their nearest-hub distances.
Maps are directed; roads may be zero-length, parallel, or self-loops.

Speed plan (least CPU among exact entries wins, 0.75 s per case):
  * parse every integer at C speed: one bytes.translate turns the
    space/LF separators into commas and the _json C scanner reads the
    result as a JSON array of ints (importing the json package would
    cost its compile time on the read-only grader; _json is a C module).
    Falls back to map(int, data.split()) if _json is unavailable.
  * adjacency built in one zip over strided slices of the int list,
    each road packed into one int (w << 13) | v (N <= 5000 < 8192);
  * small integer weights (max w <= 16) run Dial's bucket Dijkstra:
    circular buckets of the next power of two above max w, empty
    buckets skipped by a bounded look-ahead jump, no heap at all;
  * all-zero weights are a plain stack reachability walk;
  * otherwise Dijkstra over a binary heap of packed ints
    (distance << 13) | node, stale entries skipped, stopping as soon
    as every node is settled;
  * trivial maps (no roads, every node a hub) answered directly.
Exact Python ints throughout: distances pass 2**32 and sums pass 10**13.
"""

import os
from _heapq import heappop, heappush

try:
    from _json import make_scanner
except ImportError:  # pragma: no cover - _json ships with CPython
    make_scanner = None

INF = 1 << 62
_TAB = bytes.maketrans(b" \n", b",,")


class _ScanCtx:
    object_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    object_pairs_hook = None
    memo = {}


_scan = make_scanner(_ScanCtx()) if make_scanner is not None else None


def _parse(data):
    if _scan is not None:
        # Separators become commas; the guaranteed trailing LF becomes a
        # trailing comma, closed by a dummy 0 the caller never reads.
        text = (b"[" + data.translate(_TAB) + b"0]").decode()
        return _scan(text, 0)[0]
    return list(map(int, data.split()))


def solve(data):
    nums = _parse(data)
    if not nums:
        return []
    push = heappush
    pop = heappop
    p = 1
    out = []
    for _ in range(nums[0]):
        n = nums[p]
        m = nums[p + 1]
        s = nums[p + 2]
        p += 3
        hubs = nums[p:p + s]
        p += s
        if s == n:
            p += 3 * m
            out.append(f"{n} 0")
            continue
        if m == 0:
            out.append(f"{s} 0")
            continue
        adj = [[] for _ in range(n)]
        maxw = 0
        q = p + 3 * m
        for u, v, w in zip(nums[p:q:3], nums[p + 1:q:3], nums[p + 2:q:3]):
            if w > maxw:
                maxw = w
            adj[u].append((w << 13) | v)
        p = q
        dist = [INF] * n
        cnt = 0
        tot = 0
        if maxw == 0:
            stack = list(hubs)
            for h in hubs:
                dist[h] = 0
            while stack:
                u = stack.pop()
                cnt += 1
                for e in adj[u]:
                    v = e & 8191
                    if dist[v] == INF:
                        dist[v] = 0
                        stack.append(v)
            out.append(f"{cnt} 0")
            continue
        if maxw <= 16:
            # Dial's algorithm: tentative distances lie within
            # [cur, cur + maxw], so circular buckets never alias.
            size = 1
            while size <= maxw:
                size <<= 1
            mask = size - 1
            buckets = [[] for _ in range(size)]
            first = buckets[0]
            for h in hubs:
                dist[h] = 0
                first.append(h)
            entries = s
            cur = 0
            while entries:
                bucket = buckets[cur & mask]
                if not bucket:
                    # Jump to the next non-empty bucket in the window;
                    # its entries all carry exactly that distance.
                    for k in range(1, size):
                        if buckets[(cur + k) & mask]:
                            cur += k
                            break
                    bucket = buckets[cur & mask]
                while bucket:
                    u = bucket.pop()
                    entries -= 1
                    if dist[u] != cur:
                        continue
                    cnt += 1
                    tot += cur
                    if cnt == n:
                        entries = 0
                        break
                    for e in adj[u]:
                        v = e & 8191
                        nd = cur + (e >> 13)
                        if nd < dist[v]:
                            dist[v] = nd
                            buckets[nd & mask].append(v)
                            entries += 1
                cur += 1
            out.append(f"{cnt} {tot}")
            continue
        heap = []
        for h in hubs:
            dist[h] = 0
            push(heap, h)
        while heap:
            x = pop(heap)
            u = x & 8191
            d = x >> 13
            if d != dist[u]:
                continue
            cnt += 1
            tot += d
            if cnt == n:
                break
            for e in adj[u]:
                v = e & 8191
                nd = d + (e >> 13)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << 13) | v)
        out.append(f"{cnt} {tot}")
    return out


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_name = None
    for fn in os.listdir(in_dir):
        if fn.endswith(".in"):
            in_name = fn
            break
    with open(in_dir + "/" + in_name, "rb") as f:
        data = f.read()
    text = "\n".join(solve(data)) + "\n"
    try:
        with open(out_dir + "/" + in_name[:-3] + ".out", "w") as f:
            f.write(text)
    except FileNotFoundError:
        os.makedirs(out_dir, exist_ok=True)
        with open(out_dir + "/" + in_name[:-3] + ".out", "w") as f:
            f.write(text)


if __name__ == "__main__":
    main()
