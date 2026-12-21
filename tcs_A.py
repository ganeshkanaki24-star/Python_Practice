import sys

def solve():
    input_data = sys.stdin.read().splitlines()
    if not input_data:
        return
    
    n = int(input_data[0].strip())
    
    # Priorities: EMERGENCY (4) > INSPECTION (3) > LANDING (2) > TAKEOFF (1) > RESERVED (0)
    PRIORITY = {
        "EMERGENCY": 4,
        "INSPECTION": 3,
        "LAND": 2,
        "TAKEOFF": 1,
        "RESERVE": 0
    }
    
    STATE_MAP = {
        "EMERGENCY": "EMERGENCY",
        "INSPECTION": "INSPECTION",
        "LAND": "LANDING",
        "TAKEOFF": "TAKEOFF",
        "RESERVE": "RESERVED"
    }
    
    # Command processing order at same timestamp: CANCEL, BLOCK, EMERGENCY, LAND, TAKEOFF, RESERVE
    CMD_ORDER = {
        "CANCEL": 0,
        "BLOCK": 1,
        "EMERGENCY": 2,
        "LAND": 3,
        "TAKEOFF": 4,
        "RESERVE": 5
    }
    
    commands_by_time = {}
    queries_by_time = {}
    all_times = set()
    
    for idx in range(1, n + 1):
        line = input_data[idx].strip()
        if not line:
            continue
        parts = line.split()
        cmd = parts[0]
        
        if cmd == "T":
            t = int(parts[1])
            queries_by_time.setdefault(t, []).append(idx)
            all_times.add(t)
        elif cmd == "CANCEL":
            t = int(parts[1])
            op_id = parts[2]
            commands_by_time.setdefault(t, []).append((CMD_ORDER[cmd], idx, cmd, op_id, 0))
            all_times.add(t)
        elif cmd == "BLOCK":
            t = int(parts[1])
            dur = int(parts[2])
            commands_by_time.setdefault(t, []).append((CMD_ORDER[cmd], idx, cmd, None, dur))
            all_times.add(t)
        else:
            t = int(parts[1])
            op_id = parts[2]
            dur = int(parts[3])
            commands_by_time.setdefault(t, []).append((CMD_ORDER[cmd], idx, cmd, op_id, dur))
            all_times.add(t)
            
    waiting_queue = []
    running_op = None
    block_end_time = -1
    next_insp_order = 0
    
    def get_highest_waiting():
        if not waiting_queue:
            return None
        best_idx = 0
        for i in range(1, len(waiting_queue)):
            if (waiting_queue[i][0] > waiting_queue[best_idx][0] or 
                (waiting_queue[i][0] == waiting_queue[best_idx][0] and waiting_queue[i][1] < waiting_queue[best_idx][1])):
                best_idx = i
        return waiting_queue.pop(best_idx)
        
    def peek_highest_waiting():
        if not waiting_queue:
            return None
        best = waiting_queue[0]
        for op in waiting_queue[1:]:
            if op[0] > best[0] or (op[0] == best[0] and op[1] < best[1]):
                best = op
        return best

    current_time = 0
    results = []
    
    while True:
        if not all_times and running_op is None and not waiting_queue and current_time >= block_end_time:
            break
            
        # Step A: Completions and Block Endings
        if block_end_time == current_time:
            block_end_time = -1
            
        if running_op is not None and running_op[4] == 0:
            completed_type = running_op[2]
            running_op = None
            if completed_type in ("LAND", "EMERGENCY"):
                waiting_queue.append([PRIORITY["INSPECTION"], (1, next_insp_order), "INSPECTION", f"INSP_{next_insp_order}", 2])
                next_insp_order += 1
                
        if running_op is None:
            is_blocked = (current_time < block_end_time)
            if is_blocked:
                best = peek_highest_waiting()
                if best is not None and best[2] == "EMERGENCY":
                    running_op = get_highest_waiting()
            else:
                if waiting_queue:
                    running_op = get_highest_waiting()
                    
        # Step B: Process commands in order (CANCEL, BLOCK, EMERGENCY, LAND, TAKEOFF, RESERVE)
        if current_time in commands_by_time:
            cmds = sorted(commands_by_time[current_time], key=lambda x: (x[0], x[1]))
            for _, orig_idx, cmd, op_id, dur in cmds:
                if cmd == "CANCEL":
                    if running_op is not None and running_op[2] != "INSPECTION" and running_op[3] == op_id:
                        running_op = None
                    else:
                        for i in range(len(waiting_queue)):
                            if waiting_queue[i][2] != "INSPECTION" and waiting_queue[i][3] == op_id:
                                waiting_queue.pop(i)
                                break
                elif cmd == "BLOCK":
                    new_end = current_time + dur
                    if new_end > block_end_time:
                        block_end_time = new_end
                    if running_op is not None and running_op[2] != "EMERGENCY":
                        waiting_queue.append(running_op)
                        running_op = None
                elif cmd == "EMERGENCY":
                    new_op = [PRIORITY["EMERGENCY"], (0, orig_idx), "EMERGENCY", op_id, dur]
                    if running_op is not None and running_op[2] != "EMERGENCY":
                        waiting_queue.append(running_op)
                        running_op = new_op
                    else:
                        waiting_queue.append(new_op)
                else:
                    new_op = [PRIORITY[cmd], (0, orig_idx), cmd, op_id, dur]
                    waiting_queue.append(new_op)
                    
            if running_op is None:
                is_blocked = (current_time < block_end_time)
                if is_blocked:
                    best = peek_highest_waiting()
                    if best is not None and best[2] == "EMERGENCY":
                        running_op = get_highest_waiting()
                else:
                    if waiting_queue:
                        running_op = get_highest_waiting()
                        
        # Step C: Answer all T queries at this timestamp
        if current_time in queries_by_time:
            if running_op is not None:
                state = STATE_MAP[running_op[2]]
            elif current_time < block_end_time:
                state = "BLOCKED"
            else:
                state = "FREE"
                
            ans = "2" if state in ("FREE", "RESERVED", "LANDING", "TAKEOFF") else "3"
            for _ in queries_by_time[current_time]:
                results.append(ans)
                
        all_times.discard(current_time)
        
        if running_op is not None:
            running_op[4] -= 1
            
        current_time += 1

    sys.stdout.write("\n".join(results))

if __name__ == "__main__":
    solve()