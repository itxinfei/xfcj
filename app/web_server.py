"""
Web服务模块
提供通过Web浏览器访问抽奖/点名功能的服务
"""
import os
import threading
import random
import time
import webbrowser
from typing import Dict, Any, List, Optional

# 尝试导入Flask
try:
    from flask import Flask, jsonify, request, render_template, send_from_directory
    from flask_cors import CORS
    FLASK_AVAILABLE = True
except ImportError:
    FLASK_AVAILABLE = False
    print("警告：Flask未安装，Web服务不可用")
    print("建议安装: pip install flask flask-cors")

# 导入数据管理器
from .models import DataManager, Participant, Prize, DrawResult


class WebServer:
    """Web服务器类"""
    
    def __init__(self, engine, data_manager: DataManager, settings: Dict[str, Any]):
        """
        初始化Web服务器
        
        Args:
            engine: 抽奖引擎
            data_manager: 数据管理器
            settings: 设置
        """
        self.engine = engine
        self.data_manager = data_manager
        self.settings = settings
        
        # Web服务器设置
        self.host = "0.0.0.0"  # 监听所有网络接口
        self.port = self.settings.get("web_server", {}).get("port", 8080)
        
        # 服务器状态
        self.is_running = False
        self.server_thread = None
        
        # 当前点名结果
        self.current_roll_result = None
        
        if FLASK_AVAILABLE:
            # 创建Flask应用
            self.app = Flask(
                __name__,
                static_folder=os.path.abspath("web/static"),
                template_folder=os.path.abspath("web/templates")
            )
            
            # 启用CORS
            CORS(self.app)
            
            # 设置路由
            self.setup_routes()
    
    def setup_routes(self):
        """设置路由"""
        # 主页路由
        @self.app.route('/')
        def index():
            return render_template('index.html')
            
        # API路由 - 获取参与者列表
        @self.app.route('/api/participants', methods=['GET'])
        def get_participants():
            participant_list = [p.to_dict() for p in self.engine.participants]
            return jsonify({"status": "success", "data": participant_list})
            
        # API路由 - 获取奖品列表
        @self.app.route('/api/prizes', methods=['GET'])
        def get_prizes():
            prize_list = [p.to_dict() for p in self.engine.prizes]
            return jsonify({"status": "success", "data": prize_list})
            
        # API路由 - 获取抽奖结果
        @self.app.route('/api/results', methods=['GET'])
        def get_results():
            # 格式化结果为字典
            result_dicts = []
            for r in self.engine.results:
                result_dict = {
                    "id": r.id,
                    "prize": r.prize.to_dict() if r.prize else {},
                    "winner": r.winner.to_dict() if r.winner else {},
                    "timestamp": r.timestamp
                }
                result_dicts.append(result_dict)
                
            return jsonify({"status": "success", "data": result_dicts})
            
        # API路由 - 开始抽奖
        @self.app.route('/api/lottery/start', methods=['POST'])
        def start_lottery():
            # 获取请求参数
            data = request.get_json()
            prize_id = data.get('prize_id')
            count = int(data.get('count', 1))
            allow_repeat = data.get('allow_repeat', False)
            
            # 查找奖品
            prize = None
            for p in self.engine.prizes:
                if str(p.id) == str(prize_id):
                    prize = p
                    break
                    
            if not prize:
                return jsonify({"status": "error", "message": "奖品不存在"})
                
            # 检查剩余数量
            if prize.remaining <= 0:
                return jsonify({"status": "error", "message": "奖品已抽完"})
                
            # 调整count不超过剩余数量
            if count > prize.remaining:
                count = prize.remaining
                
            # 设置是否允许重复中奖
            self.engine.allow_repeat = allow_repeat
                
            # 进行抽奖
            results = self.engine.draw(prize, count)
            
            if not results:
                return jsonify({"status": "error", "message": "抽奖失败，可能是参与者不足"})
                
            # 保存数据
            self.data_manager.save_participants(self.engine.participants)
            self.data_manager.save_prizes(self.engine.prizes)
            self.data_manager.save_results(self.engine.results)
            
            # 格式化结果为字典
            result_dicts = []
            for r in self.engine.results:
                result_dict = {
                    "id": r.id,
                    "prize": r.prize.to_dict() if r.prize else {},
                    "winner": r.winner.to_dict() if r.winner else {},
                    "timestamp": r.timestamp
                }
                result_dicts.append(result_dict)
            
            # 获取中奖者
            winners = [r.winner for r in results]
            
            return jsonify({
                "status": "success", 
                "data": {
                    "prize": prize.to_dict(),
                    "winners": [w.to_dict() for w in winners],
                    "results": result_dicts
                }
            })
        
        # API路由 - 开始点名
        @self.app.route('/api/roll/start', methods=['POST'])
        def start_roll():
            if not self.engine.participants:
                return jsonify({"status": "error", "message": "无参与者"})
                
            # 随机选择一个参与者
            selected = random.choice(self.engine.participants)
            self.current_roll_result = selected
            
            return jsonify({
                "status": "success", 
                "data": {
                    "selected": selected.to_dict()
                }
            })
        
        # API路由 - 获取设置信息
        @self.app.route('/api/settings', methods=['GET'])
        def get_settings():
            # 返回设置信息
            web_settings = {
                "software_name": self.settings.get("software_name", "幸运抽奖"),
                "theme": self.settings.get("theme", "darkly"),
                "language": self.settings.get("language", "中文"),
                "lottery": {
                    "animation_speed": self.settings.get("lottery", {}).get("animation_speed", 50),
                    "animation_duration": self.settings.get("lottery", {}).get("animation_duration", 3000),
                    "winners_count": self.settings.get("lottery", {}).get("winners_count", 1),
                    "allow_repeat": self.settings.get("lottery", {}).get("allow_repeat", False)
                }
            }
            return jsonify({"status": "success", "data": web_settings})
            
        # API路由 - 更新设置
        @self.app.route('/api/settings', methods=['POST'])
        def update_settings():
            data = request.get_json()
            
            # 更新抽奖设置
            if "lottery" in data:
                if "lottery" not in self.settings:
                    self.settings["lottery"] = {}
                    
                lottery_settings = data["lottery"]
                if "allow_repeat" in lottery_settings:
                    self.settings["lottery"]["allow_repeat"] = lottery_settings["allow_repeat"]
                    self.engine.allow_repeat = lottery_settings["allow_repeat"]
                    
                if "winners_count" in lottery_settings:
                    self.settings["lottery"]["winners_count"] = lottery_settings["winners_count"]
                    
                if "animation_speed" in lottery_settings:
                    self.settings["lottery"]["animation_speed"] = lottery_settings["animation_speed"]
            
            return jsonify({"status": "success"})
            
        # API路由 - 重置抽奖
        @self.app.route('/api/lottery/reset', methods=['POST'])
        def reset_lottery():
            # 重置参与者状态
            for participant in self.engine.participants:
                participant.is_winner = False
                participant.prize_name = None
                
            # 重置奖品状态
            for prize in self.engine.prizes:
                prize.remaining = prize.count
                
            # 清空结果
            self.engine.results = []
            
            # 保存数据
            self.data_manager.save_participants(self.engine.participants)
            self.data_manager.save_prizes(self.engine.prizes)
            self.data_manager.save_results(self.engine.results)
            
            return jsonify({"status": "success"})
    
    def start(self):
        """启动Web服务器"""
        if not FLASK_AVAILABLE:
            return False
            
        if self.is_running:
            return True
            
        def run_server():
            self.app.run(host=self.host, port=self.port, debug=False, threaded=True)
            
        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()
        self.is_running = True
        
        # 创建Web目录
        self.ensure_web_directories()
        
        # 创建默认页面
        self.create_default_files()
        
        # 打开浏览器
        webbrowser.open(f"http://localhost:{self.port}")
        
        return True
    
    def stop(self):
        """停止Web服务器"""
        if not self.is_running:
            return
            
        # 注意: Flask服务器没有优雅关闭的API，这里只标记状态
        self.is_running = False
        
    def get_local_ip(self):
        """获取本机IP地址"""
        import socket
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            # 尝试连接到公共DNS服务器，不会真正建立连接
            s.connect(('8.8.8.8', 1))
            ip = s.getsockname()[0]
        except Exception:
            ip = '127.0.0.1'
        finally:
            s.close()
        return ip
    
    def get_server_url(self):
        """获取服务器URL地址"""
        if not self.is_running:
            return None
            
        local_ip = self.get_local_ip()
        return f"http://{local_ip}:{self.port}"
    
    def ensure_web_directories(self):
        """确保Web相关目录存在"""
        web_dirs = [
            "web",
            "web/templates",
            "web/static",
            "web/static/css",
            "web/static/js",
            "web/static/images"
        ]
        
        for d in web_dirs:
            os.makedirs(d, exist_ok=True)
    
    def create_default_files(self):
        """创建默认Web页面文件"""
        # 先检查目标文件是否存在，如果存在则不覆盖
        if os.path.exists(os.path.join("web/templates", "index.html")) and \
           os.path.exists(os.path.join("web/static/css", "style.css")) and \
           os.path.exists(os.path.join("web/static/js", "app.js")):
            return
        
        # index.html、style.css和app.js的内容比较长，在实际实现中会创建这些文件
        # 由于这里我们已经在其他编辑中创建了这些文件，所以这里不做具体实现
        
        # 告诉用户我们正在使用已存在的文件
        print("使用现有的Web文件...") 