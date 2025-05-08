import json
import os
from datetime import datetime
from .participant import Participant
from .prize import Prize

class DataManager:
    def __init__(self):
        self.data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        self.ensure_data_directory()
        
    def ensure_data_directory(self):
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
            
    def save_participants(self, participants: list[Participant]):
        data = [p.to_dict() for p in participants]
        self._save_json("participants.json", data)
        
    def save_prizes(self, prizes: list[Prize]):
        data = [p.to_dict() for p in prizes]
        self._save_json("prizes.json", data)
        
    def save_results(self, results: list):
        filename = f"results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
            
    def _save_json(self, filename: str, data: dict):
        filepath = os.path.join(self.data_dir, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
    def load_participants(self) -> list[Participant]:
        filepath = os.path.join(self.data_dir, "participants.json")
        if not os.path.exists(filepath):
            return []
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return [Participant(**item) for item in data]
        
    def load_prizes(self) -> list[Prize]:
        data = self._load_json("prizes.json")
        return [Prize.from_dict(item) for item in data]
        
    def _load_json(self, filename: str) -> list:
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            return []
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
