import sys
import math
import re
from collections import deque

def solve():
    raw_lines = [line.strip() for line in sys.stdin.read().splitlines() if line.strip()]
    if not raw_lines:
        return

    idx = 0
    N = int(raw_lines[idx])
    idx += 1

    tracks = [None] * (N + 1)
    point_to_tracks = {}

    for t_id in range(1, N + 1):
        x1, y1, x2, y2 = map(int, raw_lines[idx].split())
        idx += 1
        p1, p2 = (x1, y1), (x2, y2)
        tracks[t_id] = (p1, p2)
        point_to_tracks.setdefault(p1, []).append(t_id)
        point_to_tracks.setdefault(p2, []).append(t_id)

    trains = {}
    for cat in range(3):
        line = raw_lines[idx]
        idx += 1
        if line != "NULL":
            for name, tr_str in re.findall(r'([A-Z]+)(\d+)', line):
                trains[name] = {
                    "name": name,
                    "cat": cat,
                    "start_track": int(tr_str),
                }

    query_name = raw_lines[idx]

    if query_name not in trains:
        sys.stdout.write("-1")
        return

    def clockwise_angle(p_from, p_to):
        dx = p_to[0] - p_from[0]
        dy = p_to[1] - p_from[1]
        ang = math.degrees(math.atan2(dx, dy))
        if ang < 0:
            ang += 360.0
        if abs(ang - 360.0) < 1e-9 or abs(ang) < 1e-9:
            ang = 0.0
        return ang

    adj_tracks = {t: set() for t in range(1, N + 1)}
    for pt, t_list in point_to_tracks.items():
        for i in range(len(t_list)):
            for j in range(i + 1, len(t_list)):
                u, v = t_list[i], t_list[j]
                adj_tracks[u].add(v)
                adj_tracks[v].add(u)

    terminus_tracks = set()
    for t1 in range(1, N + 1):
        for t2 in adj_tracks[t1]:
            if t2 <= t1:
                continue
            for t3 in adj_tracks[t2]:
                if t3 <= t2 or t3 not in adj_tracks[t1]:
                    continue
                cyc = [t1, t2, t3]
                pts = {}
                for t in cyc:
                    pts[tracks[t][0]] = pts.get(tracks[t][0], 0) + 1
                    pts[tracks[t][1]] = pts.get(tracks[t][1], 0) + 1
                if len(pts) == 3 and all(v == 2 for v in pts.values()):
                    terminus_tracks = set(cyc)

    junctions = []
    seen_4 = set()
    for t1 in range(1, N + 1):
        if t1 in terminus_tracks:
            continue
        for t2 in adj_tracks[t1]:
            if t2 in terminus_tracks or t2 == t1:
                continue
            for t3 in adj_tracks[t2]:
                if t3 in terminus_tracks or t3 in (t1, t2):
                    continue
                for t4 in adj_tracks[t3]:
                    if t4 in terminus_tracks or t4 in (t1, t2, t3):
                        continue
                    if t4 in adj_tracks[t1]:
                        cyc = tuple(sorted([t1, t2, t3, t4]))
                        if cyc in seen_4:
                            continue
                        pts = {}
                        for t in cyc:
                            pts[tracks[t][0]] = pts.get(tracks[t][0], 0) + 1
                            pts[tracks[t][1]] = pts.get(tracks[t][1], 0) + 1
                        if len(pts) == 4 and all(v == 2 for v in pts.values()):
                            seen_4.add(cyc)
                            junctions.append(set(cyc))

    track_to_pos = {}
    pos_type = {}
    pos_tracks = {}
    pos_points = {}

    pos_type[0] = "TERMINUS"
    pos_tracks[0] = terminus_tracks
    pos_points[0] = set()
    for t in terminus_tracks:
        track_to_pos[t] = 0
        pos_points[0].add(tracks[t][0])
        pos_points[0].add(tracks[t][1])

    next_pos_id = 1
    for j_set in junctions:
        pos_type[next_pos_id] = "JUNCTION"
        pos_tracks[next_pos_id] = j_set
        pos_points[next_pos_id] = set()
        for t in j_set:
            track_to_pos[t] = next_pos_id
            pos_points[next_pos_id].add(tracks[t][0])
            pos_points[next_pos_id].add(tracks[t][1])
        next_pos_id += 1

    for t in range(1, N + 1):
        if t not in track_to_pos:
            track_to_pos[t] = next_pos_id
            pos_type[next_pos_id] = "ORDINARY"
            pos_tracks[next_pos_id] = {t}
            pos_points[next_pos_id] = {tracks[t][0], tracks[t][1]}
            next_pos_id += 1

    num_pos = next_pos_id

    pos_adj = {p: set() for p in range(num_pos)}
    for p1 in range(num_pos):
        for p2 in range(p1 + 1, num_pos):
            if pos_points[p1] & pos_points[p2]:
                pos_adj[p1].add(p2)
                pos_adj[p2].add(p1)

    dist_to_term = [-1] * num_pos
    dist_to_term[0] = 0
    q = deque([0])
    while q:
        u = q.popleft()
        for v in pos_adj[u]:
            if dist_to_term[v] == -1:
                dist_to_term[v] = dist_to_term[u] + 1
                q.append(v)

    q_train = trains[query_name]
    q_start_pos = track_to_pos[q_train["start_track"]]
    if dist_to_term[q_start_pos] == -1:
        sys.stdout.write("-1")
        return

    def get_entry_bearing(track_id, target_pos):
        shared_pts = pos_points[track_to_pos[track_id]] & pos_points[target_pos]
        pa, pb = tracks[track_id]
        if pa in shared_pts and pb not in shared_pts:
            return clockwise_angle(pa, pb)
        elif pb in shared_pts and pa not in shared_pts:
            return clockwise_angle(pb, pa)
        elif pa in shared_pts:
            return clockwise_angle(pa, pb)
        return clockwise_angle(pb, pa)

    def get_starting_junc_bearing(track_id):
        pa, pb = tracks[track_id]
        return clockwise_angle(pa, pb)

    def get_connecting_angle(cur_pos, nxt_pos):
        shared_pts = pos_points[cur_pos] & pos_points[nxt_pos]
        best_ang = 999.0
        for pt in shared_pts:
            for t in pos_tracks[nxt_pos]:
                pa, pb = tracks[t]
                if pa == pt:
                    ang = clockwise_angle(pt, pb)
                    if ang < best_ang:
                        best_ang = ang
                elif pb == pt:
                    ang = clockwise_angle(pt, pa)
                    if ang < best_ang:
                        best_ang = ang
        return best_ang

    active_trains = []
    pos_occupants = {p: [] for p in range(num_pos)}

    for name, info in sorted(trains.items(), key=lambda x: x[1]["start_track"]):
        s_track = info["start_track"]
        s_pos = track_to_pos[s_track]
        if dist_to_term[s_pos] == -1:
            continue
        in_junc = (pos_type[s_pos] == "JUNCTION")
        t_obj = {
            "name": name,
            "cat": info["cat"],
            "pos": s_pos,
            "ref_track": s_track,
            "junc_enter_time": 0 if in_junc else None,
            "junc_bearing": get_starting_junc_bearing(s_track) if in_junc else None,
            "min_time": dist_to_term[s_pos],
            "arrived": (s_pos == 0),
            "platform": None,
            "arrival_time": 0 if s_pos == 0 else None,
        }
        if s_pos != 0:
            pos_occupants[s_pos].append(t_obj)
        active_trains.append(t_obj)

    platform_counter = 1
    for t_obj in active_trains:
        if t_obj["arrived"]:
            t_obj["platform"] = platform_counter
            platform_counter += 1

    sec = 0
    max_sec = N * len(active_trains) + 50
    while sec <= max_sec:
        q_obj = next(t for t in active_trains if t["name"] == query_name)
        if q_obj["arrived"]:
            delay = q_obj["arrival_time"] - q_obj["min_time"]
            sys.stdout.write(f"{q_obj['platform']}P-{delay}sec")
            return

        sec += 1
        moved_this_sec = set()
        released_from_pos = set()
        terminus_entered_this_sec = False

        while True:
            candidates = []
            for t_obj in active_trains:
                if t_obj["arrived"] or t_obj["name"] in moved_this_sec:
                    continue
                cur_p = t_obj["pos"]
                if cur_p in released_from_pos:
                    continue

                d_cur = dist_to_term[cur_p]
                valid_nexts = []
                for nxt_p in pos_adj[cur_p]:
                    if dist_to_term[nxt_p] != d_cur - 1:
                        continue
                    if nxt_p == 0:
                        if not terminus_entered_this_sec:
                            valid_nexts.append(nxt_p)
                    elif pos_type[nxt_p] == "JUNCTION":
                        if len(pos_occupants[nxt_p]) < 2:
                            valid_nexts.append(nxt_p)
                    else:
                        if len(pos_occupants[nxt_p]) < 1:
                            valid_nexts.append(nxt_p)

                if not valid_nexts:
                    continue

                def nxt_sort_key(np):
                    is_empty = 0 if len(pos_occupants[np]) == 0 else 1
                    c_ang = round(get_connecting_angle(cur_p, np), 6)
                    min_tr = min(pos_tracks[np])
                    return (is_empty, c_ang, min_tr)

                best_nxt = min(valid_nexts, key=nxt_sort_key)
                candidates.append((t_obj, best_nxt))

            if not candidates:
                break

            def train_priority_key(item):
                t_obj, best_nxt = item
                cur_p = t_obj["pos"]
                cat = t_obj["cat"]
                if pos_type[cur_p] == "JUNCTION":
                    ent_t = t_obj["junc_enter_time"]
                    bearing = round(t_obj["junc_bearing"], 6)
                    return (cat, ent_t, bearing, t_obj["ref_track"])
                else:
                    bearing = round(get_entry_bearing(t_obj["ref_track"], best_nxt), 6)
                    return (cat, 0, bearing, t_obj["ref_track"])

            chosen_train, target_pos = min(candidates, key=train_priority_key)
            old_pos = chosen_train["pos"]

            pos_occupants[old_pos].remove(chosen_train)
            released_from_pos.add(old_pos)
            moved_this_sec.add(chosen_train["name"])

            chosen_train["pos"] = target_pos
            if target_pos == 0:
                chosen_train["arrived"] = True
                chosen_train["arrival_time"] = sec
                chosen_train["platform"] = platform_counter
                platform_counter += 1
                terminus_entered_this_sec = True
            else:
                pos_occupants[target_pos].append(chosen_train)
                if pos_type[target_pos] == "JUNCTION":
                    chosen_train["junc_enter_time"] = sec
                    chosen_train["junc_bearing"] = get_entry_bearing(chosen_train["ref_track"], target_pos)
                else:
                    chosen_train["ref_track"] = next(iter(pos_tracks[target_pos]))
                    chosen_train["junc_enter_time"] = None
                    chosen_train["junc_bearing"] = None

    sys.stdout.write("-1")

if __name__ == '__main__':
    solve()