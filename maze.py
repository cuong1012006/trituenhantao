"""Greedy Best-First Search và BFS trên cùng mê cung hữu hạn."""
from collections import deque
import runtime
import heapq
import json
from numbers import Integral
from pathlib import Path
import random
from statistics import median, quantiles
from time import perf_counter

ROOT = Path(__file__).resolve().parent
MAX_ROWS = MAX_COLS = 100
METHODS = {
    'greedy': 'Greedy · khoảng cách theo đường đi',
    'manhattan': 'Greedy · Manhattan',
    'bfs': 'BFS',
}
DETOUR_GRID = [[int(cell) for cell in row] for row in (
    '0000000000',
    '0010000100',
    '0101010000',
    '1000110001',
    '1000010000',
    '0000010011',
    '0100111000',
    '0110100000',
    '1001010000',
    '0100010100',
)]

def validate_grid(grid, start, goal):
    if len(grid) == 0 or len(grid[0]) == 0:
        raise ValueError('Mê cung không được rỗng.')
    rows, cols = len(grid), len(grid[0])
    if rows > MAX_ROWS or cols > MAX_COLS:
        raise ValueError(f'Mê cung tối đa {MAX_ROWS} hàng × {MAX_COLS} cột.')
    if any(len(row) != cols for row in grid):
        raise ValueError('Các hàng phải có cùng số cột.')
    if any(cell not in (0, 1) for row in grid for cell in row):
        raise ValueError('Mê cung chỉ chứa 0 (đường) và 1 (tường).')
    for label, (row, col) in [('Điểm đầu', start), ('Đích', goal)]:
        if (not isinstance(row, Integral) or not isinstance(col, Integral)
                or not (0 <= row < rows and 0 <= col < cols) or grid[row][col] == 1):
            raise ValueError(f'{label} phải nằm trên một ô đi được trong mê cung.')


def neighbors(grid, position):
    row, col = position
    for r, c in ((row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)):
        if 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] == 0:
            yield r, c


def manhattan(position, goal):
    return abs(position[0] - goal[0]) + abs(position[1] - goal[1])


def distances_from_goal(grid, goal):
    """BFS từ đích để tính số bước ngắn nhất tới đích qua ô 0."""
    distances = {goal: 0}
    queue = deque([goal])
    while queue:
        current = queue.popleft()
        for nxt in neighbors(grid, current):
            if nxt not in distances:
                distances[nxt] = distances[current] + 1
                queue.append(nxt)
    return distances


def reconstruct_path(parent, goal):
    path = []
    current = goal
    while current is not None:
        path.append(current)
        current = parent[current]
    return path[::-1]


def search(grid, start, goal, method='greedy'):
    """Tìm đường và ghi riêng công lập bảng cùng số ô lấy ra khi tìm kiếm."""
    if method not in METHODS:
        raise ValueError(f'method phải thuộc {", ".join(METHODS)}.')
    start, goal = tuple(start), tuple(goal)
    validate_grid(grid, start, goal)
    begin = perf_counter()
    distances = distances_from_goal(grid, goal) if method == 'greedy' else {}
    prep_ms = (perf_counter() - begin) * 1000 if method == 'greedy' else 0.0
    if method == 'greedy' and start not in distances:
        return {'found': False, 'steps': None, 'expanded': 0, 'expanded_order': [],
                'prep_cells': len(distances), 'prep_ms': prep_ms, 'time_ms': prep_ms, 'path': []}

    def h(position):
        return distances[position] if method == 'greedy' else manhattan(position, goal)

    use_heap = method != 'bfs'
    queue = [(h(start), start)] if use_heap else deque([start])
    parent = {start: None}
    expanded = []
    path = []
    while queue:
        current = heapq.heappop(queue)[1] if use_heap else queue.popleft()
        expanded.append(current)
        if current == goal:
            path = reconstruct_path(parent, goal)
            break
        for nxt in neighbors(grid, current):
            if nxt not in parent:
                parent[nxt] = current
                if use_heap:
                    heapq.heappush(queue, (h(nxt), nxt))
                else:
                    queue.append(nxt)
    return {'found': bool(path), 'steps': len(path)-1 if path else None,
            'expanded': len(expanded), 'expanded_order': expanded, 'prep_cells': len(distances),
            'prep_ms': prep_ms, 'time_ms': (perf_counter()-begin)*1000, 'path': path}

def make_grid(size, seed):
    rng = random.Random(seed)
    grid = [[int(rng.random() < .28) for _ in range(size)] for _ in range(size)]
    grid[0][0] = grid[-1][-1] = 0
    return grid


def benchmark_random_grids():
    """So sánh ba chế độ trên 20 lưới cho mỗi kích thước, giữ cả ca bị chặn."""
    rows = []
    for size in (10, 25, 50, 100):
        reachable = []
        for seed in range(42, 62):
            grid = make_grid(size, seed)
            start, goal = (0, 0), (size-1, size-1)
            runs = {method: search(grid, start, goal, method) for method in METHODS}
            assert len({run['found'] for run in runs.values()}) == 1
            for run in runs.values():
                path = run['path']
                if path:
                    assert path[0] == start and path[-1] == goal
                    assert all(grid[r][c] == 0 for r, c in path)
                    assert all(manhattan(a, b) == 1 for a, b in zip(path, path[1:]))
            if runs['bfs']['found']:
                shortest = runs['bfs']['steps']
                assert runs['greedy']['steps'] == shortest
                assert runs['manhattan']['steps'] >= shortest
                reachable.append(runs)
        for method in METHODS:
            samples = [runs[method] for runs in reachable]
            rows.append({
                'size': size, 'total': 20, 'reachable': len(samples), 'method': method,
                'median_expanded': median(r['expanded'] for r in samples),
                'median_prep': median(r['prep_cells'] for r in samples),
                'median_total_cells': median(r['prep_cells'] + r['expanded'] for r in samples),
                'median_time_ms': median(r['time_ms'] for r in samples),
                'longer_than_bfs': sum(runs[method]['steps'] > runs['bfs']['steps']
                                      for runs in reachable),
            })
    return rows


def illustrative_cases():
    # Chọn seed đầu tiên có đường đi cho từng kích thước; không chọn theo kết quả Greedy.
    cases = []
    for name, size in [('small',10),('medium',25),('large',50)]:
        for seed in range(42,1042):
            grid = make_grid(size,seed)
            if search(grid,(0,0),(size-1,size-1),'bfs')['found']:
                cases.append((f'{name}_seed{seed}',grid))
                break
        else:
            raise RuntimeError('Không tạo được mê cung có đường đi')
    return cases


def benchmark_timing(cases):
    """Đo 300 lượt cho mỗi phương pháp sau 12 lượt làm nóng."""
    warmup, repetitions = 12, 300
    methods = tuple(METHODS)
    rows = []
    for name, grid in cases:
        start, goal = (0, 0), (len(grid)-1, len(grid[0])-1)
        samples = {method: [] for method in methods}
        for index in range(warmup + repetitions):
            offset = index % len(methods)
            for method in methods[offset:] + methods[:offset]:
                result = search(grid, start, goal, method)
                if index >= warmup:
                    samples[method].append((result['prep_ms'], result['time_ms']))
        for method, pairs in samples.items():
            preparation, total = zip(*pairs)
            q1, _, q3 = quantiles(total, n=4, method='inclusive')
            rows.append({
                'case': name, 'size': len(grid), 'method': method,
                'warmup': warmup, 'repetitions': repetitions,
                'median_prep_ms': median(preparation), 'median_time_ms': median(total),
                'total_p25_ms': q1, 'total_p75_ms': q3,
            })
    return rows


def save_path_comparison(grid, destination):
    import matplotlib.pyplot as plt
    start, goal = (0, 0), (len(grid)-1, len(grid[0])-1)
    titles = {'greedy': 'Greedy + D', 'manhattan': 'Greedy Manhattan', 'bfs': 'BFS'}
    fig, axes = plt.subplots(1, len(METHODS), figsize=(11, 3.8))
    for ax, method in zip(axes, METHODS):
        result = search(grid, start, goal, method)
        ax.imshow(grid, cmap='binary', vmin=0, vmax=1)
        if result['path']:
            y, x = zip(*result['path'])
            ax.plot(x, y, color='#e76f51', linewidth=2.2)
        for (r, c), name, color in ((start, 'S', '#21684f'), (goal, 'G', '#3a5eab')):
            ax.scatter(c, r, color=color, s=78, zorder=3)
            ax.text(c, r, name, color='white', weight='bold', fontsize=7,
                    ha='center', va='center', zorder=4)
        ax.set_title(f"{titles[method]}\n{result['steps']} bước", fontsize=12)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(destination, dpi=180, bbox_inches='tight')
    plt.close(fig)


def run_experiments():
    out = ROOT / 'results'
    out.mkdir(exist_ok=True)
    cases = illustrative_cases()
    (out/'maze_timing.json').write_text(
        json.dumps(benchmark_timing(cases), indent=2), encoding='utf-8')
    cases += [('blocked', [[0,1,0],[1,1,0],[0,0,0]]), ('single', [[0]])]
    records = []
    for name, grid in cases:
        for method in METHODS:
            result = search(grid, (0,0), (len(grid)-1,len(grid[0])-1), method)
            # Kiểm tra đường đi thực sự liên thông, không xuyên tường.
            path = result['path']
            if path:
                assert path[0] == (0,0) and path[-1] == (len(grid)-1,len(grid[0])-1)
                assert all(grid[r][c] == 0 for r,c in path)
                assert all(abs(a[0]-b[0])+abs(a[1]-b[1]) == 1 for a,b in zip(path,path[1:]))
            records.append({'case':name, 'size':len(grid), 'method':method, **result})
        route, manhattan_result, bfs_result = records[-len(METHODS):]
        assert route['found'] == manhattan_result['found'] == bfs_result['found']
        if records[-1]['found']:
            assert route['steps'] == bfs_result['steps']
            assert bfs_result['steps'] <= manhattan_result['steps']
    (out/'maze_results.json').write_text(json.dumps(records, indent=2), encoding='utf-8')
    (out/'maze_benchmark.json').write_text(
        json.dumps(benchmark_random_grids(), indent=2), encoding='utf-8')
    import matplotlib
    matplotlib.use('Agg')
    save_path_comparison(cases[1][1], out/'maze_paths.png')
    save_path_comparison(DETOUR_GRID, out/'maze_detour.png')
    print('Đã lưu kết quả mê cung vào results/')

if __name__ == '__main__':
    import sys
    sys.path.insert(0,str(ROOT/'.deps'))
    run_experiments()
