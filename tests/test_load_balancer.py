import hashlib
import unittest

from LoadBalancer import LoadBalancer
from algorithms.ConsistentHashing import ConsistentHashRing
from models.Node import Node
from models.Request import Request
from models.Service import Service


def md5_hash(s: str) -> int:
    return int(hashlib.md5(s.encode()).hexdigest(), 16)


def make_ring() -> ConsistentHashRing:
    return ConsistentHashRing(hash_function=md5_hash, point_multiplier=3)


def make_service(service_id: str) -> Service:
    return Service(id=service_id, router=make_ring())


def make_node(node_id: str, weight: int = 1) -> Node:
    return Node(id=node_id, ip_address=f"10.0.0.{node_id}", weight=weight)


def make_request(req_id: str, service_id: str = "auth") -> Request:
    return Request(id=req_id, service_id=service_id, method="GET")


class TestLoadBalancerRegister(unittest.TestCase):

    def test_register_service_success(self):
        lb = LoadBalancer()
        svc = make_service("auth")
        lb.register(svc)
        self.assertIn("auth", lb.services)

    def test_register_duplicate_service_raises(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        with self.assertRaises(ValueError):
            lb.register(make_service("auth"))

    def test_register_multiple_different_services(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        lb.register(make_service("payment"))
        self.assertEqual(len(lb.services), 2)


class TestLoadBalancerAddNode(unittest.TestCase):

    def test_add_node_success(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        lb.add_node("auth", make_node("node1"))
        # No exception = success

    def test_add_node_unknown_service_raises(self):
        lb = LoadBalancer()
        with self.assertRaises(ValueError):
            lb.add_node("unknown-service", make_node("node1"))

    def test_add_duplicate_node_raises(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        lb.add_node("auth", make_node("node1"))
        with self.assertRaises(ValueError):
            lb.add_node("auth", make_node("node1"))

    def test_same_node_can_serve_multiple_services(self):
        """A node with the same id can be added to two different services."""
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        lb.register(make_service("payment"))
        lb.add_node("auth", make_node("node1"))
        lb.add_node("payment", make_node("node1"))  # should NOT raise


class TestLoadBalancerGetHandler(unittest.TestCase):

    def test_get_handler_returns_node(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        lb.add_node("auth", make_node("node1"))
        result = lb.get_handler("auth", make_request("req-1"))
        self.assertIsNotNone(result)
        self.assertIsInstance(result, Node)

    def test_get_handler_is_deterministic(self):
        """Same request always routes to the same node."""
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        lb.add_node("auth", make_node("node1"))
        lb.add_node("auth", make_node("node2"))
        req = make_request("user:42")
        self.assertEqual(lb.get_handler("auth", req), lb.get_handler("auth", req))

    def test_get_handler_empty_ring_returns_none(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        result = lb.get_handler("auth", make_request("req-1"))
        self.assertIsNone(result)

    def test_get_handler_unknown_service_raises(self):
        lb = LoadBalancer()
        with self.assertRaises(ValueError):
            lb.get_handler("unknown-service", make_request("req-1"))

    def test_get_handler_services_are_isolated(self):
        """Requests to different services route independently."""
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        lb.register(make_service("payment"))
        lb.add_node("auth", make_node("auth-node1"))
        lb.add_node("payment", make_node("pay-node1"))

        auth_result = lb.get_handler("auth", make_request("req-1", "auth"))
        pay_result = lb.get_handler("payment", make_request("req-1", "payment"))

        self.assertEqual(auth_result.id, "auth-node1")
        self.assertEqual(pay_result.id, "pay-node1")


class TestLoadBalancerRemoveNode(unittest.TestCase):

    def test_remove_node_success(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        node = make_node("node1")
        lb.add_node("auth", node)
        lb.remove_node("auth", node)
        # After removal, ring is empty → returns None
        self.assertIsNone(lb.get_handler("auth", make_request("req-1")))

    def test_remove_node_unknown_service_raises(self):
        lb = LoadBalancer()
        with self.assertRaises(ValueError):
            lb.remove_node("unknown-service", make_node("node1"))

    def test_remove_nonexistent_node_raises(self):
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        with self.assertRaises(ValueError):
            lb.remove_node("auth", make_node("ghost-node"))

    def test_routing_after_remove_avoids_removed_node(self):
        """After removing a node, no request should route to it."""
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        node1 = make_node("node1")
        node2 = make_node("node2")
        node3 = make_node("node3")
        lb.add_node("auth", node1)
        lb.add_node("auth", node2)
        lb.add_node("auth", node3)

        lb.remove_node("auth", node2)

        # Send 100 requests — none should go to node2
        for i in range(100):
            result = lb.get_handler("auth", make_request(f"req-{i}"))
            self.assertNotEqual(result.id, "node2")


class TestConsistentHashingDistribution(unittest.TestCase):

    def test_weighted_node_gets_more_traffic(self):
        """A node with higher weight should handle more requests."""
        lb = LoadBalancer()
        lb.register(make_service("auth"))
        heavy = make_node("heavy", weight=10)
        light = make_node("light", weight=1)
        lb.add_node("auth", heavy)
        lb.add_node("auth", light)

        counts = {"heavy": 0, "light": 0}
        for i in range(1000):
            result = lb.get_handler("auth", make_request(f"req-{i}"))
            counts[result.id] += 1

        # Heavy node should handle significantly more than light
        self.assertGreater(counts["heavy"], counts["light"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
