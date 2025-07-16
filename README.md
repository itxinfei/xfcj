# 🎉 幸运抽奖系统 v2.0

一个功能完整、架构清晰、稳定可靠的现代化抽奖系统。

## ✨ 主要特性

### 🏗️ 架构优势
- **清晰的分层架构**：数据层、业务层、表现层完全分离
- **稳定的数据模型**：使用 Pydantic 进行数据验证和类型安全
- **可靠的抽奖算法**：确保公平性、稳定性和可重现性
- **完善的错误处理**：优雅的异常处理和用户提示
- **全面的测试覆盖**：单元测试、集成测试保证代码质量

### 🎯 功能特性
- **多种抽奖模式**：随机抽奖、权重抽奖、顺序抽奖
- **参与者管理**：支持批量导入、编辑、分组管理
- **奖品管理**：多级奖品、库存管理、优先级设置
- **结果统计**：详细的抽奖记录和统计分析
- **数据导入导出**：支持 CSV、Excel 格式
- **主题切换**：多种现代化主题可选

### 🎨 用户体验
- **现代化界面**：基于 ttkbootstrap 的美观界面
- **响应式设计**：适配不同屏幕尺寸
- **流畅动画**：抽奖过程动画效果
- **快捷键支持**：提高操作效率
- **全屏模式**：适合大屏幕展示

## 🚀 快速开始

### 环境要求
- Python 3.8+
- Windows 10+ / macOS 10.14+ / Linux

### 安装依赖
```bash
pip install -r requirements.txt
```

### 运行程序
```bash
# 正常启动
python main.py

# 调试模式
python main.py --debug

# 指定主题
python main.py --theme flatly

# 查看帮助
python main.py --help
```

## 📖 使用指南

### 基本操作

1. **创建会话**
   - 点击"新建"按钮或使用 `Ctrl+N`
   - 输入会话名称和描述

2. **添加参与者**
   - 在"参与者管理"标签页点击"添加参与者"
   - 或导入 CSV 文件批量添加

3. **添加奖品**
   - 在"奖品管理"标签页点击"添加奖品"
   - 设置奖品名称、数量、优先级等

4. **开始抽奖**
   - 切换到"抽奖界面"标签页
   - 选择抽奖模式和中奖人数
   - 点击"开始抽奖"或按空格键

5. **查看结果**
   - 在"抽奖结果"标签页查看详细记录
   - 可导出结果为 CSV 文件

### 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl+N` | 新建会话 |
| `Ctrl+O` | 打开会话 |
| `Ctrl+S` | 保存会话 |
| `空格键` | 开始抽奖 |
| `Esc` | 停止抽奖 |
| `F11` | 全屏模式 |
| `Ctrl+Q` | 退出程序 |

### CSV 导入格式

**参与者文件格式：**
```csv
name,employee_id,department,phone,email,weight
张三,E001,技术部,13800138001,zhang@example.com,1.0
李四,E002,市场部,13800138002,li@example.com,1.5
```

**奖品文件格式：**
```csv
name,description,total_quantity,value,priority
一等奖,iPhone 15 Pro,1,9999,100
二等奖,iPad Air,2,4999,50
```

## 🔧 配置说明

配置文件位于 `data/settings.json`，主要配置项：

```json
{
  "app_name": "幸运抽奖系统",
  "version": "2.0.0",
  "ui": {
    "theme": "cosmo",
    "font_size": 12,
    "show_animations": true
  },
  "lottery": {
    "animation_speed": 50,
    "default_winners_count": 1,
    "allow_repeat_winners": false
  },
  "window": {
    "width": 1400,
    "height": 900,
    "center_on_startup": true
  }
}
```

## 🧪 测试

运行所有测试：
```bash
pytest
```

运行特定测试：
```bash
pytest tests/test_models.py -v
```

生成测试覆盖率报告：
```bash
pytest --cov=src --cov-report=html
```

## 📦 打包部署

### 使用 PyInstaller 打包

1. 安装 PyInstaller：
```bash
pip install pyinstaller
```

2. 打包为单个可执行文件：
```bash
pyinstaller --onefile --windowed --name="幸运抽奖系统" main.py
```

3. 打包为目录（推荐）：
```bash
pyinstaller --onedir --windowed --name="幸运抽奖系统" main.py
```

### 打包脚本

使用提供的打包脚本：
```bash
python build_exe.py
```

## 🏗️ 项目结构

```
choujiang/
├── src/                    # 源代码
│   ├── models.py          # 数据模型
│   ├── engine.py          # 抽奖引擎
│   ├── data.py            # 数据管理
│   ├── config.py          # 配置管理
│   ├── exceptions.py      # 异常定义
│   ├── logging_config.py  # 日志配置
│   └── ui/                # 用户界面
│       ├── main_window.py # 主窗口
│       ├── components.py  # UI组件
│       ├── dialogs.py     # 对话框
│       └── base.py        # 基础类
├── tests/                 # 测试代码
├── data/                  # 数据文件
├── logs/                  # 日志文件
├── main.py               # 程序入口
├── requirements.txt      # 依赖列表
└── README.md            # 说明文档
```

## 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🆘 常见问题

### Q: 程序启动失败怎么办？
A: 请检查 Python 版本（需要 3.8+）和依赖安装是否完整。

### Q: 如何自定义主题？
A: 在设置中选择不同主题，或通过命令行参数 `--theme` 指定。

### Q: 抽奖结果如何保证公平？
A: 系统使用加密安全的随机数生成器，支持设置随机种子以确保结果可重现。

### Q: 支持哪些数据格式？
A: 支持 CSV 和 Excel 格式的导入导出，JSON 格式的配置和数据存储。

## 📞 技术支持

如有问题或建议，请：
- 提交 Issue
- 发送邮件至技术支持
- 查看在线文档

---

**幸运抽奖系统 v2.0** - 让每一次抽奖都公平、透明、精彩！ 🎊


软件功能
支持由数字、字母、中文汉字混合的姓名、手机号、身份证号等各种名单；支持图片照片抽奖；

支持生成号码，支持记事本导入、电子表格导入、图片文件夹导入；

支持界面拖拽功能，鼠标拖拽排版；

支持隐私保护，可屏蔽部分字符（如手机号13306667777，屏蔽部分字符后133****7777）；

支持随时增加抽奖名单；

支持抽奖名单一键打乱；

支持抽奖名单一键去除重复数据；

支持可选择重复/不重复中奖；

支持全屏显示/任意尺寸显示，支持分屏显示，支持LED大屏幕；

支持激光笔抽奖，支持抽奖按钮；

支持软件自动运行；

支持自动生成编号，可自动删除不想出现的数字，支持从TXT或Exlce中导入抽奖人员，支持抽奖名单补空格使长度相同；

支持中奖名单显示、打印、下载、保存，中奖显示页面自定义设置；

支持抽奖活动封面功能；

支持抽取结果页面显示或字幕显示；

支持智能记忆功能，不怕断电、死机等，出现异常情况重新运行软件后可接着抽奖；

支持作废中奖名额、补抽空缺名额功能，若抽奖过程中没有人领奖，可以按弃奖处理，重新补奖抽取；

支持自定义界面，界面所有部件（标题、中奖人等）的字体大小、文字、颜色、位置、背景等都可手动或自动调整；

支持同屏多个号码(文字)滚动抽取，可自定义每次同时出奖人数(同时出奖人数任意个，同时滚动人数任意个)；

支持特殊功能；

支持界面改变后自动保存功能；

支持自定义抽奖音效；

支持抽奖日志记录，每次抽取结果都保存在抽奖日志记录文件中。

支持防止手抖功能，保证抽奖安全。
