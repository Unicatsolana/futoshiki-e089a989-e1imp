import os
import sys
sys.setrecursionlimit(10000)


def solve_one(n, givens, edges):
    m = n * n
    full = (1 << n) - 1
    peers = [[] for _ in range(m)]
    for r in range(n):
        base = r * n
        for c in range(n):
            i = base + c
            p = peers[i]
            for cc in range(n):
                if cc != c:
                    p.append(base + cc)
            for rr in range(n):
                if rr != r:
                    p.append(rr * n + c)
    less = [[] for _ in range(m)]   # less[i]: cells that must exceed i
    greater = [[] for _ in range(m)]  # greater[i]: cells that must be below i
    indeg = [0] * m
    for a, b in edges:
        less[a].append(b)
        greater[b].append(a)
        indeg[b] += 1
    # Longest inequality chain through each cell bounds its value:
    # a chain of L cells below i forces i >= L+1, L above forces i <= n-L.
    lo = [1] * m
    order = []
    stack = [i for i in range(m) if indeg[i] == 0]
    ind = indeg[:]
    while stack:
        i = stack.pop()
        order.append(i)
        li = lo[i] + 1
        for b in less[i]:
            if lo[b] < li:
                lo[b] = li
            ind[b] -= 1
            if ind[b] == 0:
                stack.append(b)
    hi = [n] * m
    for i in reversed(order):
        h = hi[i] - 1
        for a in greater[i]:
            if hi[a] > h:
                hi[a] = h
    masks = [0] * m
    for i in range(m):
        g = givens[i]
        if g:
            masks[i] = 1 << (g - 1)
        else:
            masks[i] = full & (((1 << hi[i]) - 1) ^ ((1 << (lo[i] - 1)) - 1))

    def propagate(ms, queue):
        # queue: cells whose mask just shrank. Returns False on a dead cell.
        # A cell already waiting is not queued twice: popping reads its
        # current mask, so one visit covers every shrink since queueing,
        # and a shrink after the visit queues it again. Same deductions,
        # fewer redundant peer scans.
        inqueue = bytearray(m)
        for i in queue:
            inqueue[i] = 1
        while queue:
            i = queue.pop()
            inqueue[i] = 0
            mi = ms[i]
            if mi == 0:
                return False
            if mi & (mi - 1) == 0:
                bit = ~mi
                for p in peers[i]:
                    mp = ms[p]
                    if mp & mi:
                        mp &= bit
                        if mp == 0:
                            return False
                        ms[p] = mp
                        if not inqueue[p]:
                            inqueue[p] = 1
                            queue.append(p)
            # i < b: b must exceed min(i); i must stay below max(b)
            low_cut = (1 << ((mi & -mi).bit_length())) - 1
            for b in less[i]:
                mb = ms[b]
                nb = mb & ~low_cut
                if nb != mb:
                    if nb == 0:
                        return False
                    ms[b] = nb
                    if not inqueue[b]:
                        inqueue[b] = 1
                        queue.append(b)
            high_cut = (1 << (mi.bit_length() - 1)) - 1
            for a in greater[i]:
                ma = ms[a]
                na = ma & high_cut
                if na != ma:
                    if na == 0:
                        return False
                    ms[a] = na
                    if not inqueue[a]:
                        inqueue[a] = 1
                        queue.append(a)
        return True


    units = []
    for r in range(n):
        units.append(list(range(r * n, r * n + n)))
        units.append([rr * n + r for rr in range(n)])

    def hidden_singles(ms):
        # A value with one candidate cell left in a row/column is forced.
        changed = True
        while changed:
            changed = False
            for unit in units:
                placed = 0
                for i in unit:
                    mi = ms[i]
                    if mi & (mi - 1) == 0:
                        placed |= mi
                missing = full & ~placed
                while missing:
                    bit = missing & -missing
                    missing ^= bit
                    spot = -1
                    for i in unit:
                        if ms[i] & bit:
                            if spot >= 0:
                                spot = -2
                                break
                            spot = i
                    if spot == -1:
                        return False
                    if spot >= 0 and ms[spot] != bit:
                        ms[spot] = bit
                        if not propagate(ms, [spot]):
                            return False
                        changed = True
        return True

    def search(ms):
        if n >= 7 and not hidden_singles(ms):
            return None
        # MRV: fewest candidates, tie-break on inequality degree.
        best = -1
        best_cnt = 99
        best_deg = -1
        for i in range(m):
            mi = ms[i]
            if mi & (mi - 1):
                cnt = mi.bit_count()
                if cnt < best_cnt or (cnt == best_cnt and len(less[i]) + len(greater[i]) > best_deg):
                    best = i
                    best_cnt = cnt
                    best_deg = len(less[i]) + len(greater[i])
                    if cnt == 2 and best_deg >= 4:
                        break
        if best < 0:
            return ms
        cand = ms[best]
        while cand:
            bit = cand & -cand
            cand ^= bit
            child = ms[:]
            child[best] = bit
            if propagate(child, [best]):
                got = search(child)
                if got is not None:
                    return got
        return None

    if not propagate(masks, list(range(m))):
        return None
    return search(masks)


def main():
    try:
        names = [x for x in os.listdir("/input") if x.endswith(".in")]
    except OSError:
        names = []
    if names:
        with open("/input/" + names[0], "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        givens = nums[pos:pos + m]
        pos += m
        edges = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            edges.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, edges)
        for r in range(n):
            row = sol[r * n:(r + 1) * n]
            out_lines.append(" ".join(str(x.bit_length()) for x in row))
    text = "\n".join(out_lines) + "\n"
    if names:
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + names[0][:-3] + ".out", "w") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
