"""
数据管理模块

实现可靠的数据存储、加载、备份和恢复功能
"""

import json
import csv
import shutil
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from datetime import datetime
import logging
import pandas as pd

from .models import Participant, Prize, LotteryResult, LotterySession
from .exceptions import DataError, ValidationError


class DataManager:
    """数据管理器"""
    
    def __init__(self, data_dir: Union[str, Path] = "data"):
        """
        初始化数据管理器
        
        Args:
            data_dir: 数据目录路径
        """
        self.data_dir = Path(data_dir)
        self.backup_dir = self.data_dir / "backups"
        self.logger = logging.getLogger(__name__)
        
        # 确保目录存在
        self._ensure_directories()
        
        # 文件路径配置
        self.files = {
            "sessions": self.data_dir / "sessions.json",
            "participants": self.data_dir / "participants.json",
            "prizes": self.data_dir / "prizes.json",
            "results": self.data_dir / "results.json",
            "settings": self.data_dir / "settings.json"
        }
    
    def _ensure_directories(self) -> None:
        """确保必要的目录存在"""
        self.data_dir.mkdir(exist_ok=True)
        self.backup_dir.mkdir(exist_ok=True)
    
    def save_session(self, session: LotterySession) -> None:
        """保存抽奖会话"""
        try:
            sessions = self.load_all_sessions()
            
            # 更新或添加会话
            updated = False
            for i, existing_session in enumerate(sessions):
                if existing_session.id == session.id:
                    sessions[i] = session
                    updated = True
                    break
            
            if not updated:
                sessions.append(session)
            
            # 保存到文件
            self._save_json_file(
                self.files["sessions"],
                [s.dict() for s in sessions]
            )
            
            self.logger.info(f"会话已保存: {session.name}")
            
        except Exception as e:
            raise DataError(f"保存会话失败: {e}", "save_session", str(self.files["sessions"]))
    
    def load_session(self, session_id: str) -> Optional[LotterySession]:
        """加载指定的抽奖会话"""
        try:
            sessions = self.load_all_sessions()
            for session in sessions:
                if session.id == session_id:
                    return session
            return None
            
        except Exception as e:
            raise DataError(f"加载会话失败: {e}", "load_session")
    
    def load_all_sessions(self) -> List[LotterySession]:
        """加载所有抽奖会话"""
        try:
            if not self.files["sessions"].exists():
                return []
            
            data = self._load_json_file(self.files["sessions"])
            sessions = []
            
            for session_data in data:
                try:
                    session = LotterySession(**session_data)
                    sessions.append(session)
                except Exception as e:
                    self.logger.warning(f"跳过无效会话数据: {e}")
            
            return sessions
            
        except Exception as e:
            raise DataError(f"加载会话列表失败: {e}", "load_all_sessions")
    
    def delete_session(self, session_id: str) -> bool:
        """删除抽奖会话"""
        try:
            sessions = self.load_all_sessions()
            original_count = len(sessions)
            
            sessions = [s for s in sessions if s.id != session_id]
            
            if len(sessions) < original_count:
                self._save_json_file(
                    self.files["sessions"],
                    [s.dict() for s in sessions]
                )
                self.logger.info(f"会话已删除: {session_id}")
                return True
            
            return False
            
        except Exception as e:
            raise DataError(f"删除会话失败: {e}", "delete_session")
    
    def import_participants_from_csv(self, file_path: Union[str, Path]) -> List[Participant]:
        """从CSV文件导入参与者"""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                raise DataError(f"文件不存在: {file_path}")
            
            df = pd.read_csv(file_path, encoding='utf-8')
            participants = []
            
            # 必需的列
            required_columns = ['name']
            for col in required_columns:
                if col not in df.columns:
                    raise DataError(f"CSV文件缺少必需列: {col}")
            
            for index, row in df.iterrows():
                try:
                    participant_data = {
                        'name': str(row['name']).strip(),
                        'employee_id': str(row.get('employee_id', '')).strip() or None,
                        'department': str(row.get('department', '')).strip() or None,
                        'phone': str(row.get('phone', '')).strip() or None,
                        'email': str(row.get('email', '')).strip() or None,
                        'weight': float(row.get('weight', 1.0))
                    }
                    
                    participant = Participant(**participant_data)
                    participants.append(participant)
                    
                except Exception as e:
                    self.logger.warning(f"跳过第 {index + 1} 行数据: {e}")
            
            self.logger.info(f"成功导入 {len(participants)} 个参与者")
            return participants
            
        except Exception as e:
            raise DataError(f"导入参与者失败: {e}", "import_participants_from_csv", str(file_path))
    
    def import_prizes_from_csv(self, file_path: Union[str, Path]) -> List[Prize]:
        """从CSV文件导入奖品"""
        try:
            file_path = Path(file_path)
            if not file_path.exists():
                raise DataError(f"文件不存在: {file_path}")
            
            df = pd.read_csv(file_path, encoding='utf-8')
            prizes = []
            
            # 必需的列
            required_columns = ['name', 'total_quantity']
            for col in required_columns:
                if col not in df.columns:
                    raise DataError(f"CSV文件缺少必需列: {col}")
            
            for index, row in df.iterrows():
                try:
                    total_qty = int(row['total_quantity'])
                    prize_data = {
                        'name': str(row['name']).strip(),
                        'description': str(row.get('description', '')).strip() or None,
                        'total_quantity': total_qty,
                        'remaining_quantity': total_qty,
                        'value': float(row.get('value', 0)) if pd.notna(row.get('value')) else None,
                        'priority': int(row.get('priority', 0))
                    }
                    
                    prize = Prize(**prize_data)
                    prizes.append(prize)
                    
                except Exception as e:
                    self.logger.warning(f"跳过第 {index + 1} 行数据: {e}")
            
            self.logger.info(f"成功导入 {len(prizes)} 个奖品")
            return prizes
            
        except Exception as e:
            raise DataError(f"导入奖品失败: {e}", "import_prizes_from_csv", str(file_path))
    
    def export_results_to_csv(self, results: List[LotteryResult], file_path: Union[str, Path]) -> None:
        """导出抽奖结果到CSV文件"""
        try:
            file_path = Path(file_path)
            
            # 准备数据
            data = []
            for result in results:
                data.append({
                    '抽奖时间': result.draw_time.strftime('%Y-%m-%d %H:%M:%S'),
                    '中奖者姓名': result.participant.name,
                    '员工编号': result.participant.employee_id or '',
                    '部门': result.participant.department or '',
                    '电话': result.participant.phone or '',
                    '邮箱': result.participant.email or '',
                    '奖品名称': result.prize.name,
                    '奖品描述': result.prize.description or '',
                    '奖品价值': result.prize.value or '',
                    '抽奖模式': result.draw_mode
                })
            
            df = pd.DataFrame(data)
            df.to_csv(file_path, index=False, encoding='utf-8-sig')
            
            self.logger.info(f"结果已导出到: {file_path}")
            
        except Exception as e:
            raise DataError(f"导出结果失败: {e}", "export_results_to_csv", str(file_path))
    
    def create_backup(self, backup_name: Optional[str] = None) -> Path:
        """创建数据备份"""
        try:
            if backup_name is None:
                backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            backup_path = self.backup_dir / backup_name
            backup_path.mkdir(exist_ok=True)
            
            # 备份所有数据文件
            for name, file_path in self.files.items():
                if file_path.exists():
                    shutil.copy2(file_path, backup_path / file_path.name)
            
            self.logger.info(f"备份已创建: {backup_path}")
            return backup_path
            
        except Exception as e:
            raise DataError(f"创建备份失败: {e}", "create_backup")
    
    def restore_backup(self, backup_path: Union[str, Path]) -> None:
        """恢复数据备份"""
        try:
            backup_path = Path(backup_path)
            if not backup_path.exists():
                raise DataError(f"备份路径不存在: {backup_path}")
            
            # 恢复所有数据文件
            for name, file_path in self.files.items():
                backup_file = backup_path / file_path.name
                if backup_file.exists():
                    shutil.copy2(backup_file, file_path)
            
            self.logger.info(f"备份已恢复: {backup_path}")
            
        except Exception as e:
            raise DataError(f"恢复备份失败: {e}", "restore_backup")
    
    def _load_json_file(self, file_path: Path) -> Any:
        """加载JSON文件"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise DataError(f"JSON文件格式错误: {e}", "load_json", str(file_path))
        except Exception as e:
            raise DataError(f"读取文件失败: {e}", "load_json", str(file_path))
    
    def _save_json_file(self, file_path: Path, data: Any) -> None:
        """保存JSON文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            raise DataError(f"保存文件失败: {e}", "save_json", str(file_path))
