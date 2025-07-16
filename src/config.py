"""
配置管理模块

实现统一的配置管理系统，支持动态配置和主题切换
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional, Union, List
from dataclasses import dataclass, asdict
from enum import Enum
import logging

from .exceptions import ConfigError


class Theme(str, Enum):
    """主题枚举"""
    LIGHT = "light"
    DARK = "dark"
    COSMO = "cosmo"
    FLATLY = "flatly"
    JOURNAL = "journal"
    LITERA = "litera"
    LUMEN = "lumen"
    MINTY = "minty"
    PULSE = "pulse"
    SANDSTONE = "sandstone"
    UNITED = "united"
    YETI = "yeti"


class Language(str, Enum):
    """语言枚举"""
    CHINESE = "zh_CN"
    ENGLISH = "en_US"


@dataclass
class WindowConfig:
    """窗口配置"""
    width: int = 1400
    height: int = 900
    center_on_startup: bool = True
    resizable: bool = True
    fullscreen_on_startup: bool = False


@dataclass
class LotteryConfig:
    """抽奖配置"""
    animation_speed: int = 50  # 动画速度 (ms)
    animation_duration: int = 3000  # 动画持续时间 (ms)
    default_winners_count: int = 1
    allow_repeat_winners: bool = False
    auto_save_results: bool = True
    show_winner_details: bool = True


@dataclass
class UIConfig:
    """UI配置"""
    theme: Theme = Theme.COSMO
    font_family: str = "Microsoft YaHei UI"
    font_size: int = 12
    show_animations: bool = True
    auto_save: bool = True
    confirm_exit: bool = True
    show_tooltips: bool = True


@dataclass
class DataConfig:
    """数据配置"""
    data_directory: str = "data"
    auto_backup: bool = True
    backup_interval: int = 3600  # 自动备份间隔 (秒)
    max_backup_count: int = 10
    export_format: str = "csv"  # csv, xlsx, json


@dataclass
class LogConfig:
    """日志配置"""
    level: str = "INFO"
    file_path: str = "logs/lottery.log"
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5
    console_output: bool = True


@dataclass
class AppConfig:
    """应用程序配置"""
    app_name: str = "幸运抽奖系统"
    version: str = "2.0.0"
    language: Language = Language.CHINESE
    debug_mode: bool = False
    
    # 子配置
    window: WindowConfig = None
    lottery: LotteryConfig = None
    ui: UIConfig = None
    data: DataConfig = None
    log: LogConfig = None
    
    def __post_init__(self):
        """初始化后处理"""
        if self.window is None:
            self.window = WindowConfig()
        if self.lottery is None:
            self.lottery = LotteryConfig()
        if self.ui is None:
            self.ui = UIConfig()
        if self.data is None:
            self.data = DataConfig()
        if self.log is None:
            self.log = LogConfig()


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_file: Union[str, Path] = "data/settings.json"):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径
        """
        self.config_file = Path(config_file)
        self.logger = logging.getLogger(__name__)
        self._config = AppConfig()
        self._observers = []  # 配置变更观察者
        
        # 确保配置目录存在
        self.config_file.parent.mkdir(exist_ok=True)
        
        # 加载配置
        self.load_config()
    
    @property
    def config(self) -> AppConfig:
        """获取配置对象"""
        return self._config
    
    def load_config(self) -> None:
        """加载配置文件"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # 解析配置数据
                self._parse_config_data(data)
                self.logger.info("配置文件加载成功")
            else:
                # 使用默认配置并保存
                self.save_config()
                self.logger.info("使用默认配置")
                
        except Exception as e:
            self.logger.error(f"加载配置失败: {e}")
            raise ConfigError(f"加载配置失败: {e}")
    
    def save_config(self) -> None:
        """保存配置文件"""
        try:
            config_data = self._serialize_config()
            
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config_data, f, ensure_ascii=False, indent=2)
            
            self.logger.info("配置文件保存成功")
            
        except Exception as e:
            self.logger.error(f"保存配置失败: {e}")
            raise ConfigError(f"保存配置失败: {e}")
    
    def update_config(self, **kwargs) -> None:
        """更新配置"""
        try:
            old_config = asdict(self._config)
            
            # 更新配置
            for key, value in kwargs.items():
                if hasattr(self._config, key):
                    setattr(self._config, key, value)
                else:
                    # 尝试更新子配置
                    self._update_nested_config(key, value)
            
            # 保存配置
            self.save_config()
            
            # 通知观察者
            self._notify_observers(old_config, asdict(self._config))
            
        except Exception as e:
            raise ConfigError(f"更新配置失败: {e}")
    
    def get_config_value(self, key: str, default: Any = None) -> Any:
        """获取配置值（支持嵌套键）"""
        try:
            keys = key.split('.')
            value = self._config
            
            for k in keys:
                if hasattr(value, k):
                    value = getattr(value, k)
                else:
                    return default
            
            return value
            
        except Exception:
            return default
    
    def set_config_value(self, key: str, value: Any) -> None:
        """设置配置值（支持嵌套键）"""
        try:
            keys = key.split('.')
            config_obj = self._config
            
            # 导航到目标对象
            for k in keys[:-1]:
                if hasattr(config_obj, k):
                    config_obj = getattr(config_obj, k)
                else:
                    raise ConfigError(f"配置键不存在: {k}")
            
            # 设置值
            final_key = keys[-1]
            if hasattr(config_obj, final_key):
                setattr(config_obj, final_key, value)
                self.save_config()
            else:
                raise ConfigError(f"配置键不存在: {final_key}")
                
        except Exception as e:
            raise ConfigError(f"设置配置值失败: {e}")
    
    def reset_to_defaults(self) -> None:
        """重置为默认配置"""
        self._config = AppConfig()
        self.save_config()
        self.logger.info("配置已重置为默认值")
    
    def add_observer(self, callback) -> None:
        """添加配置变更观察者"""
        self._observers.append(callback)
    
    def remove_observer(self, callback) -> None:
        """移除配置变更观察者"""
        if callback in self._observers:
            self._observers.remove(callback)
    
    def _parse_config_data(self, data: Dict[str, Any]) -> None:
        """解析配置数据"""
        # 基本配置
        self._config.app_name = data.get('app_name', self._config.app_name)
        self._config.version = data.get('version', self._config.version)
        self._config.language = Language(data.get('language', self._config.language.value))
        self._config.debug_mode = data.get('debug_mode', self._config.debug_mode)
        
        # 窗口配置
        if 'window' in data:
            window_data = data['window']
            self._config.window = WindowConfig(
                width=window_data.get('width', self._config.window.width),
                height=window_data.get('height', self._config.window.height),
                center_on_startup=window_data.get('center_on_startup', self._config.window.center_on_startup),
                resizable=window_data.get('resizable', self._config.window.resizable),
                fullscreen_on_startup=window_data.get('fullscreen_on_startup', self._config.window.fullscreen_on_startup)
            )
        
        # 抽奖配置
        if 'lottery' in data:
            lottery_data = data['lottery']
            self._config.lottery = LotteryConfig(
                animation_speed=lottery_data.get('animation_speed', self._config.lottery.animation_speed),
                animation_duration=lottery_data.get('animation_duration', self._config.lottery.animation_duration),
                default_winners_count=lottery_data.get('default_winners_count', self._config.lottery.default_winners_count),
                allow_repeat_winners=lottery_data.get('allow_repeat_winners', self._config.lottery.allow_repeat_winners),
                auto_save_results=lottery_data.get('auto_save_results', self._config.lottery.auto_save_results),
                show_winner_details=lottery_data.get('show_winner_details', self._config.lottery.show_winner_details)
            )
        
        # UI配置
        if 'ui' in data:
            ui_data = data['ui']
            self._config.ui = UIConfig(
                theme=Theme(ui_data.get('theme', self._config.ui.theme.value)),
                font_family=ui_data.get('font_family', self._config.ui.font_family),
                font_size=ui_data.get('font_size', self._config.ui.font_size),
                show_animations=ui_data.get('show_animations', self._config.ui.show_animations),
                auto_save=ui_data.get('auto_save', self._config.ui.auto_save),
                confirm_exit=ui_data.get('confirm_exit', self._config.ui.confirm_exit),
                show_tooltips=ui_data.get('show_tooltips', self._config.ui.show_tooltips)
            )
    
    def _serialize_config(self) -> Dict[str, Any]:
        """序列化配置为字典"""
        return {
            'app_name': self._config.app_name,
            'version': self._config.version,
            'language': self._config.language.value,
            'debug_mode': self._config.debug_mode,
            'window': asdict(self._config.window),
            'lottery': asdict(self._config.lottery),
            'ui': asdict(self._config.ui),
            'data': asdict(self._config.data),
            'log': asdict(self._config.log)
        }
    
    def _update_nested_config(self, key: str, value: Any) -> None:
        """更新嵌套配置"""
        if '.' in key:
            self.set_config_value(key, value)
        else:
            raise ConfigError(f"未知的配置键: {key}")
    
    def _notify_observers(self, old_config: Dict[str, Any], new_config: Dict[str, Any]) -> None:
        """通知配置变更观察者"""
        for callback in self._observers:
            try:
                callback(old_config, new_config)
            except Exception as e:
                self.logger.error(f"通知观察者失败: {e}")
