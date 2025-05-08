import json
import random
from datetime import datetime

class LotterySystem:
    def __init__(self):
        self.participants = []  # 参与者列表
        self.prizes = []        # 奖项列表
        self.results = []       # 抽奖结果
        
    def add_participant(self, name, id=""):
        participant = {"name": name, "id": id}
        self.participants.append(participant)
        return participant
        
    def add_prize(self, name, count, probability):
        prize = {
            "name": name,
            "count": count,
            "probability": probability,
            "remaining": count
        }
        self.prizes.append(prize)
        return prize
        
    def remove_participant(self, name):
        self.participants = [p for p in self.participants if p['name'] != name]
        
    def remove_prize(self, name):
        self.prizes = [p for p in self.prizes if p['name'] != name]
        
    def draw(self, exclude_winners=True):
        if not self.participants or not self.prizes:
            return None
            
        available_prizes = [p for p in self.prizes if p["remaining"] > 0]
        if not available_prizes:
            return None
            
        # 排除已中奖者
        available_participants = self.participants.copy()
        if exclude_winners:
            winners = [r["winner"] for r in self.results]
            available_participants = [p for p in available_participants 
                                   if p not in winners]
        
        if not available_participants:
            return None
            
        # 随机选择获奖者
        winner = random.choice(available_participants)
        prize = random.choice(available_prizes)
        prize["remaining"] -= 1
        
        result = {
            "winner": winner,
            "prize": prize["name"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.results.append(result)
        return result
        
    def save_data(self, filepath):
        data = {
            "participants": self.participants,
            "prizes": self.prizes,
            "results": self.results
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
    def load_data(self, filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.participants = data.get("participants", [])
                self.prizes = data.get("prizes", [])
                self.results = data.get("results", [])
        except:
            pass
