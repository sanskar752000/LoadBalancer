"""
Consistent Hashing — YOUR implementation.

Fill in each TODO. Hints are included as comments. Try to solve each
method before peeking at any of our earlier conversation — the goal is
for you to derive the logic yourself.
"""
from algorithms.Router import Router
import bisect
import hashlib
from typing import Dict, List, Optional, Callable, Tuple
from models.Node import Node
from models.Request import Request

class ConsistentHashRing(Router):
    def __init__(self, hash_function: Callable[[str], int], point_multiplier: int):
        
        if point_multiplier <= 0:
            raise ValueError("Point multiplier must be positive")
        
        self.hash_function = hash_function
        self.point_multiplier = point_multiplier

        self.positions_mapping: Dict[Node, List[int]] = {} 
        self.node_mappings: List[Tuple[int, Node]] = [] # hash ring

    def add_node(self, node: Node) -> None:
        if node in self.positions_mapping:
            raise ValueError(f"Node with {node.id} is already present")

        if node.weight <= 0:
            raise ValueError(f"Node weight must be positive, got {node.weight}")
        self.positions_mapping[node] = []
        total_points = self.point_multiplier * node.weight
        for k in range(total_points):
            label = f"{k}#{node.id}"
            position = self.hash_function(label)
            self.positions_mapping[node].append(position)
            bisect.insort(self.node_mappings, (position, node), key=lambda item: item[0])


    def remove_node(self, node: Node) -> None:
        if node not in self.positions_mapping:
            raise ValueError(f"Node with {node.id} is not present")
        
        positions = self.positions_mapping.pop(node)
        for point in positions:
            idx = bisect.bisect_left(self.node_mappings, point, key=lambda item: item[0])
            while idx < len(self.node_mappings) and self.node_mappings[idx][0] == point:
                if self.node_mappings[idx][1] == node:
                    self.node_mappings.pop(idx)
                    break
                idx += 1


    def get_assigned_node(self, request: Request) -> Optional[Node]:
        if not self.node_mappings:
            return None
        
        key = self.hash_function(request.id)

        idx = bisect.bisect_right(self.node_mappings, key, key=lambda item: item[0])
        if idx == len(self.node_mappings):
            idx = 0
        return self.node_mappings[idx][1]


if __name__ == "__main__":
    # A quick sanity test you can run once you've filled everything in.
    # Don't move on until this passes and makes sense to you.
    def md5_hash(s: str) -> int:
        return int(hashlib.md5(s.encode()).hexdigest(), 16)

    ring = ConsistentHashRing(hash_function=md5_hash, point_multiplier=3)
    ring.add_node(Node(id="A", weight=10, ip_address="10:10:10:10"))
    ring.add_node(Node(id="B", weight=5, ip_address="20:20:20:20"))
    ring.add_node(Node(id="C", weight=20, ip_address="30:30:30:30"))

    # Every call to get_node("some-key") should return the SAME node
    # every time, as long as the ring hasn't changed.
    key = Request(id="user:42", service_id="auth", method="login")
    first_result = ring.get_assigned_node(key)
    second_result = ring.get_assigned_node(key)
    assert first_result == second_result, "Same key should always map to the same node!"
    print(f"'{key.id}' consistently maps to: {first_result}")

    # Removing a node should NOT affect every key — only a fraction.
    ring.remove_node(Node(id="B", weight=5, ip_address="20:20:20:20"))
    print(f"After removing NodeB, '{key.id}' now maps to: {ring.get_assigned_node(key)}")