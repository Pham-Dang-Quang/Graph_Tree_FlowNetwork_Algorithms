# Hướng dẫn sử dụng `graph.py`

Thư viện thuật toán đồ thị viết theo hướng hàm (functional), thao tác trực tiếp trên danh sách kề dạng dictionary của Python.

## Định dạng dữ liệu (`adj`)

```python
adj = {
    u: [(v, w), ...],
    ...
}
```

- **Kiểu dữ liệu:** `dict[hashable, list[tuple[hashable, int | float]]]`
- **Khóa (`u`):** mọi đỉnh trong đồ thị — bao gồm cả **đỉnh cô lập** và **đỉnh đích không có cung ra** (gán giá trị `[]`).
- **Giá trị:** danh sách các tuple `(đỉnh_kề, trọng_số)`.
- **Nhãn đỉnh:** kiểu bất kỳ có thể hash (`int`, `str`, `tuple`, ...). Cần so sánh được với nhau nếu dùng `neighbors()` hoặc `dijkstra()`.
- **Đồ thị vô hướng:** mỗi cạnh `(u, v, w)` phải xuất hiện ở cả `adj[u]` và `adj[v]` (khuyên `(u, u, w)` chỉ xuất hiện 1 lần). Nên dùng `build_adj` / `add_edge` để tự động đảm bảo điều này.

## Bắt đầu nhanh

```python
from graph import build_adj, dijkstra, hierholzer, edmonds_karp

# Tạo đồ thị có hướng, có trọng số (mặc định w=1 nếu không truyền)
adj = build_adj([("A", "B", 4), ("A", "C", 1), ("C", "B", 2)], directed=True)

dist, parent = dijkstra(adj, "A")
# dist   = {'A': 0, 'B': 3, 'C': 1}
# parent = {'A': None, 'B': 'C', 'C': 'A'}
```

## Bảng tra cứu hàm

| Nhóm | Hàm | Giá trị trả về |
|---|---|---|
| **Cơ bản** | `build_adj(edges=None, directed=False, default_weight=1)` | `dict` (`adj`) |
| | `add_edge(adj, u, v, w=1, directed=False)` | `adj` (sửa trực tiếp) |
| | `remove_edge(adj, u, v, directed=False)` | `adj` (sửa trực tiếp) |
| | `remove_vertex(adj, u)` | `adj` (sửa trực tiếp) |
| | `get_edges(adj, directed=False)` | `[(u, v, w), ...]` |
| | `in_degree(adj, u)`, `out_degree(adj, u)`, `degree(adj, u, directed=False)` | `int` |
| | `neighbors(adj, u)` | `[(v, w), ...]` đã sắp xếp |
| | `has_edge(adj, u, v)` | `bool` |
| | `num_edges(adj, directed=False)` | `int` |
| | `odd_vertices(adj, directed=False)` | `list` đỉnh bậc lẻ |
| **Duyệt đồ thị** | `dfs(adj, start)`, `bfs(adj, start)` | `list` thứ tự duyệt |
| **DSU** | `dsu_make(vertices)` | `dict` trạng thái DSU |
| | `dsu_find(dsu, u)` | đỉnh gốc |
| | `dsu_union(dsu, u, v)` | `bool` (đã gộp hay chưa) |
| | `dsu_is_connected(dsu, u, v)`, `dsu_component_size(dsu, u)` | `bool`, `int` |
| **Liên thông** | `tarjan_scc(adj)` | số TPLT mạnh (`int`) |
| | `count_connected_components(adj, directed=False)` | số TPLT / TPLT mạnh |
| | `count_weakly_connected_components(adj)` | số TPLT yếu |
| **Euler** | `is_euler_path_exist(adj, directed=False)` | `(bool, endpoints)` |
| | `hierholzer(adj, directed=False, init_vertex=None)` | `list` đường đi |
| **Hamilton** | `find_hamiltonian_path(adj, start=None)` | `list` đường đi |
| | `is_hamiltonian_path_exist(adj, start=None)` | `bool` |
| **Đường đi ngắn nhất** | `dijkstra(adj, start)` *(trọng số >= 0)* | `(dist, parent)` |
| | `floyd_warshall(adj, directed=False)` | `(dist, parent)` |
| | `reconstruct_floyd_warshall_path(u, v, parent)` | `list` đường đi |
| | `bellman_ford(adj, start, directed=False)` *(báo lỗi nếu có chu trình âm)* | `(dist, parent)` |
| **Cây & MST** | `is_tree(adj, directed=False)` | `bool` |
| | `tree_build_parent(adj, root)` | `{v: (parent, w)}` |
| | `tree_from_parent(parent)` | `(adj, root)` |
| | `kruskal_mst(adj)` *(vô hướng)* | `list` cạnh MST |
| **Luồng cực đại** | `is_flow_valid(adj, flow_edges, source, sink)` | `bool` |
| | `edmonds_karp(adj, source, sink)` *(cộng dồn cung song song)* | `(max_flow, cut_P)` |

## Lưu ý

- `dijkstra` và `bellman_ford` ném `ValueError` nếu `start` không tồn tại hoặc vi phạm điều kiện (trọng số âm / chu trình âm).
- `edmonds_karp` **cộng dồn** dung lượng của các cung song song cùng chiều `(u, v)`. Nếu cần dung lượng tối đa `1` mỗi cặp (ví dụ bài toán cặp ghép), hãy loại trùng cạnh trước khi thêm.
- `find_hamiltonian_path` dùng quay lui (backtracking), phù hợp với đồ thị nhỏ.

## Chạy kiểm thử

```powershell
python graph.py
```
