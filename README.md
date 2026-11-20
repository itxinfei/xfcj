<h1 align="center">心飞抽奖 · Choujiang</h1>

<h4 align="center">跑在会议室投影上的抽奖程序 —— PySide6 桌面端，JSON + SQLite 落账，断网可用</h4>

<p align="center">
  <a href="https://gitee.com/itxinfei/choujiang/stargazers"><img src="https://gitee.com/itxinfei/choujiang/badge/star.svg?theme=gvp" alt="star"></a>
  <a href="https://gitee.com/itxinfei/choujiang/members"><img src="https://gitee.com/itxinfei/choujiang/badge/fork.svg?theme=gvp" alt="fork"></a>
  <img src="https://img.shields.io/badge/version-v2.0.0-brightgreen.svg" alt="version">
  <img src="https://img.shields.io/badge/release-2026.11-blue.svg" alt="release">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB.svg?logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/GUI-PySide6-41CD52.svg" alt="PySide6">
  <img src="https://img.shields.io/badge/storage-JSON%20%2B%20SQLite-003B57.svg?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/tests-46%20passed-success.svg" alt="tests">
  <img src="https://img.shields.io/badge/license-BUSL--1.1-blue.svg" alt="license">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="platform">
</p>

<p align="center">
  <a href="#一这是什么">这是什么</a> ·
  <a href="#二功能特性">功能</a> ·
  <a href="#四快速开始">快速开始</a> ·
  <a href="#八常见问题">常见问题</a> ·
  <a href="https://gitee.com/itxinfei/choujiang/releases">版本发布</a>
</p>

---

## 一、这是什么

一个跑在会议室投影上的抽奖程序。

做过现场活动的人都知道，抽奖软件最怕三件事：临开场装不上、投到大屏字体糊成一片、抽完没人信结果。2.0 版在这三件事上的做法分别是——`pip install -r requirements.txt` 一次装完，PyInstaller 打包后双击即开；大屏是独立窗口，字号跟着屏幕高度走，不靠手调；种子可以当场公开，抽样过程能事后复现。

主控窗口和大屏窗口是分开的。主持人在这块屏幕上点名单、切奖品、看历史，观众那边只看到滚动和揭晓。不用再靠"把笔记本转过去"这种方式凑合。

适合：公司年会、答谢会、团建现场的台上抽奖；展会、门店活动的现场互动；几十到几百人的小型活动。

不适合：需要审计留痕、多方监督、逐人身份核验的正式摇号（车牌、学位、保障房分配这类）。那些场景要的是可复核流程和第三方见证，不是一个单机工具该承担的。

## 二、功能特性

### 1、名单管理

- **手动录入** —— 输入框回车即入列，不用来回点按钮
- **批量导入** —— Excel / CSV / TXT 都能读，导出的也是这几种格式
- **实时计数** —— 顶部常驻总人数与已中奖人数，主持人抬头就有数
- **增删清空** —— 删除选中、一键清空，改名单不用重开程序

### 2、抽奖与现场

- **五档奖项** —— 一等、二等、三等、幸运、参与，每档人数独立配置
- **不重复中奖** —— 同一轮内同一人不会被抽到两次
- **权重抽样** —— 按人分配的权重生效，不写就是等概率
- **作废重抽** —— 抽错了按条作废，其他人的结果不动
- **独立线程动画** —— 滚动跑在子线程，界面不卡、不白屏
- **结果留痕** —— 每条结果带奖项、姓名、时间戳

### 3、大屏

- **独立窗口** —— 主控与投屏分离，观众看到的画面和主持人的操作台互不干扰
- **整屏铺满** —— F11 进全屏，ESC 退出，字号按屏幕高度计算
- **封面页** —— 开场可以挂一张活动主图，不用临时切 PPT
- **倒计时** —— 开场前压场用，比喊"安静一下"体面

### 4、数据

- **双存储** —— 参与者、奖品、设置存 JSON，文本编辑器能直接改；活动与抽奖历史存 SQLite，查询和导出更快
- **多格式导出** —— 历史导出 TXT / CSV / Excel，当场就能公示
- **统计页** —— 按奖项、部门看中奖分布，散场前出一张表
- **一键重置** —— 换一场活动，清空重来不用关程序

### 5、界面

主控分五个功能页，配三套配色（海洋、紫罗兰、暖橙）：

| 抽奖主界面 | 名单管理 | 奖品配置 |
| --- | --- | --- |
| ![抽奖主界面](_screenshots/01_main_lottery.png) | ![名单管理](_screenshots/02_main_participants.png) | ![奖品配置](_screenshots/03_main_prizes.png) |

| 紫罗兰配色 | 暖橙配色 |
| --- | --- |
| ![紫罗兰配色](_screenshots/04_violet_lottery.png) | ![暖橙配色](_screenshots/05_ember_lottery.png) |

大屏窗口，待抽与开抽两态：

| 大屏待抽 | 大屏滚动中 |
| --- | --- |
| ![大屏待抽](_screenshots/06_stage_idle.png) | ![大屏滚动中](_screenshots/07_stage_running.png) |

## 三、关于公平

写清楚，免得现场被人问住。

抽样用的是 Python 的 `random`，种子取 `secrets.randbits(32)`，即密码学安全的熵源。同时支持外部传入种子——同一个种子进去，抽样顺序完全可复现。

这是个有意为之的设计：默认不可预测，需要证明的时候能复现。把种子当场公开（比如用现场某个公开数字直接当种子），事后谁都能拿这套名单跑一遍，验证抽出来的是不是这些人、这个顺序。

这套机制扛不住有人提前把名单换掉，但它能保证几件事：名单固定、程序无后门、全程断网、结果可复现。至于"信不信这台机器"，那是流程问题，不是代码问题。

## 四、快速开始

Python 3.10 以上。

```bash
git clone https://gitee.com/itxinfei/choujiang.git
cd choujiang

python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

pip install -r requirements.txt
python -m app.main
```

三种启动方式等价，都会打开 PySide6 桌面版：

```bash
python main.py        # 根目录入口
python -m app         # 包入口
python -m app.main    # 模块入口
```

Windows 上不想敲命令，直接双击根目录的 `run.cmd`。

> 注意：依赖装在虚拟环境里。没激活 `.venv` 时用系统的 `python` 跑，会报 `No module named 'PySide6'`——不是程序坏了，是跑错了 Python。旧版 tkinter 单文件实现留在 `legacy/tkinter_main.py`，仅作历史参考，不要用它启动。

Linux 上如果报 Qt 平台插件加载失败（`xcb` 相关），补两个系统库：Debian/Ubuntu 用 `apt install libxcb-cursor0 libxkbcommon-x11-0`。

## 五、开发与测试

46 个单元测试，覆盖数据模型校验、抽样引擎、导入导出：

```bash
pytest tests -q
```

`_smoke_test.py` 是冒烟测试，同时兼任截图生成器。它用 offscreen 平台起窗口，依次截主界面、名单页、奖品页、两套配色和大屏两态，写到 `_screenshots/`：

```bash
python _smoke_test.py
```

改完界面重跑一次，README 里的图就跟着更新了。

## 六、打包分发

`LuckyDraw.spec` 已按 2.0 的入口和资源路径配好，路径取 spec 所在目录，换机器也能打包：

```bash
pip install pyinstaller
pyinstaller LuckyDraw.spec
```

产物在 `dist/`，目标机器不需要装 Python。

## 七、项目结构

```
choujiang/
├── app/
│   ├── main.py             # 入口：QApplication + 主窗口
│   ├── context.py          # 应用上下文，仓库与会话的单例入口
│   ├── core/               # 领域层：数据模型、抽奖引擎、仓库
│   ├── services/           # Excel/CSV 导入导出、音效、隐私处理
│   └── ui/                 # 主窗口、大屏窗口、页面、控件、主题样式
├── tests/                  # pytest 单元测试
├── _smoke_test.py          # 冒烟测试兼截图生成
├── LuckyDraw.spec          # PyInstaller 打包配置
├── requirements.txt
├── layout_guide.md         # 页面、主题与快捷键说明
├── _screenshots/           # README 引用的界面图
├── prototypes/             # 改版前的 HTML 原型稿
├── main.py                 # 1.x 的 tkinter 单文件实现，保留备查
└── README.md
```

1.x 那个单文件版本没有删，`main.py` 还能直接跑，零依赖。留着是因为有人就想要"U 盘拷过去双击"这种形态，它确实做到了。

## 八、常见问题

**1、Linux 上启动报 `could not load the Qt platform plugin "xcb"`**

缺系统库，不是 Python 包的锅。Debian/Ubuntu 装 `libxcb-cursor0 libxkbcommon-x11-0`，CentOS 系对应 `libxcb libxkbcommon-x11`。

**2、界面中文显示成方块**

系统缺中文字体。Windows 上一般不会遇到；Linux 装一套中文字体（如 `fonts-noto-cjk`）再重启程序。

**3、投影到大屏后字太小**

按 F11 进全屏，字号按屏幕高度重算。还不够就把显示分辨率调低一档，比改界面省事——投影仪的分辨率往往远低于电脑屏幕。

**4、抽奖结果能作弊吗**

不能作弊，但也不能证明没作弊。程序不联网、没有后门，结果可复现。需要更硬的公信力靠公开种子和外部监督，见「三、关于公平」。

**5、数据存在哪**

参与者、奖品、设置在 JSON 里，抽奖历史在 `data/lottery.db`（SQLite）。程序不往系统目录写东西，拷走整个文件夹就能带走全部数据。

**6、没有音效声音**

音效依赖 `pygame`，没装的时候程序会自动禁用，不影响抽奖。要开音效就 `pip install pygame`，再把 WAV 文件放到 `assets/music/`。

## 九、开源协议

本项目采用 Business Source License 1.1（SPDX `BUSL-1.1`），源码可见，不属于 OSI 认证的开源许可证。

| 项 | 内容 |
|---|---|
| 免费范围 | 个人学习、研究、教学、毕业设计；自有开发／测试／演示环境的生产性使用 |
| 商用范围 | 生产环境部署、商业运营、对外提供服务（含 SaaS、私有化交付、二次开发转售、替客户实施收费） |
| 商用前提 | 须事先取得作者书面商业授权并购买商业许可 |
| 变更许可 | Change Date 2030-12-31 或该版本首次发布满四年（取较早），届时转 GPL-2.0 |

未取得商业授权前，不得用于公司内部部署、客户项目交付或任何收费服务。本仓库此前的 MIT 版本仍按 MIT 授权，不追溯撤销；自本版本起适用 BUSL-1.1。

## 十、交流与授权

<p align="center">
  <a href="https://qm.qq.com/cgi-bin/qm/qr?k=0&group_code=661543188"><img src="https://img.shields.io/badge/QQ%E7%BE%A4-661543188-blue.svg?logo=tencentqq&logoColor=white" alt="QQ群"></a>
  <a href="mailto:747011882@qq.com"><img src="https://img.shields.io/badge/email-747011882%40qq.com-orange.svg" alt="email"></a>
  <a href="https://gitee.com/itxinfei"><img src="https://img.shields.io/badge/Gitee-itxinfei-C71D23.svg?logo=gitee&logoColor=white" alt="gitee"></a>
</p>

商业授权、定制开发、现场支持：QQ 747011882 ｜ 邮箱 747011882@qq.com ｜ 公众号「心飞为你飞」

---

<p align="center">
  <b>如果这个工具帮你省了一个通宵的调试，点个 Star 就是最好的回报。</b>
</p>
