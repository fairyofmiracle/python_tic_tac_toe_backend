from dataclasses import dataclass

@dataclass
class SignupRequest:
    login: str
    password: str

    def to_dict(self):
        return {
            "login": self.login,
            "password": self.password
        }
