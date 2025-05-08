import csv
import json
import shutil
from datetime import datetime
from pathlib import Path

class FileHandler:
    @staticmethod
    def import_participants(file_path: str) -> list:
        ext = Path(file_path).suffix.lower()
        if ext == '.csv':
            return FileHandler._import_csv(file_path)
        elif ext == '.txt':
            return FileHandler._import_txt(file_path)
        raise ValueError("不支持的文件格式")
    
    @staticmethod
    def _import_csv(file_path: str) -> list:
        participants = []
        with open(file_path, 'r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) >= 2:
                    participants.append({"id": row[0], "name": row[1]})
        return participants
    
    @staticmethod
    def _import_txt(file_path: str) -> list:
        participants = []
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                name = line.strip()
                if name:
                    participants.append({"name": name, "id": ""})
        return participants
    
    @staticmethod
    def export_results(results: list, file_path: str):
        with open(file_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["姓名", "编号", "奖项"])
            for result in results:
                writer.writerow([result["name"], result["id"], result["prize"]])
                
    @staticmethod
    def backup_data(source_dir: str):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = Path(source_dir) / f"backup_{timestamp}"
        shutil.copytree(source_dir, backup_dir)
