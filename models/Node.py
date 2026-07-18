from dataclasses import dataclass

@dataclass(frozen=True, eq=False)
class Node:
    id: str
    ip_address: str
    weight: int = 1

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Node):
            return NotImplemented
        return self.id == other.id

    def __hash__(self) -> int:
        return hash(self.id)
