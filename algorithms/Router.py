from models.Request import Request
from models.Node import Node
from abc import ABC, abstractmethod

class Router(ABC):

    @abstractmethod
    def add_node(self, node: Node):
        pass

    @abstractmethod
    def remove_node(self, node: Node):
        pass

    @abstractmethod
    def get_assigned_node(self, request: Request):
        pass