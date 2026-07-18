from typing import Optional
from models.Request import Request
from models.Node import Node
from models.Service import Service
from typing import Dict


class LoadBalancer:
    """
    The LoadBalancer class is a central component that manages the registration of services
    and nodes, routing requests to the appropriate nodes using the consistent hashing ring.
    """

    def __init__(self):
        """
        Initializes the LoadBalancer with an empty dictionary of services.
        """
        self.services: Dict[str, Service] = {}

    def register(self, service: Service) -> None:
        """
        Registers a new service with the load balancer.

        Args:
            service: The service to register.
        """
        if service.id in self.services:
            raise ValueError(f"Service {service.id} is already present")
        
        self.services[service.id] = service

    def add_node(self, service_id: str, node: Node) -> None:
        """
        Adds a new node to a specific service.

        Args:
            service_id: The ID of the service.
            node: The node to add.
        """
        if service_id not in self.services:
            raise ValueError(f"Service {service_id} is not present")
        
        self.services[service_id].router.add_node(node)

    def get_handler(self, service_id: str, request: Request) -> Optional[Node]:
        """
        Gets the appropriate node for a given request.

        Args:
            service_id: The ID of the service.
            request: The request to route.
        
        Returns:
            The node assigned to the request.
        """
        if service_id not in self.services:
            raise ValueError(f"Service {service_id} is not present")
        
        return self.services[service_id].router.get_assigned_node(request)

    def remove_node(self, service_id: str, node: Node) -> None:
        """
        Removes a node from a specific service.

        Args:
            service_id: The ID of the service.
            node: The node to remove.
        """
        if service_id not in self.services:
            raise ValueError(f"Service {service_id} is not present")
        
        self.services[service_id].router.remove_node(node)
