import sys
import heapq
from collections import deque

def solve():
    raw_lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    if not raw_lines:
        return

    R, C = map(int, raw_lines[0].split())

    grid = []
    gun_r, gun_c = -1, -1
    for r in range(R):
        row = "".join(raw_lines[1 + r].split())
        grid.append(row)
        for c in range(C):
            if row[c] == "*":
                gun_r, gun_c = r, c

    tokens = []
    for line in raw_lines[1 + R:]:
        tokens.extend(line.split())

    idx = 0
    dir_names = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    dir_map = {name: i for i, name in enumerate(dir_names)}
    dir_steps = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]

    init_dir = dir_map[tokens[idx].upper()]
    idx += 1
    K = int(tokens[idx])
    idx += 1

    aircraft = []
    for _ in range(K):
        ar = int(tokens[idx]); idx += 1
        ac = int(tokens[idx]); idx += 1
        vr = int(tokens[idx]); idx += 1
        vc = int(tokens[idx]); idx += 1
        aircraft.append([ar, ac, vr, vc])

    D = int(tokens[idx])
    idx += 1
    prereq_mask = [0] * K
    in_deg = [0] * K
    adj = [[] for _ in range(K)]

    for _ in range(D):
        a = int(tokens[idx]) - 1; idx += 1
        b = int(tokens[idx]) - 1; idx += 1
        if not (prereq_mask[b] & (1 << a)):
            prereq_mask[b] |= 1 << a
            adj[a].append(b)
            in_deg[b] += 1

    rot_cost = int(tokens[idx]); idx += 1
    fire_cost = int(tokens[idx]); idx += 1
    cooldown = int(tokens[idx]); idx += 1
    deadline = int(tokens[idx]); idx += 1

    q = deque([i for i in range(K) if in_deg[i] == 0])
    visited_cnt = 0
    while q:
        u = q.popleft()
        visited_cnt += 1
        for v in adj[u]:
            in_deg[v] -= 1
            if in_deg[v] == 0:
                q.append(v)
    if visited_cnt < K:
        sys.stdout.write("-1")
        return

    visible_lookup = {}
    for d_idx, (dr, dc) in enumerate(dir_steps):
        dist = 1
        nr, nc = gun_r + dr, gun_c + dc
        while 0 <= nr < R and 0 <= nc < C:
            visible_lookup[(nr, nc)] = (d_idx, dist)
            if grid[nr][nc] == "#":
                break
            dist += 1
            nr += dr
            nc += dc

    def step_1d(pos, vel, n):
        if n == 1:
            return 0, 0
        p = pos + vel
        while p < 0 or p > n - 1:
            if p < 0:
                p = -p
                vel = -vel
            elif p > n - 1:
                p = 2 * (n - 1) - p
                vel = -vel
        return p, vel

    opportunities = [[] for _ in range(K)]
    cur = [list(a) for a in aircraft]

    for t in range(deadline + 1):
        if t > 0:
            for i in range(K):
                nr, nvr = step_1d(cur[i][0], cur[i][2], R)
                nc, nvc = step_1d(cur[i][1], cur[i][3], C)
                cur[i] = [nr, nc, nvr, nvc]
        for i in range(K):
            pos = (cur[i][0], cur[i][1])
            if pos in visible_lookup:
                d_idx, dist = visible_lookup[pos]
                opportunities[i].append((t, d_idx, dist))

    for i in range(K):
        if not opportunities[i]:
            sys.stdout.write("-1")
            return

    full_mask = (1 << K) - 1
    rot_dist = [[min(abs(i - j), 8 - abs(i - j)) for j in range(8)] for i in range(8)]

    pq = [(0, 0, init_dir, 0)]
    best = {(0, init_dir, 0): 0}

    while pq:
        eng, mask, cur_dir, ready_t = heapq.heappop(pq)
        if mask == full_mask:
            sys.stdout.write(str(eng))
            return
        if eng > best.get((mask, cur_dir, ready_t), 10**18):
            continue

        rd_row = rot_dist[cur_dir]
        for nxt in range(K):
            if (mask & (1 << nxt)) or ((mask & prereq_mask[nxt]) != prereq_mask[nxt]):
                continue
            nmask = mask | (1 << nxt)
            for t_opp, target_dir, dist in opportunities[nxt]:
                r_steps = rd_row[target_dir]
                if t_opp >= ready_t + r_steps:
                    new_eng = eng + r_steps * rot_cost + dist * fire_cost
                    new_ready = t_opp + cooldown
                    state = (nmask, target_dir, new_ready)
                    if new_eng < best.get(state, 10**18):
                        best[state] = new_eng
                        heapq.heappush(pq, (new_eng, nmask, target_dir, new_ready))

    sys.stdout.write("-1")

if __name__ == "__main__":
    solve()