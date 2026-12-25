class DSU:

  def __init__(self, vertices):
    self.parent = {v: v for v in vertices}
    self.size = {v: 1 for v in self.parent}
    self.n_components = len(self.parent)

  def find_root(self, u):
    if self.parent[u] != u:
      self.parent[u] = self.find_root(self.parent[u])
    return self.parent[u]

  def union(self, u, v):
    root_u = self.find_root(u)
    root_v = self.find_root(v)
    if root_u == root_v:
      return False
    if self.size[root_u] > self.size[root_v]:
      root_u, root_v = root_v, root_u
    self.parent[root_u] = root_v
    self.size[root_v] += self.size[root_u]
    self.size.pop(root_u, None)
    self.n_components -= 1
    return True

  def is_connected(self, u, v):
    return self.find_root(u) == self.find_root(v)

  def component_size(self, u):
    return self.size[self.find_root(u)]

class Graph:

  # =========== ĐỒ THỊ =========== 
  
  def __init__(self, edges=None, directed=False, default_weight = 1):
    
    self.edges = []
    self.adj = {}
    self.directed = directed
    self.default_weight = default_weight

    if edges:
      for edge in edges:
        self.add_edge(*edge)
    
  def add_edge(self, u, v, w=None):
    if w is None:
      w = self.default_weight
    self.edges.append((u, v, w))
    self.adj.setdefault(u, []).append((v, w))
    if not self.directed:
      if u != v:
        self.adj.setdefault(v, []).append((u, w))
    else:
      self.adj.setdefault(v, [])

  def remove_vertex(self, u):
    if u in self.adj: 
      self.adj.pop(u)
    for i, nbrs in self.adj.items():
      new_nbrs = [e for e in nbrs if e[0] != u]
      self.adj[i] = new_nbrs
    self.edges = [e for e in self.edges if e[0] != u and e[1] != u]

  def remove_edge(self, u, v):
    if u in self.adj:
      self.adj[u] = [e for e in self.adj[u] if e[0] != v]
    if not self.directed and v in self.adj:
      self.adj[v] = [e for e in self.adj[v] if e[0] != u]
    self.edges = [e for e in self.edges if not (
      (e[0] == u and e[1] == v) or (not self.directed and e[0] == v and e[1] == u)
    )]

  def in_degree(self, u):
    if not self.directed:
      raise ValueError("Un-directed graphs do not support this function.")
    in_deg = sum(1 for nbrs in self.adj.values() for v, _ in nbrs if v == u)
    return in_deg

  def out_degree(self, u):
      if not self.directed:
        raise ValueError("Un-directed graphs do not support this function.")
      out_deg = len(self.adj[u])
      return out_deg
  
  def degree(self, u):
    if not self.directed:
      return len(self.adj[u])
    else:
      return self.in_degree(u) + self.out_degree(u)
  
  def neighbors(self, u):
    return sorted(self.adj.get(u, []), key=lambda t: t[0])
  
  def has_edge(self, u, v):
    return any(v == i for i, _ in self.adj.get(u, []))
  
  def num_edges(self):
    return len(self.edges)

  def odd_vertices(self):
    def is_odd(n):
      return n % 2 == 1
    return [u for u, _ in self.adj.items() if is_odd(self.degree(u))]

  # =========== DUYỆT ĐỒ THỊ =========== 

  def dfs(self, start):
    if start not in self.adj:
      raise ValueError(f"Initial vertex `{start}` does not exist.")
    stack = [start]
    visited = []
    while len(stack) != 0:
      curr_vertex = stack.pop()
      if curr_vertex in visited: continue
      visited.append(curr_vertex)
      stack.extend(k for k, v in self.adj[curr_vertex])
    return visited

  def bfs(self, start):
    if start not in self.adj:
      raise ValueError(f"Initial vertex `{start}` does not exist.")
    queue = [start]
    visited = []
    while len(queue) != 0:
      curr_vertex = queue.pop(0)
      if curr_vertex in visited: continue
      visited.append(curr_vertex)
      queue.extend(k for k, v in self.adj[curr_vertex])
    return visited

  # =========== ĐẾM THÀNH PHẦN LIÊN THÔNG ===========
  
  # def DSU(self):
  #   parent = {u: u for u in self.adj}
  #   rank = {u: 0 for u in self.adj}
  #   count = len(parent)

  #   def find(x):
  #     while parent[x] != x:
  #       parent[x] = parent[parent[x]]  # path halving
  #       x = parent[x]
  #     return x

  #   def union(a, b):
  #     nonlocal count
  #     ra, rb = find(a), find(b)
  #     if ra == rb:
  #       return
  #     if rank[ra] < rank[rb]:
  #       parent[ra] = rb
  #     elif rank[ra] > rank[rb]:
  #       parent[rb] = ra
  #     else:
  #       parent[rb] = ra
  #       rank[ra] += 1
  #     count -= 1

  #   for u, nbrs in self.adj.items():
  #     for v, _ in nbrs:
  #       union(u, v)

  #   return count

  def Tarjan(self):
    disc = {}
    low = {}
    stack = []
    on_stack = set()
    time = 0
    count = 0

    def dfs(u):
      nonlocal time, count
      disc[u] = low[u] = time
      time += 1
      stack.append(u)
      on_stack.add(u)

      for v, _ in self.adj[u]:
        if v not in disc:
          dfs(v)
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

    for u in self.adj:
      if u not in disc:
        dfs(u)

    return count

  def count_connected_components(self):
    if self.directed:
      return self.Tarjan()
    else:
      dsu = DSU([k for k in self.adj])
      for u, v, w in self.edges:
        dsu.union(u, v)
      return dsu.n_components

  # =========== DUYỆT ĐƯỜNG ĐI EULER ===========

  def is_Euler_path_exist(self):

    # điều kiện bậc
    isolated_vertices = []
    odd_vertices = []
    for i in self.adj:
      if self.degree(i) == 0: isolated_vertices.append(i)
      if self.directed and self.in_degree(i) != self.out_degree(i):
        odd_vertices.append(i)
      elif not self.directed and self.degree(i) % 2 != 0:
        odd_vertices.append(i)

    if len(odd_vertices) not in [0, 2]: return False, []

    if self.directed and len(odd_vertices) == 2:
      def sub(u):
        return self.out_degree(u) - self.in_degree(u)
      a, b = sub(odd_vertices[0]), sub(odd_vertices[1])
      if not (
        a in [1, -1] and b in [1, -1]
        and a != b
      ): return False, []

      if a == -1 and b == 1:
        odd_vertices[0], odd_vertices[1] = odd_vertices[1], odd_vertices[0] 

    dsu = DSU(self.adj.keys())
    for u, v, _ in self.edges:
      dsu.union(u, v)
    
    if dsu.n_components - len(isolated_vertices) != 1:
      return False, []

    return True, [] if len(odd_vertices) == 0 else odd_vertices

  def Hierholzer(self, init_vertex = None):

    check, init_vertices = self.is_Euler_path_exist()

    if not check: return []

    if init_vertices:
      start = init_vertices[0]
    else:
      start = (
        next((u for u, nbrs in self.adj.items() if nbrs), None)
        if init_vertex is None else init_vertex
      )
      if start is None: return []

    unvisited_edge = {
      u: [v for v, _ in nbrs] for u, nbrs in self.adj.items()
    }

    stack = [start]
    path = []

    while len(stack) > 0:

      curr = stack[-1]

      if unvisited_edge[curr]:
        nxt = unvisited_edge[curr].pop()
        stack.append(nxt)
        if not self.directed and curr != nxt:
          unvisited_edge[nxt].remove(curr)
      else:
        path.append(stack.pop())

    return path[::-1]

  # =========== DUYỆT ĐƯỜNG ĐI NGẮN NHẤT ===========

  def djikstra(self, start):

    if start not in self.adj:
      raise ValueError(f"`{start}` vertex does not exist in graph.")

    import heapq

    pq = [(0, start)]

    dist = {
      u: float('inf') for u, _ in self.adj.items()
    }
    dist[start] = 0

    parent = {
      u: None for u, _ in self.adj.items()
    }

    while len(pq) > 0:

      d, u = heapq.heappop(pq)

      if d > dist[u]: continue

      for adj_vertex in self.adj[u]:
        v = adj_vertex[0]
        w = adj_vertex[1]

        if w < 0:
          raise ValueError("Djikstra does not support negative weights. Aborted.")

        if dist[v] > d + w:
          dist[v] = d + w
          parent[v] = u
          heapq.heappush(pq, (dist[v], v))

    return dist, parent

  def floyd_warshall(self):
    INF = float('inf')

    dist = {u: {} for u in self.adj}
    parent = {u: {} for u in self.adj}

    for i in self.adj:
      dist[i][i] = 0
      parent[i][i] = None

    for u, v, w in self.edges:
      if w < dist[u].get(v, INF):
        dist[u][v] = w
        parent[u][v] = u

      if not self.directed:
        if w < dist[v].get(u, INF):
          dist[v][u] = w
          parent[v][u] = v

    def get_dist(i, j):
      return dist.get(i, {}).get(j, INF)

    for k in self.adj:
      for i in self.adj:
        for j in self.adj:
          if get_dist(i, k) + get_dist(k, j) < get_dist(i, j):
            dist[i][j] = dist[i][k] + dist[k][j]

            # Update parent
            parent[i][j] = parent[k][j]

    return dist, parent

  def reconstruct_floyd_warshall_path(self, u, v, parent):
    if u == v:
      return [u]
    if v not in parent[u]:
      return []
    path = [v]
    while v != u:
      v = parent[u][v]
      path.append(v)
    return path[::-1]

  def bellman_ford(self, start):

    if start not in self.adj:
      raise ValueError(f"`{start}` vertex does not exist in graph.")

    INF = float('inf')

    dist = {k: INF for k in self.adj}
    parent = {k: None for k in self.adj}
    dist[start] = 0

    edges = list(self.edges)
    if not self.directed:
      edges += [(v, u, w) for u, v, w in self.edges]

    for _ in range(len(self.adj) - 1):
      updated = False
      for edge in edges:
        if dist[edge[0]] != INF and dist[edge[1]] > dist[edge[0]] + edge[2]:
          dist[edge[1]] = dist[edge[0]] + edge[2]
          parent[edge[1]] = edge[0]
          updated = True
      if not updated:
        break

    for edge in self.edges:
      if dist[edge[0]] != INF and dist[edge[1]] > dist[edge[0]] + edge[2]:
        raise ValueError("Negative cycle detected")

    return dist, parent

  # =========== CÂY ===========

  def is_tree(self): # kiểm tra đồ thị có phải là cây không

    return (
      not self.directed
      and len(self.edges) == len(self.adj) - 1
      and self.count_connected_components() == 1
    )

    # if self.directed or self.count_connected_components() > 1:
    #   return False

    # if len(self.edges) != len(self.adj) - 1:
    #   return False

    # return True

    # visited = { k: False for k in self.adj }
    # stack = [(next(k for k in self.adj), None)]

    # while len(stack) > 0:

    #   curr, parent = stack.pop()

    #   if visited[curr]:
    #     return False # phát hiện chu trình
      
    #   visited[curr] = True

    #   for adj_vertex in self.adj[curr]:
    #     if adj_vertex != parent:
    #       stack.append((adj_vertex, curr))
    
    # return True
  
  def to_tree(self, root = None):
    if not self.is_tree():
      raise ValueError("Graph isn't a tree, so it can't be converted.")
    if root is None:
      root = next(k for k in self.adj)
    return Tree(adj=self.adj, root=root)

class Tree:

  def __init__(self, adj=None, root=None, parent=None):

    from_adj = adj is not None and root is not None and parent is None
    from_parent = parent is not None and adj is None and root is None

    if not (from_adj or from_parent):
      raise ValueError("Invalid input")

    if from_parent:

      self.parent = parent.copy()

      roots = [k for k, v in parent.items() if v[0] is None]

      if len(roots) != 1:
        raise ValueError("Invalid root")

      self.root = roots[0]
      self.adj = {k: [] for k in self.parent}

      for k, (p, w) in self.parent.items():
        if p is not None:
          self.adj[k].append((p, w))
          self.adj[p].append((k, w))

    else:

      self.adj = adj.copy()
      self.root = root

      self.parent = {root: (None, 0)}
      stack = [root]

      while stack:
        curr = stack.pop()

        for v, w in adj[curr]:
          if v not in self.parent:
            self.parent[v] = (curr, w)
            stack.append(v)

    self.n_vertices = len(self.parent)
    self.n_edges = self.n_vertices - 1

    self.edges = []

    visited = set()
    for u, nbrs in self.adj.items():
      for v, w in nbrs:
        if v not in visited:
          self.edges.append((u, v, w))
      visited.add(u)

  def dfs_traversal(self):

    from collections import deque
    stack = deque([self.root])
    visited = set()
    traversal = []

    while len(stack) > 0:
      curr = stack.pop()
      if curr in visited:
        continue
      visited.add(curr)
      traversal.append(curr)
      for adj, weight in self.adj[curr]:
        stack.append(adj)

    return traversal
    
  
  def bfs_traversal(self):

    from collections import deque

    queue = deque([self.root])
    visited = set()
    traversal = []

    while len(queue) > 0:
      curr = queue.popleft()
      if curr in visited:
        continue
      traversal.append(curr)
      visited.add(curr)
      for adj, weight in self.adj[curr]:
        queue.append(adj)

    return traversal

  def kruskal(self):

    mst = []
    edges = sorted(self.edges, key=lambda e: e[2])
    components = DSU([k for k in self.adj])
    for u, v, w in edges:
      if not components.is_connected(u, v):
        mst.append((u, v, w))
        components.union(u, v)
    return mst

class FlowNetwork:

  def __init__(self, edges, source_vertex, sink_vertex):

    self.source = source_vertex
    self.sink = sink_vertex

    if self.source == self.sink:
      raise ValueError("Source and sink must be different.")

    self.cap = {}
    for u, v, w in edges:
      if w < 0:
        raise ValueError("Capacity must be non-negative.")
      self.cap.setdefault(u, {})
      self.cap.setdefault(v, {})

      self.cap[u][v] = self.cap[u].get(v, 0) + w

    if self.source not in self.cap or self.sink not in self.cap:
      raise ValueError("Source and sink must exist in the flow network.")

  def is_flow_valid(self, flow_edges):
    flow = {}
    for u, v, w in flow_edges:
      flow.setdefault(u, {})[v] = w
      if u not in self.cap or v not in self.cap[u]:
        return False
      if not 0 <= flow[u][v] <= self.cap[u][v]:
        return False
      
    for vertex in flow:
      if vertex == self.source or vertex == self.sink:
        continue
      incoming_sum = sum(
        flow.get(u, {}).get(vertex, 0) 
        for u in flow
      )
      outgoing_sum = sum(flow.get(vertex, {}).values())
      if incoming_sum != outgoing_sum:
        return False
    return True

  def edmond_karps(self):
    pass
    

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

  # 1. Undirected Graph basics
  ug = Graph(edges=[(0, 1), (1, 2), (2, 0), (1, 3), (3, 4), (4, 1)], directed=False)
  check("UG num_edges", ug.num_edges(), 6)
  check("UG degree(1)", ug.degree(1), 4)
  check("UG neighbors(1)", ug.neighbors(1), [(0, 1), (2, 1), (3, 1), (4, 1)])
  check("UG has_edge(0, 2)", ug.has_edge(0, 2), True)
  check("UG has_edge(0, 4)", ug.has_edge(0, 4), False)
  check("UG odd_vertices", ug.odd_vertices(), [])
  check("UG count_connected_components (DSU)", ug.count_connected_components(), 1)
  check("UG Euler circuit", ug.is_Euler_path_exist(), (True, []))

  # Remove edge (0, 2) -> Euler path between 0 and 2
  ug.remove_edge(0, 2)
  check("UG after remove_edge(0, 2) num_edges", ug.num_edges(), 5)
  check("UG after remove_edge(0, 2) has_edge(0, 2)", ug.has_edge(0, 2), False)
  ok, ends = ug.is_Euler_path_exist()
  check("UG Euler path exists", ok, True)
  check("UG Euler path endpoints", sorted(ends), [0, 2])

  # 2. Undirected Graph disconnected
  ug_disc = Graph(edges=[(0, 1), (2, 3)], directed=False)
  check("UG disconnected CC", ug_disc.count_connected_components(), 2)
  check("UG disconnected Euler", ug_disc.is_Euler_path_exist(), (False, []))

  # 3. Directed Graph (Euler circuit)
  dg_cycle = Graph(edges=[(0, 1), (1, 2), (2, 0), (1, 3), (3, 1)], directed=True)
  check("DG cycle num_edges", dg_cycle.num_edges(), 5)
  check("DG cycle in_degree(1)", dg_cycle.in_degree(1), 2)
  check("DG cycle out_degree(1)", dg_cycle.out_degree(1), 2)
  check("DG cycle degree(1)", dg_cycle.degree(1), 4)
  check("DG cycle SCC (Tarjan)", dg_cycle.count_connected_components(), 1)
  check("DG cycle Euler circuit", dg_cycle.is_Euler_path_exist(), (True, []))

  # 4. Directed Graph (Euler path: 0 -> 1 -> 2)
  dg_path = Graph(edges=[(0, 1), (1, 2)], directed=True)
  check("DG path SCC (Tarjan)", dg_path.count_connected_components(), 3)
  check("DG path Euler path", dg_path.is_Euler_path_exist(), (True, [0, 2]))

  # 5. Directed Graph (Euler path with reversed order in adj)
  dg_path_rev = Graph(edges=[(1, 2), (0, 1)], directed=True)
  check("DG path reversed order [start, end]", dg_path_rev.is_Euler_path_exist(), (True, [0, 2]))

  # 6. Directed Graph (unbalanced: out-in = +2 / -2)
  dg_unbal = Graph(edges=[(0, 2), (1, 2)], directed=True)
  check("DG unbalanced Euler", dg_unbal.is_Euler_path_exist(), (False, []))

  dg_para = Graph(edges=[(0, 1), (0, 1)], directed=True)
  check("DG parallel unbalanced (+2/-2) Euler", dg_para.is_Euler_path_exist(), (False, []))

  # 7. Directed Graph with isolated vertex (after remove_edge)
  dg_iso = Graph(edges=[(0, 1), (1, 2), (2, 3)], directed=True)
  dg_iso.remove_edge(2, 3)
  check("DG isolated vertex Euler path", dg_iso.is_Euler_path_exist(), (True, [0, 2]))

  # 8. Hierholzer testcases
  from collections import Counter

  def verify_euler(g, path, expect_exists, expect_circuit=False, expected_ends=None):
    if not expect_exists:
      return path == []
    if not isinstance(path, list):
      return False
    if len(g.edges) == 0:
      return path == []
    if len(path) != len(g.edges) + 1:
      return False
    if expect_circuit:
      if path[0] != path[-1]:
        return False
    elif expected_ends is not None:
      if g.directed:
        if [path[0], path[-1]] != expected_ends:
          return False
      else:
        if sorted([path[0], path[-1]]) != sorted(expected_ends):
          return False

    def norm(u, v):
      return (u, v) if g.directed else (min(u, v), max(u, v))

    expected_edges = Counter(norm(u, v) for u, v, *_ in g.edges)
    used_edges = Counter(norm(path[i], path[i + 1]) for i in range(len(path) - 1))
    return used_edges == expected_edges

  def check_hierholzer(name, g, expect_exists, expect_circuit=False, expected_ends=None):
    global passed, total
    total += 1
    try:
      path = g.Hierholzer()
    except Exception as e:
      print(f"[WA] {name} | raised {type(e).__name__}: {e}")
      return
    if verify_euler(g, path, expect_exists, expect_circuit, expected_ends):
      passed += 1
      print(f"[AC] {name} | path={path}")
    else:
      print(f"[WA] {name} | got={path!r}")

  print("\n=== Hierholzer ===")
  check_hierholzer("H1: UG triangle circuit", Graph(edges=[(0, 1), (1, 2), (2, 0)], directed=False), True, expect_circuit=True)
  check_hierholzer("H2: UG multi-cycle circuit", Graph(edges=[(0, 1), (1, 2), (2, 0), (1, 3), (3, 4), (4, 1)], directed=False), True, expect_circuit=True)
  check_hierholzer("H3: UG Euler path", Graph(edges=[(0, 1), (1, 2), (1, 3), (3, 4), (4, 1)], directed=False), True, expected_ends=[0, 2])
  check_hierholzer("H4: DG multi-cycle circuit", Graph(edges=[(0, 1), (1, 2), (2, 0), (1, 3), (3, 1)], directed=True), True, expect_circuit=True)
  check_hierholzer("H5: DG Euler path (0->1->2)", Graph(edges=[(0, 1), (1, 2)], directed=True), True, expected_ends=[0, 2])
  check_hierholzer("H6: DG non-Eulerian", Graph(edges=[(0, 2), (1, 2)], directed=True), False)
  check_hierholzer("H7: UG disconnected", Graph(edges=[(0, 1), (2, 3)], directed=False), False)

  h_iso = Graph(edges=[(9, 8), (0, 1), (1, 2), (2, 0)], directed=False)
  h_iso.remove_edge(9, 8)
  check_hierholzer("H8: UG circuit with leading isolated vertices", h_iso, True, expect_circuit=True)

  check_hierholzer("H9: DG self-loop", Graph(edges=[(0, 0)], directed=True), True, expect_circuit=True)
  check_hierholzer("H10: DG parallel edges circuit", Graph(edges=[(0, 1), (1, 0), (0, 1), (1, 0)], directed=True), True, expect_circuit=True)
  check_hierholzer("H11: Empty graph", Graph(edges=[], directed=False), False)

  # 9. Dijkstra testcases
  def check_dijkstra(name, g, start, expected_dist, expected_parent):
    global passed, total
    total += 1
    try:
      dist, parent = g.djikstra(start)
    except Exception as e:
      print(f"[WA] {name} | raised {type(e).__name__}: {e}")
      return
    if dist == expected_dist and parent == expected_parent:
      passed += 1
      print(f"[AC] {name} | dist={dist}")
    else:
      print(f"[WA] {name} | expected=({expected_dist!r}, {expected_parent!r}), got=({dist!r}, {parent!r})")

  print("\n=== Dijkstra ===")
  d_ug = Graph(edges=[(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 1), (2, 3, 5)], directed=False)
  check_dijkstra(
      "D1: UG shortest paths",
      d_ug,
      0,
      {0: 0, 1: 3, 2: 1, 3: 4},
      {0: None, 1: 2, 2: 0, 3: 1},
  )

  d_dg = Graph(edges=[(0, 1, 10), (0, 2, 3), (2, 1, 4), (2, 3, 2), (3, 1, 1), (1, 4, 2)], directed=True)
  check_dijkstra(
      "D2: DG shortest paths",
      d_dg,
      0,
      {0: 0, 1: 6, 2: 3, 3: 5, 4: 8},
      {0: None, 1: 3, 2: 0, 3: 2, 4: 1},
  )

  d_unreach = Graph(edges=[(0, 1, 2), (2, 3, 5)], directed=True)
  check_dijkstra(
      "D3: DG unreachable vertices",
      d_unreach,
      0,
      {0: 0, 1: 2, 2: float('inf'), 3: float('inf')},
      {0: None, 1: 0, 2: None, 3: None},
  )

  d_zero = Graph(edges=[(0, 1, 0), (1, 2, 3), (0, 2, 5)], directed=True)
  check_dijkstra(
      "D4: DG zero-weight edge",
      d_zero,
      0,
      {0: 0, 1: 0, 2: 3},
      {0: None, 1: 0, 2: 1},
  )

  # 10. Floyd-Warshall testcases
  def check_fw(name, g, expected_dist, path_checks=None):
    global passed, total
    total += 1
    try:
      dist, parent = g.floyd_warshall()
    except Exception as e:
      print(f"[WA] {name} | raised {type(e).__name__}: {e}")
      return
    ok = True
    for i in expected_dist:
      for j, exp_val in expected_dist[i].items():
        got_val = dist.get(i, {}).get(j, float('inf'))
        if got_val != exp_val:
          ok = False
          break
      if not ok:
        break
    if ok and path_checks:
      for u, v, exp_path in path_checks:
        got_path = g.reconstruct_floyd_warshall_path(u, v, parent)
        if got_path != exp_path:
          print(f"[WA] {name} (path {u}->{v}) | expected={exp_path!r}, got={got_path!r}")
          return
    if ok:
      passed += 1
      print(f"[AC] {name}")
    else:
      print(f"[WA] {name} | expected={expected_dist!r}, got={dist!r}")

  print("\n=== Floyd-Warshall ===")
  fw_ug = Graph(edges=[('A', 'B', 4), ('A', 'C', 1), ('C', 'B', 2), ('B', 'D', 1)], directed=False)
  check_fw(
      "F1: UG string labels + path",
      fw_ug,
      {
          'A': {'A': 0, 'B': 3, 'C': 1, 'D': 4},
          'B': {'A': 3, 'B': 0, 'C': 2, 'D': 1},
          'C': {'A': 1, 'B': 2, 'C': 0, 'D': 3},
          'D': {'A': 4, 'B': 1, 'C': 3, 'D': 0},
      },
      path_checks=[('A', 'D', ['A', 'C', 'B', 'D']), ('A', 'A', ['A'])],
  )

  fw_dg = Graph(edges=[('S', 'A', 5), ('A', 'B', -2), ('S', 'B', 10), ('B', 'T', 3)], directed=True)
  check_fw(
      "F2: DG negative edge weight + path",
      fw_dg,
      {
          'S': {'S': 0, 'A': 5, 'B': 3, 'T': 6},
          'A': {'S': float('inf'), 'A': 0, 'B': -2, 'T': 1},
          'B': {'S': float('inf'), 'A': float('inf'), 'B': 0, 'T': 3},
          'T': {'S': float('inf'), 'A': float('inf'), 'B': float('inf'), 'T': 0},
      },
      path_checks=[('S', 'T', ['S', 'A', 'B', 'T']), ('T', 'S', [])],
  )

  fw_para = Graph(edges=[('X', 'Y', 2), ('X', 'Y', 9)], directed=True)
  check_fw(
      "F3: DG parallel edges keep min",
      fw_para,
      {
          'X': {'X': 0, 'Y': 2},
          'Y': {'X': float('inf'), 'Y': 0},
      },
  )

  fw_loop = Graph(edges=[('X', 'X', 5), ('X', 'Y', 3)], directed=True)
  check_fw(
      "F4: DG positive self-loop keeps dist[X][X]=0",
      fw_loop,
      {
          'X': {'X': 0, 'Y': 3},
          'Y': {'X': float('inf'), 'Y': 0},
      },
  )

  # 11. Non-integer (string) vertex label robustness
  print("\n=== String Vertex Labels ===")
  sg = Graph(edges=[('HN', 'DN', 4), ('DN', 'SG', 2), ('SG', 'HN', 6), ('DN', 'HP', 1), ('HP', 'DN', 1)], directed=True)
  check("S1: string num_edges", sg.num_edges(), 5)
  check("S2: string neighbors('DN')", sg.neighbors('DN'), [('HP', 1), ('SG', 2)])
  check("S3: string SCC (Tarjan)", sg.count_connected_components(), 1)
  check("S4: string Euler exists", sg.is_Euler_path_exist(), (True, []))
  check_hierholzer("S5: string Hierholzer circuit", sg, True, expect_circuit=True)
  check_dijkstra(
      "S6: string Dijkstra",
      Graph(edges=[('A', 'B', 4), ('A', 'C', 1), ('C', 'B', 2), ('B', 'D', 1)], directed=True),
      'A',
      {'A': 0, 'B': 3, 'C': 1, 'D': 4},
      {'A': None, 'B': 'C', 'C': 'A', 'D': 'B'},
  )

  sg_path = Graph(edges=[('start', 'mid'), ('mid', 'end')], directed=True)
  check("S7: string Euler path", sg_path.is_Euler_path_exist(), (True, ['start', 'end']))
  check_hierholzer("S8: string Hierholzer path", sg_path, True, expected_ends=['start', 'end'])

  # 12. Bellman-Ford testcases
  def check_bf(name, g, start, expected_dist, expected_parent=None, expect_error=False):
    global passed, total
    total += 1
    try:
      dist, parent = g.bellman_ford(start)
    except ValueError:
      if expect_error:
        passed += 1
        print(f"[AC] {name} (raised ValueError as expected)")
      else:
        print(f"[WA] {name} | unexpected ValueError")
      return
    except Exception as e:
      print(f"[WA] {name} | raised {type(e).__name__}: {e}")
      return
    if expect_error:
      print(f"[WA] {name} | expected ValueError, got dist={dist!r}")
      return
    if dist == expected_dist and (expected_parent is None or parent == expected_parent):
      passed += 1
      print(f"[AC] {name}")
    else:
      print(f"[WA] {name} | expected=({expected_dist!r}, {expected_parent!r}), got=({dist!r}, {parent!r})")

  print("\n=== Bellman-Ford ===")
  bf_neg = Graph(edges=[('A', 'B', -2), ('S', 'A', 5), ('S', 'B', 10), ('B', 'T', 3)], directed=True)
  check_bf(
      "B1: DG negative weight (first edge not from start)",
      bf_neg,
      'S',
      {'A': 5, 'B': 3, 'S': 0, 'T': 6},
      {'A': 'S', 'B': 'A', 'S': None, 'T': 'B'},
  )

  bf_cycle = Graph(edges=[('A', 'B', 1), ('B', 'C', -2), ('C', 'A', -1)], directed=True)
  check_bf("B2: DG negative cycle", bf_cycle, 'A', None, expect_error=True)

  bf_ug_neg = Graph(edges=[('A', 'B', -1)], directed=False)
  check_bf("B3: UG negative edge (forms negative 2-cycle)", bf_ug_neg, 'A', None, expect_error=True)

  bf_unreach = Graph(edges=[('X', 'Y', 4), ('Z', 'W', 2)], directed=True)
  check_bf(
      "B4: DG unreachable vertices",
      bf_unreach,
      'X',
      {'X': 0, 'Y': 4, 'Z': float('inf'), 'W': float('inf')},
      {'X': None, 'Y': 'X', 'Z': None, 'W': None},
  )

  # 13. Graph.is_tree() & Tree class testcases
  print("\n=== Tree ===")
  check("T1: valid undirected tree", Graph(edges=[('A', 'B'), ('A', 'C'), ('B', 'D')], directed=False).is_tree(), True)
  check("T2: undirected graph with cycle", Graph(edges=[('A', 'B'), ('B', 'C'), ('C', 'A')], directed=False).is_tree(), False)
  check("T3: disconnected forest", Graph(edges=[('A', 'B'), ('C', 'D')], directed=False).is_tree(), False)
  check("T4: directed graph", Graph(edges=[('A', 'B'), ('A', 'C')], directed=True).is_tree(), False)

  t_adj = {'A': [('B', 2), ('C', 3)], 'B': [('A', 2), ('D', 1)], 'C': [('A', 3)], 'D': [('B', 1)]}
  tr1 = Tree(adj=t_adj, root='A')
  check("TR1: Tree from adj+root parent", tr1.parent, {'A': (None, 0), 'B': ('A', 2), 'C': ('A', 3), 'D': ('B', 1)})
  check("TR2: Tree BFS traversal", tr1.bfs_traversal(), ['A', 'B', 'C', 'D'])
  check("TR3: Tree DFS traversal", tr1.dfs_traversal(), ['A', 'C', 'B', 'D'])

  tr2 = Tree(parent={'A': (None, 0), 'B': ('A', 2), 'C': ('A', 3), 'D': ('B', 1)})
  check("TR4: Tree from parent root", tr2.root, 'A')
  check("TR5: Tree from parent n_edges", tr2.n_edges, 3)

  total += 1
  try:
    Tree(parent={'A': (None, 0), 'B': (None, 0)})
    print("[WA] TR6: Tree invalid two roots | did not raise ValueError")
  except ValueError:
    passed += 1
    print("[AC] TR6: Tree invalid two roots")

  # 14. Graph.to_tree(), Tree.edges, and Kruskal testcases
  check("TR7: Tree len(edges) == n_edges", len(tr1.edges), tr1.n_edges)

  total += 1
  try:
    g_tree = Graph(edges=[('A', 'B', 2), ('A', 'C', 3), ('B', 'D', 1)], directed=False)
    conv_tree = g_tree.to_tree(root='A')
    if conv_tree.root == 'A' and conv_tree.n_edges == 3:
      passed += 1
      print("[AC] TT1: Graph.to_tree(root='A')")
    else:
      print(f"[WA] TT1: Graph.to_tree(root='A') | root={conv_tree.root!r}, n_edges={conv_tree.n_edges!r}")
  except Exception as e:
    print(f"[WA] TT1: Graph.to_tree(root='A') | raised {type(e).__name__}: {e}")

  total += 1
  try:
    g_nontree = Graph(edges=[('A', 'B'), ('B', 'C'), ('C', 'A')], directed=False)
    g_nontree.to_tree()
    print("[WA] TT2: Graph.to_tree on cycle | did not raise ValueError")
  except ValueError:
    passed += 1
    print("[AC] TT2: Graph.to_tree on cycle (raised ValueError as expected)")

  total += 1
  try:
    mst = tr1.kruskal()
    total_w = sum(w for _, _, w in mst)
    if len(mst) == tr1.n_edges and total_w == 6:
      passed += 1
      print("[AC] K1: Tree.kruskal()")
    else:
      print(f"[WA] K1: Tree.kruskal() | got={mst!r}, total_w={total_w}")
  except Exception as e:
    print(f"[WA] K1: Tree.kruskal() | raised {type(e).__name__}: {e}")

  print(f"\nResult: {passed}/{total} AC")

