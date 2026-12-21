import sys
import heapq

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    
    N = int(tokens[0])
    M = int(tokens[1])
    B = int(tokens[2])
    K = int(tokens[3])
    
    grid = tokens[4 : 4 + N]
    
    start_r, start_c = -1, -1
    dest_r, dest_c = -1, -1
    
    for r in range(N):
        row = grid[r]
        for c in range(M):
            if row[c] == 'S':
                start_r, start_c = r, c
            elif row[c] == 'X':
                dest_r, dest_c = r, c
                
    pq = [(0, start_r, start_c, B, 0)]
    dist = {(start_r, start_c, B, 0): 0}
    
    directions = ((-1, 0), (1, 0), (0, -1), (0, 1))
    
    while pq:
        t, r, c, oxy, mask = heapq.heappop(pq)
        
        if r == dest_r and c == dest_c:
            sys.stdout.write(str(t))
            return
            
        state = (r, c, oxy, mask)
        if t > dist.get(state, float('inf')):
            continue
            
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < N and 0 <= nc < M:
                cell = grid[nr][nc]
                
                if cell == '#':
                    continue
                    
                if 'A' <= cell <= 'E':
                    gate_idx = ord(cell) - ord('A')
                    if gate_idx < K and not (mask & (1 << gate_idx)):
                        continue
                        
                new_oxy = oxy
                if cell == 'F':
                    if oxy < 1:
                        continue
                    new_oxy = oxy - 1
                elif cell == 'O':
                    new_oxy = B
                    
                new_mask = mask
                if 'a' <= cell <= 'e':
                    switch_idx = ord(cell) - ord('a')
                    if switch_idx < K:
                        new_mask |= (1 << switch_idx)
                        
                if cell == 'M':
                    step_cost = 3
                elif cell == 'F':
                    step_cost = 2
                else:
                    step_cost = 1
                    
                new_t = t + step_cost
                new_state = (nr, nc, new_oxy, new_mask)
                
                if new_t < dist.get(new_state, float('inf')):
                    dist[new_state] = new_t
                    heapq.heappush(pq, (new_t, nr, nc, new_oxy, new_mask))
                    
    sys.stdout.write("-1")

if __name__ == '__main__':
    solve()