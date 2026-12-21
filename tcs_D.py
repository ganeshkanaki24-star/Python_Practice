import sys
from collections import deque

def solve():
    tokens = sys.stdin.read().split()
    if not tokens:
        return
    
    idx = 0
    N = int(tokens[idx]); idx += 1
    M = int(tokens[idx]); idx += 1
    S = int(tokens[idx]); idx += 1
    D = int(tokens[idx]); idx += 1
    
    init_residents = []
    for _ in range(N):
        init_residents.append(int(tokens[idx]))
        idx += 1
        
    roads = []
    for _ in range(M):
        u = int(tokens[idx]) - 1; idx += 1
        v = int(tokens[idx]) - 1; idx += 1
        c = int(tokens[idx]); idx += 1
        t = int(tokens[idx]); idx += 1
        k = int(tokens[idx]); idx += 1
        roads.append((u, v, c, t, k))
        
    centers = []
    for _ in range(D):
        z = int(tokens[idx]) - 1; idx += 1
        cap = int(tokens[idx]); idx += 1
        centers.append((z, cap))
        
    H = int(tokens[idx]); idx += 1
    
    num_time_nodes = (H + 1) * N
    SRC = num_time_nodes
    SNK = num_time_nodes + 1
    total_nodes = SNK + 1
    
    adj = [[] for _ in range(total_nodes)]
    
    def add_edge(u, v, cap):
        if cap <= 0:
            return
        adj[u].append([v, cap, len(adj[v])])
        adj[v].append([u, 0, len(adj[u]) - 1])
        
    for z in range(N):
        if init_residents[z] > 0:
            add_edge(SRC, z, init_residents[z])
            
    for t in range(H):
        base_curr = t * N
        base_next = (t + 1) * N
        for z in range(N):
            add_edge(base_curr + z, base_next + z, 10**9)
            
    for u, v, c, travel_t, close_k in roads:
        max_start = min(close_k - 1, H - travel_t)
        for t in range(max_start + 1):
            add_edge(t * N + u, (t + travel_t) * N + v, c)
            
    for z, cap in centers:
        center_node = len(adj)
        adj.append([])
        for t in range(H + 1):
            add_edge(t * N + z, center_node, cap)
        add_edge(center_node, SNK, cap)
        
    total_nodes = len(adj)
    level = [-1] * total_nodes
    
    def bfs():
        for i in range(total_nodes):
            level[i] = -1
        level[SRC] = 0
        q = deque([SRC])
        while q:
            u = q.popleft()
            for v, cap, _ in adj[u]:
                if cap > 0 and level[v] < 0:
                    level[v] = level[u] + 1
                    q.append(v)
        return level[SNK] >= 0
        
    def dfs(u, pushed, ptr):
        if pushed == 0 or u == SNK:
            return pushed
        for i in range(ptr[u], len(adj[u])):
            ptr[u] = i
            v, cap, rev = adj[u][i]
            if level[u] + 1 != level[v] or cap == 0:
                continue
            tr = dfs(v, min(pushed, cap), ptr)
            if tr == 0:
                continue
            adj[u][i][1] -= tr
            adj[v][rev][1] += tr
            return tr
        return 0
        
    max_evacuated = 0
    while bfs():
        ptr = [0] * total_nodes
        while True:
            pushed = dfs(SRC, 10**9, ptr)
            if pushed == 0:
                break
            max_evacuated += pushed
            
    sys.stdout.write(str(max_evacuated))

if __name__ == '__main__':
    solve()