import random
from typing import List
from models.participant import Participant
from models.prize import Prize

class LotteryEngine:
    def __init__(self):
        self.participants = []
        self.prizes = []
        
    def set_participants(self, participants: List[Participant]):
        self.participants = [p for p in participants if not p.is_winner]
        
    def set_prizes(self, prizes: List[Prize]):
        self.prizes = [p for p in prizes if p.remaining > 0]
        
    def draw(self, prize: Prize) -> Participant:
        if not self.participants or prize.remaining <= 0:
            return None
            
        winner = random.choice(self.participants)
        winner.is_winner = True
        winner.prize = prize.name
        prize.remaining -= 1
        
        self.participants.remove(winner)
        return winner
