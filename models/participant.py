class Participant:
    def __init__(self, name: str, id: str = None):
        self.name = name
        self.id = id
        self.is_winner = False
        self.prize = None

    def to_dict(self):
        return {
            "name": self.name,
            "id": self.id,
            "is_winner": self.is_winner,
            "prize": self.prize
        }

    @classmethod
    def from_dict(cls, data: dict):
        participant = cls(data["name"], data["id"])
        participant.is_winner = data.get("is_winner", False)
        participant.prize = data.get("prize", None)
        return participant

    @property
    def is_eligible(self):
        """检查是否有资格参与抽奖"""
        return not self.is_winner and not self.prize
    
    @classmethod
    def get_winners(cls, participants):
        """获取所有中奖者"""
        return [p for p in participants if p.is_winner]
