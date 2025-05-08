class Prize:
    def __init__(self, name: str, count: int, probability: float):
        self.name = name
        self.count = count
        self.probability = probability
        self.remaining = count

    def to_dict(self):
        return {
            "name": self.name,
            "count": self.count,
            "probability": self.probability,
            "remaining": self.remaining
        }

    @classmethod
    def from_dict(cls, data: dict):
        prize = cls(data["name"], data["count"], data["probability"])
        prize.remaining = data.get("remaining", data["count"])
        return prize
