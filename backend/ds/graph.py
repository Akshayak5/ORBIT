

class Graph:
    def __init__(self):
        self._adjacency = {}  

    def add_node(self, node_id):
        if node_id not in self._adjacency:
            self._adjacency[node_id] = []

    def add_edge(self, from_id, to_id):
        self.add_node(from_id)
        self.add_node(to_id)
        self._adjacency[from_id].append(to_id)

 
    def as_edge_list(self):
        """[[manager_id, report_id], ...] — what the Org Chart's SVG
        renderer expects."""
        edges = []
        for node_id, neighbors in self._adjacency.items():
            for neighbor_id in neighbors:
                edges.append([node_id, neighbor_id])
        return edges

    #BFS
    def bfs(self, start_id):
        """Level-by-level traversal from start_id. Returns a flat list
        of node ids in visit order."""
        if start_id not in self._adjacency:
            return []

        visited = {start_id}
        order = [start_id]
        queue = [start_id]
        head = 0

        while head < len(queue):
            current = queue[head]
            head += 1
            for neighbor in self._adjacency.get(current, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    order.append(neighbor)
                    queue.append(neighbor)

        return order

   #DFS
    def dfs(self, start_id):
        """Full-chain traversal from start_id (iterative, pre-order).
        Returns a flat list of node ids in visit order."""
        if start_id not in self._adjacency:
            return []

        visited = set()
        order = []
        stack = [start_id]

        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            order.append(current)
        
            for neighbor in reversed(self._adjacency.get(current, [])):
                if neighbor not in visited:
                    stack.append(neighbor)

        return order
