


class Team:

    def __init__(self, name: str, strength: float) -> None:
        self.name = name
        self.strength = strength


    def __repr__(self):
        return f"{self.name}"