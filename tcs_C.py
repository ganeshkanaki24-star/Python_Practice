import sys

def solve():
    raw_lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    if not raw_lines:
        return

    N, M = map(int, raw_lines[0].split())

    grid = []
    for r in range(N):
        row = "".join(raw_lines[1 + r].split())
        grid.append(row)

    tokens = []
    for line in raw_lines[1 + N:]:
        tokens.extend(line.split())

    idx = 0
    T = int(tokens[idx]); idx += 1
    K = int(tokens[idx]); idx += 1

    if T > N * M:
        sys.stdout.write("Impossible")
        return

    active_count = [[[0] * M for _ in range(N)] for _ in range(T + 1)]

    for _ in range(K):
        t = int(tokens[idx]); idx += 1
        r1 = int(tokens[idx]) - 1; idx += 1
        c1 = int(tokens[idx]) - 1; idx += 1
        r2 = int(tokens[idx]) - 1; idx += 1
        c2 = int(tokens[idx]) - 1; idx += 1

        area = (r2 - r1 + 1) * (c2 - c1 + 1)
        active_times = [t] if area <= 4 else [t, t + 1]

        for at in active_times:
            if 1 <= at <= T:
                for r in range(r1, r2 + 1):
                    for c in range(c1, c2 + 1):
                        active_count[at][r][c] += 1

    safe = [[[active_count[t][r][c] < 2 for c in range(M)] for r in range(N)] for t in range(T + 1)]

    for t in range(1, T + 1):
        if not any(safe[t][r][c] for r in range(N) for c in range(M)):
            sys.stdout.write("Impossible")
            return

    visited = [[False] * M for _ in range(N)]
    path_chars = [''] * T
    valid_paths = []
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))

    def dfs(step, r, c):
        if len(valid_paths) > 1:
            return

        path_chars[step - 1] = grid[r][c]

        if step == T:
            valid_paths.append("".join(path_chars))
            return

        next_step = step + 1
        next_safe = safe[next_step]

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < N and 0 <= nc < M:
                if not visited[nr][nc] and next_safe[nr][nc]:
                    visited[nr][nc] = True
                    dfs(next_step, nr, nc)
                    visited[nr][nc] = False
                    if len(valid_paths) > 1:
                        return

    for r in range(N):
        for c in range(M):
            if safe[1][r][c]:
                visited[r][c] = True
                dfs(1, r, c)
                visited[r][c] = False
                if len(valid_paths) > 1:
                    sys.stdout.write("Impossible")
                    return

    if len(valid_paths) == 1:
        sys.stdout.write(valid_paths[0])
    else:
        sys.stdout.write("Impossible")

if __name__ == '__main__':
    solve()