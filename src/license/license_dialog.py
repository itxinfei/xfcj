"""
许可证激活对话框

提供用户友好的许可证激活界面
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable
import webbrowser
from .license_manager import license_manager


class LicenseDialog:
    """许可证激活对话框"""
    
    def __init__(self, parent, on_activated: Optional[Callable] = None):
        """
        初始化许可证对话框
        
        Args:
            parent: 父窗口
            on_activated: 激活成功回调函数
        """
        self.parent = parent
        self.on_activated = on_activated
        self.dialog = None
        self.result = False
        
    def show(self) -> bool:
        """显示对话框"""
        self._create_dialog()
        self._load_license_info()
        
        # 模态显示
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        self.dialog.focus_set()
        
        # 等待对话框关闭
        self.parent.wait_window(self.dialog)
        
        return self.result
    
    def _create_dialog(self) -> None:
        """创建对话框界面"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title("许可证管理")
        self.dialog.geometry("500x400")
        self.dialog.resizable(False, False)
        
        # 居中显示
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # 主框架
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(main_frame, text="🎉 专业抽奖系统 v5.0", 
                               font=('Microsoft YaHei UI', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # 许可证状态框架
        status_frame = ttk.LabelFrame(main_frame, text="许可证状态", padding="10")
        status_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.status_label = ttk.Label(status_frame, text="检查中...", 
                                     font=('Microsoft YaHei UI', 10))
        self.status_label.pack()
        
        self.usage_label = ttk.Label(status_frame, text="", 
                                    font=('Microsoft YaHei UI', 9))
        self.usage_label.pack(pady=(5, 0))
        
        # 激活框架
        activate_frame = ttk.LabelFrame(main_frame, text="激活许可证", padding="10")
        activate_frame.pack(fill=tk.X, pady=(0, 20))
        
        # 用户名输入
        ttk.Label(activate_frame, text="用户名:").pack(anchor=tk.W)
        self.username_entry = ttk.Entry(activate_frame, width=40)
        self.username_entry.pack(fill=tk.X, pady=(5, 10))
        
        # 许可证密钥输入
        ttk.Label(activate_frame, text="许可证密钥:").pack(anchor=tk.W)
        self.license_key_entry = ttk.Entry(activate_frame, width=40)
        self.license_key_entry.pack(fill=tk.X, pady=(5, 10))
        
        # 激活按钮
        self.activate_btn = ttk.Button(activate_frame, text="激活许可证", 
                                      command=self._activate_license)
        self.activate_btn.pack(pady=(10, 0))
        
        # 购买信息框架
        purchase_frame = ttk.LabelFrame(main_frame, text="购买许可证", padding="10")
        purchase_frame.pack(fill=tk.X, pady=(0, 20))
        
        purchase_info = ttk.Label(purchase_frame, 
                                 text="💰 专业版价格: ¥299 (永久使用)\n"
                                      "🎁 包含所有功能和免费更新\n"
                                      "📞 提供技术支持服务",
                                 font=('Microsoft YaHei UI', 9))
        purchase_info.pack()
        
        # 购买按钮
        purchase_btn = ttk.Button(purchase_frame, text="立即购买", 
                                 command=self._open_purchase_page)
        purchase_btn.pack(pady=(10, 0))
        
        # 底部按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="继续试用", 
                  command=self._continue_trial).pack(side=tk.LEFT)
        
        ttk.Button(button_frame, text="关闭", 
                  command=self._close_dialog).pack(side=tk.RIGHT)
        
        # 绑定回车键
        self.dialog.bind('<Return>', lambda e: self._activate_license())
        self.dialog.bind('<Escape>', lambda e: self._close_dialog())
    
    def _load_license_info(self) -> None:
        """加载许可证信息"""
        try:
            is_valid, status_msg, details = license_manager.check_license()
            license_info = license_manager.get_license_info()
            
            # 更新状态显示
            if is_valid:
                if license_info['is_activated']:
                    self.status_label.config(text=f"✅ {status_msg}", foreground='green')
                    self.usage_label.config(text=f"用户: {license_info.get('user_name', 'Unknown')}")
                    self.activate_btn.config(state='disabled')
                else:
                    self.status_label.config(text=f"⏰ {status_msg}", foreground='orange')
                    usage_count = license_info['usage_count']
                    trial_limit = license_info['trial_limit']
                    self.usage_label.config(text=f"已使用: {usage_count}/{trial_limit} 次")
            else:
                self.status_label.config(text=f"❌ {status_msg}", foreground='red')
                usage_count = license_info['usage_count']
                trial_limit = license_info['trial_limit']
                self.usage_label.config(text=f"试用已结束: {usage_count}/{trial_limit} 次")
                
        except Exception as e:
            self.status_label.config(text=f"❌ 状态检查失败: {e}", foreground='red')
    
    def _activate_license(self) -> None:
        """激活许可证"""
        try:
            username = self.username_entry.get().strip()
            license_key = self.license_key_entry.get().strip()
            
            if not username:
                messagebox.showerror("错误", "请输入用户名")
                return
            
            if not license_key:
                messagebox.showerror("错误", "请输入许可证密钥")
                return
            
            # 激活许可证
            success, message = license_manager.activate_license(username, license_key)
            
            if success:
                messagebox.showinfo("成功", message)
                self.result = True
                if self.on_activated:
                    self.on_activated()
                self._load_license_info()
            else:
                messagebox.showerror("激活失败", message)
                
        except Exception as e:
            messagebox.showerror("错误", f"激活过程中出错: {e}")
    
    def _continue_trial(self) -> None:
        """继续试用"""
        is_valid, status_msg, details = license_manager.check_license()
        
        if is_valid:
            self.result = True
            self._close_dialog()
        else:
            messagebox.showwarning("试用已结束", 
                                 "试用次数已用完，请购买许可证继续使用。\n\n"
                                 "感谢您对我们产品的支持！")
    
    def _open_purchase_page(self) -> None:
        """打开购买页面"""
        try:
            # 这里可以打开实际的购买页面
            purchase_url = "https://example.com/purchase"  # 替换为实际购买链接
            
            # 显示购买信息
            purchase_info = (
                "💰 专业抽奖系统许可证\n\n"
                "价格: ¥299 (永久使用)\n\n"
                "包含功能:\n"
                "• 无限次抽奖使用\n"
                "• 所有抽奖模式\n"
                "• 数据导入导出\n"
                "• 截图保存功能\n"
                "• 主题定制\n"
                "• 技术支持\n\n"
                "联系方式:\n"
                "📧 邮箱: 747011882@qq.com\n"
                "💬 微信: 请发邮件获取\n\n"
                "付款后请提供:\n"
                "1. 付款截图\n"
                "2. 机器ID: " + license_manager._get_machine_id() + "\n"
                "3. 使用者姓名\n\n"
                "我们将在24小时内发送许可证密钥"
            )
            
            messagebox.showinfo("购买信息", purchase_info)
            
        except Exception as e:
            messagebox.showerror("错误", f"打开购买页面失败: {e}")
    
    def _close_dialog(self) -> None:
        """关闭对话框"""
        self.dialog.destroy()


class TrialExpiredDialog:
    """试用过期对话框"""
    
    def __init__(self, parent):
        self.parent = parent
        self.result = False
    
    def show(self) -> bool:
        """显示试用过期对话框"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("试用已结束")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        
        # 居中显示
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # 主框架
        main_frame = ttk.Frame(dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 图标和标题
        title_label = ttk.Label(main_frame, text="⏰ 试用已结束", 
                               font=('Microsoft YaHei UI', 16, 'bold'))
        title_label.pack(pady=(0, 20))
        
        # 消息
        message_label = ttk.Label(main_frame, 
                                 text="感谢您试用专业抽奖系统！\n\n"
                                      "您的10次免费试用已用完。\n"
                                      "要继续使用，请购买许可证。\n\n"
                                      "💰 专业版仅需 ¥299 (永久使用)\n"
                                      "🎁 包含所有功能和技术支持",
                                 font=('Microsoft YaHei UI', 10),
                                 justify=tk.CENTER)
        message_label.pack(pady=(0, 20))
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="购买许可证", 
                  command=lambda: self._open_license_dialog(dialog)).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(button_frame, text="退出程序", 
                  command=lambda: self._exit_program(dialog)).pack(side=tk.RIGHT)
        
        # 等待对话框关闭
        self.parent.wait_window(dialog)
        
        return self.result
    
    def _open_license_dialog(self, dialog) -> None:
        """打开许可证对话框"""
        dialog.destroy()
        license_dialog = LicenseDialog(self.parent)
        self.result = license_dialog.show()
    
    def _exit_program(self, dialog) -> None:
        """退出程序"""
        dialog.destroy()
        self.parent.quit()
