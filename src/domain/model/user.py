from dataclasses import dataclass
import uuid

@dataclass
class User:
    uuid: str
    login: str
    password: str
