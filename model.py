"""Estruturas compartilhadas pelo frontend RespawnScript."""
from dataclasses import dataclass, field, asdict

@dataclass
class Diagnostic:
    phase: str
    message: str
    line: int
    column: int

@dataclass
class Node:
    kind: str
    value: object = None
    children: list = field(default_factory=list)
    line: int = 1
    column: int = 1

    def to_dict(self):
        return asdict(self)

    def tree(self, indent=0):
        label = self.kind + (f" [{self.value}]" if self.value is not None else "")
        lines = ["  " * indent + f"{label} @{self.line}:{self.column}"]
        for child in self.children:
            lines.extend(child.tree(indent + 1))
        return lines
