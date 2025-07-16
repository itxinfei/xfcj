"""
截图工具模块

实现抽奖结果的自动截图保存功能
"""

import os
import tkinter as tk
from datetime import datetime
from pathlib import Path
from typing import Optional, Tuple, Dict, Any
import logging

try:
    from PIL import Image, ImageGrab, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False


class ScreenshotManager:
    """截图管理器"""
    
    def __init__(self, save_directory: str = "screenshots"):
        """
        初始化截图管理器
        
        Args:
            save_directory: 截图保存目录
        """
        self.save_directory = Path(save_directory)
        self.logger = logging.getLogger(__name__)
        
        # 确保目录存在
        self.save_directory.mkdir(exist_ok=True)
        
        # 检查依赖
        if not PIL_AVAILABLE and not PYAUTOGUI_AVAILABLE:
            self.logger.warning("PIL和pyautogui都不可用，截图功能将被禁用")
    
    def is_available(self) -> bool:
        """检查截图功能是否可用"""
        return PIL_AVAILABLE or PYAUTOGUI_AVAILABLE
    
    def capture_window(self, window: tk.Tk, filename: Optional[str] = None,
                      add_watermark: bool = True) -> Optional[str]:
        """
        截取指定窗口

        Args:
            window: 要截取的窗口
            filename: 保存文件名（不包含扩展名）
            add_watermark: 是否添加水印

        Returns:
            保存的文件路径，失败返回None
        """
        try:
            if not self.is_available():
                self.logger.error("截图功能不可用")
                return None

            self.logger.info("开始窗口截图...")

            # 获取窗口位置和大小
            window.update_idletasks()
            x = window.winfo_rootx()
            y = window.winfo_rooty()
            width = window.winfo_width()
            height = window.winfo_height()

            self.logger.info(f"窗口位置: ({x}, {y}), 大小: {width}x{height}")

            # 截取屏幕
            if PIL_AVAILABLE:
                self.logger.info("使用PIL进行截图...")
                screenshot = ImageGrab.grab(bbox=(x, y, x + width, y + height))
            else:
                # 使用pyautogui作为备选
                self.logger.info("使用pyautogui进行截图...")
                screenshot = pyautogui.screenshot(region=(x, y, width, height))

            self.logger.info(f"截图完成，图片大小: {screenshot.size}")

            # 添加水印
            if add_watermark:
                self.logger.info("添加水印...")
                screenshot = self._add_watermark(screenshot)

            # 生成文件名
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"lottery_result_{timestamp}"

            # 确保文件名安全
            filename = "".join(c for c in filename if c.isalnum() or c in "._-")

            # 保存文件
            file_path = self.save_directory / f"{filename}.png"
            self.logger.info(f"保存截图到: {file_path}")

            screenshot.save(file_path, "PNG")

            # 验证文件是否保存成功
            if file_path.exists():
                file_size = file_path.stat().st_size
                self.logger.info(f"截图已保存: {file_path}, 大小: {file_size} 字节")
                return str(file_path)
            else:
                self.logger.error("截图文件保存失败")
                return None

        except Exception as e:
            self.logger.error(f"截图失败: {e}")
            import traceback
            self.logger.error(f"详细错误: {traceback.format_exc()}")
            return None
    
    def capture_fullscreen(self, filename: Optional[str] = None) -> Optional[str]:
        """
        截取全屏
        
        Args:
            filename: 保存文件名（不包含扩展名）
            
        Returns:
            保存的文件路径，失败返回None
        """
        try:
            if not self.is_available():
                self.logger.error("截图功能不可用")
                return None
            
            # 截取全屏
            if PIL_AVAILABLE:
                screenshot = ImageGrab.grab()
            else:
                screenshot = pyautogui.screenshot()
            
            # 生成文件名
            if not filename:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"fullscreen_{timestamp}"
            
            # 保存文件
            file_path = self.save_directory / f"{filename}.png"
            screenshot.save(file_path, "PNG")
            
            self.logger.info(f"全屏截图已保存: {file_path}")
            return str(file_path)
            
        except Exception as e:
            self.logger.error(f"全屏截图失败: {e}")
            return None
    
    def capture_lottery_result(self, window: tk.Tk, winner_info: Dict[str, Any]) -> Optional[str]:
        """
        截取抽奖结果
        
        Args:
            window: 抽奖窗口
            winner_info: 中奖者信息
            
        Returns:
            保存的文件路径，失败返回None
        """
        try:
            # 生成包含中奖信息的文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            winner_name = winner_info.get('name', 'unknown').replace(' ', '_')
            prize_name = winner_info.get('prize', 'unknown').replace(' ', '_')
            filename = f"lottery_{timestamp}_{winner_name}_{prize_name}"
            
            return self.capture_window(window, filename, add_watermark=True)
            
        except Exception as e:
            self.logger.error(f"抽奖结果截图失败: {e}")
            return None
    
    def _add_watermark(self, image: Image.Image) -> Image.Image:
        """
        添加水印
        
        Args:
            image: 原始图片
            
        Returns:
            添加水印后的图片
        """
        try:
            if not PIL_AVAILABLE:
                return image
            
            # 创建水印
            watermark_text = f"抽奖系统 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            # 创建绘图对象
            draw = ImageDraw.Draw(image)
            
            # 尝试加载字体
            try:
                font = ImageFont.truetype("msyh.ttc", 24)  # 微软雅黑
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 24)
                except:
                    font = ImageFont.load_default()
            
            # 计算文本大小和位置
            bbox = draw.textbbox((0, 0), watermark_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # 水印位置（右下角）
            x = image.width - text_width - 20
            y = image.height - text_height - 20
            
            # 绘制半透明背景
            overlay = Image.new('RGBA', image.size, (255, 255, 255, 0))
            overlay_draw = ImageDraw.Draw(overlay)
            overlay_draw.rectangle([x-10, y-5, x+text_width+10, y+text_height+5], 
                                 fill=(0, 0, 0, 128))
            
            # 合并背景
            image = Image.alpha_composite(image.convert('RGBA'), overlay)
            
            # 绘制文本
            draw = ImageDraw.Draw(image)
            draw.text((x, y), watermark_text, font=font, fill=(255, 255, 255, 255))
            
            return image.convert('RGB')
            
        except Exception as e:
            self.logger.warning(f"添加水印失败: {e}")
            return image
    
    def get_screenshot_list(self) -> list:
        """
        获取截图文件列表
        
        Returns:
            截图文件路径列表
        """
        try:
            screenshots = []
            for file_path in self.save_directory.glob("*.png"):
                screenshots.append({
                    'path': str(file_path),
                    'name': file_path.name,
                    'size': file_path.stat().st_size,
                    'created': datetime.fromtimestamp(file_path.stat().st_ctime)
                })
            
            # 按创建时间排序
            screenshots.sort(key=lambda x: x['created'], reverse=True)
            return screenshots
            
        except Exception as e:
            self.logger.error(f"获取截图列表失败: {e}")
            return []
    
    def cleanup_old_screenshots(self, max_count: int = 100) -> None:
        """
        清理旧截图
        
        Args:
            max_count: 保留的最大截图数量
        """
        try:
            screenshots = self.get_screenshot_list()
            
            if len(screenshots) > max_count:
                # 删除多余的截图
                for screenshot in screenshots[max_count:]:
                    Path(screenshot['path']).unlink()
                    self.logger.info(f"已删除旧截图: {screenshot['name']}")
                    
        except Exception as e:
            self.logger.error(f"清理截图失败: {e}")


# 全局截图管理器实例
screenshot_manager = ScreenshotManager()
