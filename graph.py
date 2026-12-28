from collections import Counter, deque
import heapq


# =========== ĐỒ THỊ (CƠ BẢN) ===========

def build_adj(edges=None, directed=False, default_weight=1):
  """Build an adjacency list dict {u: [(v, w), ...]} from an edge list."""
  adj = {}
  if edges:
    for edge in edges:
      u, v = edge[0], edge[1]
      w = edge[2] if len(edge) > 2 else default_weight
      add_edge(adj, u, v, w, directed=directed)
  return adj


def add_edge(adj, u, v, w=1, directed=False):
  """Add edge (u, v, w) to adjacency list adj."""
  adj.setdefault(u, []).append((v, w))
  if not directed:
    if u != v:
      adj.setdefault(v, []).append((u, w))
  else:
    adj.setdefault(v, [])
  return adj


def remove_vertex(adj, u):
  """Remove vertex u and all its incident edges from adj."""
  adj.pop(u, None)
  for v, nbrs in adj.items():
    adj[v] = [e for e in nbrs if e[0] != u]
  return adj


def remove_edge(adj, u, v, directed=False):
  """Remove all edges between u and v from adj."""
  if u in adj:
    adj[u] = [e for e in adj[u] if e[0] != v]
  if not directed and v in adj:
    adj[v] = [e for e in adj[v] if e[0] != u]
  return adj


def get_edges(adj, directed=False):
  """Extract edge list [(u, v, w), ...] from adj without duplicating undirected edges."""
  edges = []
  if directed:
    for u, nbrs in adj.items():
      for v, w in nbrs:
        edges.append((u, v, w))
  else:
    visited = set()
    for u, nbrs in adj.items():
      for v, w in nbrs:
        if v not in visited:
          edges.append((u, v, w))
      visited.add(u)
  return edges


def in_degree(adj, u):
  """In-degree of vertex u in a directed graph."""
  return sum(1 for nbrs in adj.values() for v, _ in nbrs if v == u)


def out_degree(adj, u):
  """Out-degree of vertex u in a directed graph."""
  return len(adj[u])


def degree(adj, u, directed=False):
  """Degree of vertex u (in + out for directed graphs)."""
  if not directed:
    return len(adj[u])
  return in_degree(adj, u) + out_degree(adj, u)


def neighbors(adj, u):
  """Sorted list of (neighbor, weight) tuples for vertex u."""
  return sorted(adj.get(u, []), key=lambda t: t[0])


def has_edge(adj, u, v):
  """Check if edge (u, v) exists in adj."""
  return any(nbr == v for nbr, _ in adj.get(u, []))


def num_edges(adj, directed=False):
  """Total number of edges in adj."""
  return len(get_edges(adj, directed=directed))


def odd_vertices(adj, directed=False):
  """List of vertices with odd total degree."""
  return [u for u in adj if degree(adj, u, directed=directed) % 2 == 1]


# =========== DUYỆT ĐỒ THỊ ===========

def dfs(adj, start):
  """Iterative DFS traversal order starting from start."""
  if start not in adj:
    raise ValueError(f"Initial vertex `{start}` does not exist.")
  stack = [start]
  visited = set()
  order = []
  while stack:
    curr = stack.pop()
    if curr in visited:
      continue
    visited.add(curr)
    order.append(curr)
    stack.extend(v for v, _ in adj[curr])
  return order


def bfs(adj, start):
  """BFS traversal order starting from start."""
  if start not in adj:
    raise ValueError(f"Initial vertex `{start}` does not exist.")
  queue = deque([start])
  visited = set()
  order = []
  while queue:
    curr = queue.popleft()
    if curr in visited:
      continue
    visited.add(curr)
    order.append(curr)
    queue.extend(v for v, _ in adj[curr])
  return order


# =========== DISJOINT SET UNION (DSU) ===========

def dsu_make(vertices):
  """Create a DSU state dictionary for the given vertices."""
  parent = {v: v for v in vertices}
  size = {v: 1 for v in parent}
  return {"parent": parent, "size": size, "n_components": len(parent)}


def dsu_find(dsu, u):
  """Find root representative of u with path compression."""
  parent = dsu["parent"]
  if parent[u] != u:
    parent[u] = dsu_find(dsu, parent[u])
  return parent[u]


def dsu_union(dsu, u, v):
  """Union the sets containing u and v. Returns True if merged."""
  ru, rv = dsu_find(dsu, u), dsu_find(dsu, v)
  if ru == rv:
    return False
  size = dsu["size"]
  if size[ru] > size[rv]:
    ru, rv = rv, ru
  dsu["parent"][ru] = rv
  size[rv] += size[ru]
  size.pop(ru, None)
  dsu["n_components"] -= 1
  return True


def dsu_is_connected(dsu, u, v):
  return dsu_find(dsu, u) == dsu_find(dsu, v)


def dsu_component_size(dsu, u):
  return dsu["size"][dsu_find(dsu, u)]


# =========== ĐẾM THÀNH PHẦN LIÊN THÔNG ===========

def tarjan_scc(adj):
  """Count strongly connected components in a directed graph using Tarjan's algorithm."""
  disc = {}
  low = {}
  stack = []
  on_stack = set()
  time = 0
  count = 0

  def _dfs(u):
    nonlocal time, count
    disc[u] = low[u] = time
    time += 1
    stack.append(u)
    on_stack.add(u)

    for v, _ in adj[u]:
      if v not in disc:
        _dfs(v)
        low[u] = min(low[u], low[v])
      elif v in on_stack:
        low[u] = min(low[u], disc[v])

    if low[u] == disc[u]:
      count += 1
      while True:
        node = stack.pop()
        on_stack.remove(node)
        if node == u:
          break

  for u in adj:
    if u not in disc:
      _dfs(u)

  return count


def count_connected_components(adj, directed=False):
  """Count connected components (SCCs if directed, CCs via DSU if undirected)."""
  if directed:
    return tarjan_scc(adj)
  dsu = dsu_make(adj.keys())
  for u, v, _ in get_edges(adj, directed=False):
    dsu_union(dsu, u, v)
  return dsu["n_components"]


def count_weakly_connected_components(adj):
  """Count weakly connected components treating all edges as undirected."""
  dsu = dsu_make(adj.keys())
  for u, nbrs in adj.items():
    for v, _ in nbrs:
      dsu_union(dsu, u, v)
  return dsu["n_components"]


# =========== ĐƯỜNG ĐI / CHU TRÌNH EULER ===========

def is_euler_path_exist(adj, directed=False):
  """Check if an Eulerian path or circuit exists. Returns (exists, endpoints)."""
  isolated = []
  odd = []
  for u in adj:
    if degree(adj, u, directed=directed) == 0:
      isolated.append(u)
    if directed and in_degree(adj, u) != out_degree(adj, u):
      odd.append(u)
    elif not directed and degree(adj, u, directed=False) % 2 != 0:
      odd.append(u)

  if len(odd) not in (0, 2):
    return False, []

  if directed and len(odd) == 2:
    a = out_degree(adj, odd[0]) - in_degree(adj, odd[0])
    b = out_degree(adj, odd[1]) - in_degree(adj, odd[1])
    if not (a in (1, -1) and b in (1, -1) and a != b):
      return False, []
    if a == -1 and b == 1:
      odd[0], odd[1] = odd[1], odd[0]

  if count_weakly_connected_components(adj) - len(isolated) != 1:
    return False, []

  return True, [] if len(odd) == 0 else odd


def hierholzer(adj, directed=False, init_vertex=None):
  """Find an Eulerian path or circuit using Hierholzer's algorithm."""
  exists, init_vertices = is_euler_path_exist(adj, directed=directed)
  if not exists:
    return []

  if init_vertices:
    start = init_vertices[0]
  else:
    start = (
        next((u for u, nbrs in adj.items() if nbrs), None)
        if init_vertex is None
        else init_vertex
    )
    if start is None:
      return []

  unused = {u: [v for v, _ in nbrs] for u, nbrs in adj.items()}
  stack = [start]
  path = []

  while stack:
    curr = stack[-1]
    if unused[curr]:
      nxt = unused[curr].pop()
      stack.append(nxt)
      if not directed and curr != nxt:
        unused[nxt].remove(curr)
    else:
      path.append(stack.pop())

  return path[::-1]


# =========== ĐƯỜNG ĐI HAMILTON ===========

def find_hamiltonian_path(adj, start=None):
  """Find a Hamiltonian path (visiting every vertex once) via backtracking.

  If `start` is given, the path must begin at `start`. Returns [] if none exists.
  """
  n = len(adj)
  if n == 0:
    return []
  if start is not None and start not in adj:
    raise ValueError(f"`{start}` vertex does not exist in graph.")
  if n == 1:
    return [next(iter(adj))]
  if count_weakly_connected_components(adj) > 1:
    return []

  # Deduplicate neighbors and ignore self-loops for backtracking
  simple_nbrs = {
      u: list(dict.fromkeys(v for v, _ in nbrs if v != u))
      for u, nbrs in adj.items()
  }

  candidates = [start] if start is not None else list(adj.keys())
  for src in candidates:
    path = [src]
    visited = {src}

    def _backtrack(u):
      if len(path) == n:
        return True
      for v in simple_nbrs[u]:
        if v not in visited:
          visited.add(v)
          path.append(v)
          if _backtrack(v):
            return True
          path.pop()
          visited.remove(v)
      return False

    if _backtrack(src):
      return path

  return []


def is_hamiltonian_path_exist(adj, start=None):
  """Check if a Hamiltonian path exists in adj (optionally starting from `start`)."""
  return len(find_hamiltonian_path(adj, start=start)) > 0


# =========== ĐƯỜNG ĐI NGẮN NHẤT ===========

def dijkstra(adj, start):
  """Single-source shortest paths for non-negative edge weights."""
  if start not in adj:
    raise ValueError(f"`{start}` vertex does not exist in graph.")

  pq = [(0, start)]
  dist = {u: float("inf") for u in adj}
  dist[start] = 0
  parent = {u: None for u in adj}

  while pq:
    d, u = heapq.heappop(pq)
    if d > dist[u]:
      continue
    for v, w in adj[u]:
      if w < 0:
        raise ValueError("Dijkstra does not support negative weights. Aborted.")
      if dist[v] > d + w:
        dist[v] = d + w
        parent[v] = u
        heapq.heappush(pq, (dist[v], v))

  return dist, parent


def floyd_warshall(adj, directed=False):
  """All-pairs shortest paths returning (dist, parent) nested dicts."""
  inf = float("inf")
  dist = {u: {} for u in adj}
  parent = {u: {} for u in adj}

  for i in adj:
    dist[i][i] = 0
    parent[i][i] = None

  for u, v, w in get_edges(adj, directed=directed):
    if w < dist[u].get(v, inf):
      dist[u][v] = w
      parent[u][v] = u
    if not directed and w < dist[v].get(u, inf):
      dist[v][u] = w
      parent[v][u] = v

  def get_dist(i, j):
    return dist.get(i, {}).get(j, inf)

  for k in adj:
    for i in adj:
      for j in adj:
        if get_dist(i, k) + get_dist(k, j) < get_dist(i, j):
          dist[i][j] = dist[i][k] + dist[k][j]
          parent[i][j] = parent[k][j]

  return dist, parent


def reconstruct_floyd_warshall_path(u, v, parent):
  """Reconstruct shortest path from u to v using the Floyd-Warshall parent dict."""
  if u == v:
    return [u]
  if u not in parent or v not in parent[u]:
    return []
  path = [v]
  while v != u:
    v = parent[u][v]
    path.append(v)
  return path[::-1]


def bellman_ford(adj, start, directed=False):
  """Single-source shortest paths supporting negative weights and cycle detection."""
  if start not in adj:
    raise ValueError(f"`{start}` vertex does not exist in graph.")

  inf = float("inf")
  dist = {u: inf for u in adj}
  parent = {u: None for u in adj}
  dist[start] = 0

  edges = get_edges(adj, directed=directed)
  if not directed:
    edges = edges + [(v, u, w) for u, v, w in edges]

  for _ in range(len(adj) - 1):
    updated = False
    for u, v, w in edges:
      if dist[u] != inf and dist[v] > dist[u] + w:
        dist[v] = dist[u] + w
        parent[v] = u
        updated = True
    if not updated:
      break

  for u, v, w in edges:
    if dist[u] != inf and dist[v] > dist[u] + w:
      raise ValueError("Negative cycle detected")

  return dist, parent


# =========== CÂY & CÂY KHUNG NHỎ NHẤT ===========

def is_tree(adj, directed=False):
  """Check whether an adjacency list represents a valid undirected tree."""
  if directed or not adj:
    return False
  return (
      num_edges(adj, directed=False) == len(adj) - 1
      and count_connected_components(adj, directed=False) == 1
  )


def tree_from_parent(parent):
  """Convert a parent dict {v: (parent, w)} into (adj, root)."""
  roots = [k for k, v in parent.items() if v[0] is None]
  if len(roots) != 1:
    raise ValueError("Invalid root")

  root = roots[0]
  adj = {k: [] for k in parent}
  for k, (p, w) in parent.items():
    if p is not None:
      adj[k].append((p, w))
      adj[p].append((k, w))
  return adj, root


def tree_build_parent(adj, root):
  """Build a parent dict {v: (parent, w)} for a tree rooted at root."""
  if root not in adj:
    raise ValueError(f"Root `{root}` does not exist.")
  parent = {root: (None, 0)}
  stack = [root]
  while stack:
    curr = stack.pop()
    for v, w in adj[curr]:
      if v not in parent:
        parent[v] = (curr, w)
        stack.append(v)
  return parent


def kruskal_mst(adj):
  """Compute Minimum Spanning Tree edges [(u, v, w), ...] for an undirected graph."""
  mst = []
  edges = sorted(get_edges(adj, directed=False), key=lambda e: e[2])
  dsu = dsu_make(adj.keys())
  for u, v, w in edges:
    if not dsu_is_connected(dsu, u, v):
      mst.append((u, v, w))
      dsu_union(dsu, u, v)
  return mst


# =========== MẠNG LUỒNG (MAX-FLOW) ===========

def _build_capacity(adj):
  cap = {u: {} for u in adj}
  for u, nbrs in adj.items():
    for v, w in nbrs:
      if w < 0:
        raise ValueError("Capacity must be non-negative.")
      cap.setdefault(v, {})
      cap[u][v] = cap[u].get(v, 0) + w
  return cap


def is_flow_valid(adj, flow_edges, source, sink):
  """Validate capacity constraints and flow conservation for a given flow."""
  if source == sink:
    raise ValueError("Source and sink must be different.")
  cap = _build_capacity(adj)
  if source not in cap or sink not in cap:
    raise ValueError("Source and sink must exist in the flow network.")

  flow = {}
  for u, v, w in flow_edges:
    flow.setdefault(u, {})[v] = w
    if u not in cap or v not in cap[u]:
      return False
    if not (0 <= flow[u][v] <= cap[u][v]):
      return False

  for vertex in flow:
    if vertex == source or vertex == sink:
      continue
    incoming_sum = sum(flow.get(u, {}).get(vertex, 0) for u in flow)
    outgoing_sum = sum(flow.get(vertex, {}).values())
    if incoming_sum != outgoing_sum:
      return False
  return True


def edmonds_karp(adj, source, sink):
  """Compute max flow and min-cut set P using Edmonds-Karp (BFS on residual graph)."""
  if source == sink:
    raise ValueError("Source and sink must be different.")
  cap = _build_capacity(adj)
  if source not in cap or sink not in cap:
    raise ValueError("Source and sink must exist in the flow network.")

  residual = {u: dict(nbrs) for u, nbrs in cap.items()}
  for u, nbrs in cap.items():
    for v in nbrs:
      residual[v].setdefault(u, 0)

  max_flow = 0
  while True:
    parent = {source: None}
    queue = deque([source])
    while queue and sink not in parent:
      u = queue.popleft()
      for v, c in residual[u].items():
        if c > 0 and v not in parent:
          parent[v] = u
          queue.append(v)

    if sink not in parent:
      return max_flow, set(parent.keys())

    # Find bottleneck capacity
    delta = float("inf")
    v = sink
    while v != source:
      u = parent[v]
      delta = min(delta, residual[u][v])
      v = u

    # Augment residual capacities
    v = sink
    while v != source:
      u = parent[v]
      residual[u][v] -= delta
      residual[v][u] += delta
      v = u

    max_flow += delta


# =========== KIỂM THỬ ===========

if __name__ == "__main__":
  passed = 0
  total = 0

  def check(name, actual, expected):
    global passed, total
    total += 1
    if actual == expected:
      passed += 1
      print(f"[AC] {name}")
    else:
      print(f"[WA] {name} | expected={expected!r}, got={actual!r}")

  def check_raises(name, fn, exc_type=ValueError):
    global passed, total
    total += 1
    try:
      res = fn()
      print(f"[WA] {name} | expected {exc_type.__name__}, got {res!r}")
    except exc_type:
      passed += 1
      print(f"[AC] {name}")
    except Exception as e:
      print(f"[WA] {name} | expected {exc_type.__name__}, got {type(e).__name__}: {e}")

  # 1. Undirected Graph basics
  ug = build_adj([(0, 1), (1, 2), (2, 0), (1, 3), (3, 4), (4, 1)], directed=False)
  check("UG num_edges", num_edges(ug, directed=False), 6)
  check("UG degree(1)", degree(ug, 1, directed=False), 4)
  check("UG neighbors(1)", neighbors(ug, 1), [(0, 1), (2, 1), (3, 1), (4, 1)])
  check("UG has_edge(0, 2)", has_edge(ug, 0, 2), True)
  check("UG has_edge(0, 4)", has_edge(ug, 0, 4), False)
  check("UG odd_vertices", odd_vertices(ug, directed=False), [])
  check("UG CC", count_connected_components(ug, directed=False), 1)
  check("UG Euler circuit", is_euler_path_exist(ug, directed=False), (True, []))

  remove_edge(ug, 0, 2, directed=False)
  check("UG after remove_edge(0, 2) num_edges", num_edges(ug, directed=False), 5)
  check("UG after remove_edge(0, 2) has_edge(0, 2)", has_edge(ug, 0, 2), False)
  ok, ends = is_euler_path_exist(ug, directed=False)
  check("UG Euler path exists", ok, True)
  check("UG Euler path endpoints", sorted(ends), [0, 2])

  # 2. Traversal
  check("UG dfs(0)", dfs(ug, 0), [0, 1, 4, 3, 2])
  check("UG bfs(0)", bfs(ug, 0), [0, 1, 2, 3, 4])

  # 3. Disconnected / Directed basics
  ug_disc = build_adj([(0, 1), (2, 3)], directed=False)
  check("UG disconnected CC", count_connected_components(ug_disc, directed=False), 2)
  check("UG disconnected Euler", is_euler_path_exist(ug_disc, directed=False), (False, []))

  dg_cycle = build_adj([(0, 1), (1, 2), (2, 0), (1, 3), (3, 1)], directed=True)
  check("DG cycle num_edges", num_edges(dg_cycle, directed=True), 5)
  check("DG cycle in_degree(1)", in_degree(dg_cycle, 1), 2)
  check("DG cycle out_degree(1)", out_degree(dg_cycle, 1), 2)
  check("DG cycle degree(1)", degree(dg_cycle, 1, directed=True), 4)
  check("DG cycle SCC", count_connected_components(dg_cycle, directed=True), 1)
  check("DG cycle Euler circuit", is_euler_path_exist(dg_cycle, directed=True), (True, []))

  dg_path = build_adj([(0, 1), (1, 2)], directed=True)
  check("DG path SCC", count_connected_components(dg_path, directed=True), 3)
  check("DG path Euler path", is_euler_path_exist(dg_path, directed=True), (True, [0, 2]))

  dg_path_rev = build_adj([(1, 2), (0, 1)], directed=True)
  check("DG path reversed endpoints", is_euler_path_exist(dg_path_rev, directed=True), (True, [0, 2]))

  check("DG unbalanced Euler", is_euler_path_exist(build_adj([(0, 2), (1, 2)], directed=True), directed=True), (False, []))
  check("DG parallel unbalanced Euler", is_euler_path_exist(build_adj([(0, 1), (0, 1)], directed=True), directed=True), (False, []))

  dg_iso = build_adj([(0, 1), (1, 2), (2, 3)], directed=True)
  remove_edge(dg_iso, 2, 3, directed=True)
  check("DG isolated vertex Euler path", is_euler_path_exist(dg_iso, directed=True), (True, [0, 2]))

  # 4. Hierholzer
  def verify_euler(adj, directed, path, expect_exists, expect_circuit=False, expected_ends=None):
    edges = get_edges(adj, directed=directed)
    if not expect_exists:
      return path == []
    if not isinstance(path, list):
      return False
    if not edges:
      return path == []
    if len(path) != len(edges) + 1:
      return False
    if expect_circuit:
      if path[0] != path[-1]:
        return False
    elif expected_ends is not None:
      if directed and [path[0], path[-1]] != expected_ends:
        return False
      if not directed and sorted([path[0], path[-1]]) != sorted(expected_ends):
        return False

    def norm(u, v):
      return (u, v) if directed else (min(u, v), max(u, v))

    return (
        Counter(norm(path[i], path[i + 1]) for i in range(len(path) - 1))
        == Counter(norm(u, v) for u, v, _ in edges)
    )

  def check_hierholzer(name, adj, directed, expect_exists, expect_circuit=False, expected_ends=None):
    path = hierholzer(adj, directed=directed)
    check(name, verify_euler(adj, directed, path, expect_exists, expect_circuit, expected_ends), True)

  print("\n=== Hierholzer ===")
  check_hierholzer("H1: UG triangle circuit", build_adj([(0, 1), (1, 2), (2, 0)], False), False, True, expect_circuit=True)
  check_hierholzer("H2: UG multi-cycle circuit", build_adj([(0, 1), (1, 2), (2, 0), (1, 3), (3, 4), (4, 1)], False), False, True, expect_circuit=True)
  check_hierholzer("H3: UG Euler path", build_adj([(0, 1), (1, 2), (1, 3), (3, 4), (4, 1)], False), False, True, expected_ends=[0, 2])
  check_hierholzer("H4: DG multi-cycle circuit", build_adj([(0, 1), (1, 2), (2, 0), (1, 3), (3, 1)], True), True, True, expect_circuit=True)
  check_hierholzer("H5: DG Euler path", build_adj([(0, 1), (1, 2)], True), True, True, expected_ends=[0, 2])
  check_hierholzer("H6: DG non-Eulerian", build_adj([(0, 2), (1, 2)], True), True, False)
  check_hierholzer("H7: UG disconnected", build_adj([(0, 1), (2, 3)], False), False, False)
  h_iso = build_adj([(9, 8), (0, 1), (1, 2), (2, 0)], False)
  remove_edge(h_iso, 9, 8, False)
  check_hierholzer("H8: UG leading isolated vertices", h_iso, False, True, expect_circuit=True)
  check_hierholzer("H9: DG self-loop", build_adj([(0, 0)], True), True, True, expect_circuit=True)
  check_hierholzer("H10: DG parallel edges", build_adj([(0, 1), (1, 0), (0, 1), (1, 0)], True), True, True, expect_circuit=True)
  check_hierholzer("H11: Empty graph", build_adj([], False), False, False)

  # 5. Dijkstra
  print("\n=== Dijkstra ===")
  check(
      "D1: UG shortest paths",
      dijkstra(build_adj([(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5)], False), 0),
      ({0: 0, 1: 3, 2: 1, 3: 4}, {0: None, 1: 2, 2: 0, 3: 1}),
  )
  check(
      "D2: DG shortest paths",
      dijkstra(build_adj([(0, 1, 10), (0, 2, 3), (2, 1, 4), (2, 3, 2), (3, 1, 1), (1, 4, 2)], True), 0),
      ({0: 0, 1: 6, 2: 3, 3: 5, 4: 8}, {0: None, 1: 3, 2: 0, 3: 2, 4: 1}),
  )
  check(
      "D3: DG unreachable",
      dijkstra(build_adj([(0, 1, 2), (2, 3, 5)], True), 0),
      ({0: 0, 1: 2, 2: float("inf"), 3: float("inf")}, {0: None, 1: 0, 2: None, 3: None}),
  )
  check(
      "D4: string labels",
      dijkstra(build_adj([("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1)], True), "A"),
      ({"A": 0, "B": 3, "C": 1, "D": 4}, {"A": None, "B": "C", "C": "A", "D": "B"}),
  )
  check_raises("D5: negative weight rejected", lambda: dijkstra(build_adj([("A", "B", -1)], True), "A"))

  # 6. Floyd-Warshall
  print("\n=== Floyd-Warshall ===")
  fw_dg = build_adj([("S", "A", 5), ("A", "B", -2), ("S", "B", 10), ("B", "T", 3)], True)
  fw_dist, fw_parent = floyd_warshall(fw_dg, directed=True)
  check("F1: DG negative edge weight", fw_dist["S"]["T"], 6)
  check("F2: FW reconstruct path", reconstruct_floyd_warshall_path("S", "T", fw_parent), ["S", "A", "B", "T"])
  check("F3: FW unreachable path", reconstruct_floyd_warshall_path("T", "S", fw_parent), [])
  fw_para, _ = floyd_warshall(build_adj([("X", "Y", 2), ("X", "Y", 9)], True), directed=True)
  check("F4: parallel edges keep min", fw_para["X"]["Y"], 2)
  fw_loop, _ = floyd_warshall(build_adj([("X", "X", 5), ("X", "Y", 3)], True), directed=True)
  check("F5: positive self-loop keeps 0", fw_loop["X"]["X"], 0)

  # 7. Bellman-Ford
  print("\n=== Bellman-Ford ===")
  bf_adj = build_adj([("A", "B", -2), ("S", "A", 5), ("S", "B", 10), ("B", "T", 3)], True)
  check(
      "B1: DG negative weight",
      bellman_ford(bf_adj, "S", directed=True),
      ({"A": 5, "B": 3, "S": 0, "T": 6}, {"A": "S", "B": "A", "S": None, "T": "B"}),
  )
  check_raises("B2: DG negative cycle", lambda: bellman_ford(build_adj([("A", "B", 1), ("B", "C", -2), ("C", "A", -1)], True), "A", True))
  check_raises("B3: UG negative edge cycle", lambda: bellman_ford(build_adj([("A", "B", -1)], False), "A", False))

  # 8. Tree & Kruskal
  print("\n=== Tree & Kruskal ===")
  t_adj = build_adj([("A", "B", 2), ("A", "C", 3), ("B", "D", 1)], directed=False)
  check("T1: valid tree", is_tree(t_adj, directed=False), True)
  check("T2: cycle not tree", is_tree(build_adj([("A", "B"), ("B", "C"), ("C", "A")], False), False), False)
  check("T3: forest not tree", is_tree(build_adj([("A", "B"), ("C", "D")], False), False), False)
  check("T4: directed not tree", is_tree(build_adj([("A", "B"), ("A", "C")], True), True), False)
  check("TR1: tree_build_parent", tree_build_parent(t_adj, "A"), {"A": (None, 0), "B": ("A", 2), "C": ("A", 3), "D": ("B", 1)})
  t_adj2, root2 = tree_from_parent({"A": (None, 0), "B": ("A", 2), "C": ("A", 3), "D": ("B", 1)})
  check("TR2: tree_from_parent root", root2, "A")
  check("TR3: tree_from_parent edges", num_edges(t_adj2, False), 3)
  mst_adj = build_adj([("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1), ("C", "D", 5)], False)
  mst = kruskal_mst(mst_adj)
  check("K1: kruskal MST weight", sum(w for _, _, w in mst), 4)
  check("K2: kruskal MST edge count", len(mst), len(mst_adj) - 1)

  # 9. Flow Network & Edmonds-Karp
  print("\n=== Flow Network ===")
  fn_adj = build_adj([("S", "A", 10), ("S", "B", 5), ("A", "B", 15), ("A", "T", 10), ("B", "T", 10)], True)
  check("FN1: valid flow", is_flow_valid(fn_adj, [("S", "A", 10), ("S", "B", 5), ("A", "B", 5), ("A", "T", 5), ("B", "T", 10)], "S", "T"), True)
  check("FN2: invalid flow (over capacity)", is_flow_valid(fn_adj, [("S", "A", 12)], "S", "T"), False)
  max_f, cut_p = edmonds_karp(fn_adj, "S", "T")
  check("FN3: edmonds_karp max flow", max_f, 15)
  check("FN4: edmonds_karp min cut contains S, not T", ("S" in cut_p and "T" not in cut_p), True)

  # 10. Hamiltonian Path
  def verify_ham_path(adj, path, start=None):
    if len(path) != len(adj) or set(path) != set(adj.keys()):
      return False
    if start is not None and path[0] != start:
      return False
    return all(has_edge(adj, path[i], path[i + 1]) for i in range(len(path) - 1))

  print("\n=== Hamiltonian Path ===")
  hp_ug = build_adj([(0, 1), (1, 2), (2, 3), (3, 0), (1, 3)], directed=False)
  check("HP1: UG exists", is_hamiltonian_path_exist(hp_ug), True)
  check("HP2: UG valid path", verify_ham_path(hp_ug, find_hamiltonian_path(hp_ug)), True)

  hp_dg = build_adj([("A", "B"), ("B", "C"), ("C", "D"), ("A", "C")], directed=True)
  check("HP3: DG valid path from 'A'", verify_ham_path(hp_dg, find_hamiltonian_path(hp_dg, start="A"), start="A"), True)
  check("HP4: DG no path from 'D'", is_hamiltonian_path_exist(hp_dg, start="D"), False)

  hp_star = build_adj([(0, 1), (0, 2), (0, 3)], directed=False)
  check("HP5: star graph (no path)", is_hamiltonian_path_exist(hp_star), False)
  check("HP6: disconnected (no path)", is_hamiltonian_path_exist(build_adj([(0, 1), (2, 3)], False)), False)
  check("HP7: single vertex", find_hamiltonian_path({"X": []}), ["X"])
  check("HP8: empty graph", is_hamiltonian_path_exist({}), False)

  print(f"\nResult: {passed}/{total} AC")
