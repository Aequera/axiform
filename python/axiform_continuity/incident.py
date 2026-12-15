"""Explicitly declared incidents for the local simulation."""
from dataclasses import dataclass


@dataclass
class Incident:
    dependency: str
    active: bool = True
    compromised: bool = False

    def end(self):
        self.active = False
