from dataclasses import dataclass

@dataclass(frozen=True)
class Request:
    id: str
    service_id: str
    method: str