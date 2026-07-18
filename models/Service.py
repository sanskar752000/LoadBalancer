from dataclasses import dataclass, field
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from algorithms.router import Router

@dataclass
class Service:
    id: str
    router: "Router"
    methods: List[str] = field(default_factory=list)