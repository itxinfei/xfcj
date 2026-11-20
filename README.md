<h1 align="center">心飞抽奖 · Choujiang</h1>

<h4 align="center">跑在会议室投影上的抽奖程序：PySide6 桌面端，JSON + SQLite 落账，断网可用</h4>

<p align="center">
  <a href="https://gitee.com/itxinfei/choujiang/stargazers"><img src="https://gitee.com/itxinfei/choujiang/badge/star.svg?theme=gvp" alt="star"></a>
  <a href="https://gitee.com/itxinfei/choujiang/members"><img src="https://gitee.com/itxinfei/choujiang/badge/fork.svg?theme=gvp" alt="fork"></a>
  <img src="https://img.shields.io/badge/version-v2.1.0-brightgreen.svg" alt="version">
  <img src="https://img.shields.io/badge/release-2026.11-blue.svg" alt="release">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB.svg?logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/GUI-PySide6-41CD52.svg" alt="PySide6">
  <img src="https://img.shields.io/badge/storage-JSON%20%2B%20SQLite-003B57.svg?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/tests-97%20passed-success.svg" alt="tests">
  <img src="https://img.shields.io/badge/license-BUSL--1.1-blue.svg" alt="license">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="platform">
</p>

<p align="center">
  <a href="#一这是什么">这是什么</a> ·
  <a href="#二功能">功能</a> ·
  <a href="#四快速开始">快速开始</a> ·
  <a href="#八常见问题">常见问题</a> ·
  <a href="https://gitee.com/itxinfei/choujiang/releases">版本发布</a>
</p>

---

## 一、这是什么

一个跑在会议室投影上的抽奖程序。

做过现场活动的人，多半踩过这三个坑：临开场装不上、投到大屏字糊成一片、抽完没人信结果。2.x 在这三件事上的答案依次是：装上依赖跑一次就完事，PyInstaller 打包后拷过去双击；大屏是独立窗口，字号跟着屏幕物理高度算，不靠手调；随机种子可以当场公开，同一套名单同一个种子，结果能完整复现。

主控和大屏是分开的两个窗口。主持人在这块屏上切名单、换奖项、看历史，观众那边只有滚动和揭晓，不用再靠"把笔记本转过去"这种方式凑合。

适合：公司年会、答谢会、团建的台上抽奖；展会、门店的现场互动；几十到几百人的场子。

不适合：需要审计留痕、多方监督、逐人核验的正式摇号（车牌、学位、保障房分配这类）。那些场景要的是可复核的流程和第三方见证，不是一个单机工具该背的。

## 二、功能

### 名单

输入框里敲回车就进列，不用来回点按钮。Excel、CSV、TXT 三种格式都能读，导出的也是这几种。顶部常驻总人数与已中奖人数，抬头就有数。删人、清空、去重、打乱都在一行按钮里，改名单不用重开程序。

### 抽奖

五档奖项加自定义档，每档人数独立配。同一人不会在一轮里被抽到两次，换人换奖不用重启。每人可以带权重，不填就是等概率。抽错了按条作废，库存和资格一起还回去；补抽会用同一奖项再抽一名，前面那些人的结果不动。

滚动动画跑在子线程，界面不卡也不白屏。每条结果都带奖项、姓名、时间戳，落进 SQLite。

### 大屏

F11 进全屏，ESC 退出，空格开抽，左右方向键切奖项。开场前可以挂一张活动主图当封面，配一个 3 到 10 秒的倒计时压场，比在台下喊"安静一下"体面。

大屏有四套皮肤：深红、墨黑、纸白、纯白。皮肤是给投影仪的色温准备的：宴会厅的灯偏暖，深红最稳；亮房间或背光幕布，纸白更清楚。

### 数据

参与者、奖品、设置存 JSON，文本编辑器能直接改，改错了也能手改回来。活动与抽奖历史存 `data/lottery.db`，查询和导出快一些。程序不往系统目录写东西，拷走整个文件夹就带走了全部数据。

### 界面

主控有十个页面，分活动、数据、工具三组。配色五套，都在顶栏那个下拉里换，换完记住上次的选择：

| 暗黑 | 明亮 | 朱砂 |
| --- | --- | --- |
| ![暗黑](docs/screenshots/01_lottery.png) | ![明亮](docs/screenshots/04_theme_light.png) | ![朱砂](docs/screenshots/05_theme_cinnabar.png) |

| 青瓷 | 徽墨 |
| --- | --- |
| ![青瓷](docs/screenshots/06_theme_celadon.png) | ![徽墨](docs/screenshots/07_theme_ink.png) |

暗黑是默认的一套，会议室里长时间盯着不刺眼；后四套是中国传统色，朱砂和徽墨偏仪式感，青瓷和明亮适合白天、亮场、要出截图进文档的时候。

名单页和奖品页：

| 参与者 | 奖品管理 |
| --- | --- |
| ![参与者](docs/screenshots/02_participants.png) | ![奖品管理](docs/screenshots/03_prizes.png) |

大屏的待抽与开抽两态：

| 待抽 | 滚动中 |
| --- | --- |
| ![大屏待抽](docs/screenshots/08_stage_idle.png) | ![大屏滚动中](docs/screenshots/09_stage_rolling.png) |

## 三、关于公平

写清楚，免得现场被人问住。

抽样用的是 Python 的 `random`，种子默认取 `secrets.randbits(32)`，密码学安全的熵源。同时支持外部传入种子：同一个种子进去，抽样顺序完全一致。

这是个有意的设计——默认不可预测，需要证明的时候能复现。把种子当场公开，比如直接拿现场某个公开数字当种子，事后谁都能拿这套名单跑一遍，验证抽出来的是不是这些人、这个顺序。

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

三个入口等价，都会打开同一个桌面版：

```bash
python main.py        # 根目录入口
python -m app         # 包入口
python -m app.main    # 模块入口
```

Windows 上不想敲命令，双击根目录的 `run.cmd`。

> 依赖装在虚拟环境里。没激活 `.venv` 就用系统的 `python` 跑，会报 `No module named 'PySide6'`——不是程序坏了，是跑错了 Python。

Linux 上如果报 Qt 平台插件加载失败（`xcb` 相关），补两个系统库：Debian/Ubuntu 用 `apt install libxcb-cursor0 libxkbcommon-x11-0`。

## 五、开发与测试

97 个单元测试，覆盖数据模型校验、抽样引擎、导入导出、音效、主题：

```bash
pytest tests -q
```

界面另有一套巡检脚本，直接起窗口点按钮，把"点了没反应"这类问题当断言抓：

```bash
python tools/ui_audit/run_all.py
```

README 里这些图也是脚本出的，改完界面重跑一次就换新：

```bash
python tools/capture_readme_shots.py
```

## 六、打包分发

`LuckyDraw.spec` 按 2.x 的入口和资源路径配好了，路径取 spec 所在目录，换机器也能打包：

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
│   ├── services/           # 导入导出、音效、隐私处理
│   └── ui/                 # 主窗口、大屏窗口、页面、控件、主题
│       └── themes/         # base.qss 模板与图标，配色由 theme_manager 注入
├── tests/                  # pytest 单元测试
├── tools/
│   ├── ui_audit/           # 界面巡检，逐按钮点检
│   └── capture_readme_shots.py
├── docs/screenshots/       # README 引用的界面图
├── design/                 # 改版前的设计稿与说明
├── legacy/                 # 1.x 的 tkinter 单文件实现，留作参考
├── data/                   # 运行期数据：JSON 配置与 lottery.db
├── LuckyDraw.spec
├── requirements.txt
└── README.md
```

1.x 那个零依赖的单文件版本没有删，`legacy/tkinter_main.py` 还能直接跑。留着是因为确实有人就要"U 盘拷过去双击"这种形态。

## 八、常见问题

**1、Linux 上启动报 `could not load the Qt platform plugin "xcb"`**

缺系统库，不是 Python 包的锅。Debian/Ubuntu 装 `libxcb-cursor0 libxkbcommon-x11-0`，CentOS 系对应 `libxcb libxkbcommon-x11`。

**2、界面中文显示成方块**

系统缺中文字体。Windows 上一般不会遇到；Linux 装一套中文字体（如 `fonts-noto-cjk`）再重启程序。

**3、投影到大屏后字太小**

按 F11 进全屏，字号会按屏幕高度重算。还不够就把显示分辨率调低一档，比改界面省事——投影仪的分辨率往往远低于电脑屏幕。

**4、抽奖结果能作弊吗**

不能作弊，但也不能证明没作弊。程序不联网、没有后门，结果可复现。要更硬的公信力，靠公开种子加外部监督，见「三、关于公平」。

**5、数据存在哪**

参与者、奖品、设置在 JSON 里，抽奖历史在 `data/lottery.db`。程序不往系统目录写东西，拷走整个文件夹就能带走全部数据。

**6、没有音效声音**

音效依赖 `pygame`，没装的时候程序会自动禁用，不影响抽奖。要开音效就 `pip install pygame`，开场、滚动、揭晓、掌声四个声音可以在设置页里各换成自己的 WAV。

**7、界面配色想换一种**

顶栏右侧的下拉里五套随时切，下次打开还是这一套。要加新的，在 `app/ui/theme_manager.py` 里补一组色值就行，不用再抄一份样式表。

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
