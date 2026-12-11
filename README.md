<p align="center">
  <img src="docs/brand/banner.png" alt="心飞抽奖 · XINFEI LOTTERY" width="100%">
</p>

<h1 align="center">心飞抽奖 · Xinfei Lottery</h1>

<h4 align="center">跑在会议室投影上的现场抽奖程序。双窗口、断网可用、结果可复现</h4>

<p align="center">
  <a href="https://gitee.com/itxinfei/choujiang/stargazers"><img src="https://gitee.com/itxinfei/choujiang/badge/star.svg?theme=gvp" alt="star"></a>
  <a href="https://gitee.com/itxinfei/choujiang/members"><img src="https://gitee.com/itxinfei/choujiang/badge/fork.svg?theme=gvp" alt="fork"></a>
  <a href="https://github.com/itxinfei/itxinfei-lottery"><img src="https://img.shields.io/badge/GitHub-itxinfei%2Fxfcj-181717.svg?logo=github&logoColor=white" alt="github"></a>
  <a href="https://itxinfei.github.io/xfcj/"><img src="https://img.shields.io/badge/项目官网-itxinfei.github.io%2Fxfcj-C0272D.svg" alt="site"></a>
  <a href="https://gitee.com/itxinfei/choujiang/releases"><img src="https://img.shields.io/badge/发行版-v3.0.2-2BA471.svg" alt="release"></a>
  <img src="https://img.shields.io/badge/version-v3.0.2-brightgreen.svg" alt="version">
  <img src="https://img.shields.io/badge/release-2026.11-blue.svg" alt="release">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB.svg?logo=python&logoColor=white" alt="python">
  <img src="https://img.shields.io/badge/GUI-PySide6-41CD52.svg" alt="PySide6">
  <img src="https://img.shields.io/badge/storage-JSON%20%2B%20SQLite-003B57.svg?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/tests-160%20passed-success.svg" alt="tests">
  <img src="https://img.shields.io/badge/license-Apache--2.0-blue.svg" alt="license">
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg" alt="platform">
</p>

<p align="center">
  <b>GitHub Pages</b> <a href="https://itxinfei.github.io/xfcj/"><b>🌐 官网</b></a> ·
  <a href="https://itxinfei.github.io/xfcj/demo/desktop/"><b>💻 桌面演示</b></a>
</p>

<p align="center">
  <b>Cloudflare</b> <a href="https://itxinfei-xfcj.pages.dev/xfcj/"><b>🌐 官网</b></a> ·
  <a href="https://itxinfei-xfcj.pages.dev/xfcj/demo/desktop/"><b>💻 桌面演示</b></a>
</p>

<p align="center">
  <a href="#一这是什么">这是什么</a> ·
  <a href="#二功能">功能</a> ·
  <a href="#三换自己的名字和图标">换品牌</a> ·
  <a href="#四关于公平">关于公平</a> ·
  <a href="#五快速开始">快速开始</a> ·
  <a href="#九常见问题">常见问题</a> ·
  <a href="https://gitee.com/itxinfei/choujiang/releases">版本发布</a> ·
  <a href="https://itxinfei.github.io/xfcj/">项目官网</a>
</p>

---

## 一、这是什么

一个专门给现场活动用的抽奖程序。主持人开一个窗口操作，观众看另一块屏。

做过现场的人都踩过这三个坑：临开场装不上、投到墙上字糊成一片、抽完没人信结果。这个程序在这三件事上的答法分别是：

- **装上就能跑**。PyInstaller 打成一个文件夹，拷到现场机器双击，不用装 Python、不联网。
- **投出去看得清**。大屏是独立窗口，字号按屏幕高度算，不靠手调；全屏之后视野里只剩滚动和揭晓。
- **结果能复现**。随机种子可以当场公开，同一套名单配同一个种子，抽出来的顺序完全一致。

主控和大屏是两个窗口，这点是有意的：大屏只负责呈现，身上没有任何要鼠标点的东西。主持人在自己屏上切名单、换奖项、看作废记录，观众那边画面不会跟着鼠标跑。

适合：公司年会、答谢会、团建的台上抽奖；展会、门店的现场互动；几十到几百人的场子。

不适合：需要审计留痕、多方监督、逐人核验的正式摇号（车牌、学位、保障房分配这类）。那种场景要的是可复核的流程和第三方见证，不是一个单机工具能背的。

### 名字与图标

软件叫「心飞抽奖」，出自我自己的项目线「心飞为你飞」。名字里那个「心」有两层意思：一是「心飞」这个前缀，二是抽奖这件事本身——台上那一下的紧张、顿住、然后笑出来，都在这颗心前面演完。

图标是一块深红圆角方，中间一个白色「心」字，右下角一颗四角星芒。做法很朴素，因为它要同时活在三个位置：32 像素的窗口图标、36 像素的顶栏、900 像素的投影大屏。图形越复杂，缩到 32 像素就越糊，所以只留一个字加一颗星。

图标和名字都不是写死在代码里的：设置页的「品牌」组里能改软件名、英文名、出品方、图标缺省字，还能直接换一张自己的图片。改完之后顶栏、大屏、封面预览、任务栏一起换，不用重启。

Gitee 主仓仍叫 `choujiang`，已有 clone、链接、脚本都不受影响；GitHub 镜像与双站命名统一用缩写 `xfcj`（itxinfei.github.io/xfcj · itxinfei-xfcj.pages.dev）。

## 二、功能

### 名单

输入框里敲回车就进列，不用来回点按钮。Excel、CSV、TXT 三种格式都能读，导出的也是这几种。

顶部常驻总人数和已中奖人数，抬头就有数。删人、清空、去重、打乱排在一行里，改名单不用重开程序。

导入的时候可以指定用哪一列当姓名、哪一列当工号，还能带上「小组」这一层——按小组分名额的场子会用到。编码也能选，Excel 存出来的 CSV 常带 BOM，默认就按 UTF-8-BOM 读，读不出来会自动再试 GBK。

### 抽奖

五档奖项加自定义档，每档名额单独配。同一个人不会在一轮里被抽到两次，换人换奖都不用重启。

每人可以带权重，不填就是等概率。可以设「一个人最多中几次」；名额按小组平均分的场子，也能开分组限流，超了就不进候选池。

抽错了按条作废，库存和资格一起还回去；补抽用同一个奖项再抽一名，前面那些人的结果不动。

抽奖结果先算出来，再交给动画把名字滚出来。算和演是分开的：计算跑得再快也不会改变画面上滚的节奏，动画卡了一帧也改不了已经定下的结果。连抽二十轮不会白屏。

### 大屏

F11 进全屏，Esc 退出，空格开抽，左右方向键切奖项。这几个键在设置里可以关，也可以改成别的组合——有的场地把笔记本塞在讲台抽屉里，键盘上多按一个键都嫌麻烦。

名字揭晓之后那块牌子不会自己消失。主持人要念、要等人上台、要合影，念完了按空格（或点一下、按方向键切下一个奖项）再往下走。倒计时和滚动是自动的，唯独这一步交给人。

开场前可以挂一张活动主图当封面，配一个 3 到 10 秒的倒计时压场，比在台下喊"安静一下"体面。背景图支持 SVG，投到 4K 屏上边缘还是干净的，不会放大成一片马赛克。

大屏有四套皮肤：深红、墨黑、纸白、纯白。这是给投影仪色温准备的——宴会厅的灯偏暖，深红最稳；亮房间或背光幕布，纸白更清楚。

揭晓那一刻是一块实心牌子：深色底、一圈金边、名字白字放大。没有柔光、没有半透明、没有滤镜，因为这些东西在低亮度投影上都会把字晕开。宁可朴素，也要让最后一排看清是谁。

### 音效

开场、滚动、揭晓、掌声四段，都自带一套合成好的，开箱有声音。不满意可以换成自己的 WAV，设置页里选文件、当场试听、一键恢复内置。

不装 pygame 就静默降级，抽奖照常跑，不会因为缺个声音弹报错。

### 数据

参与者、奖品、设置存 JSON，文本编辑器能直接打开改，改坏了也能手改回来。活动与抽奖历史存 `data/lottery.db`，查询和导出快一些。

程序不往系统目录写东西，整个文件夹拷走就带走了全部数据。换台电脑接着用，插上 U 盘就行。

### 界面

主控有十个页面，分活动、数据、工具三组。配色五套，都在顶栏那个下拉里换，换完记住上次的选择。默认是明亮那套——开会前你还要对着屏幕点半天，灯亮着的会议室里，深色底看久了眼睛更累；深色留给关灯的舞台。

| 明亮（默认） | 暗黑 |
| --- | --- |
| ![明亮](docs/screenshots/01_lottery.png) | ![暗黑](docs/screenshots/04_theme_xinfei.png) |

| 朱砂 | 青瓷 | 徽墨 |
| --- | --- | --- |
| ![朱砂](docs/screenshots/05_theme_cinnabar.png) | ![青瓷](docs/screenshots/06_theme_celadon.png) | ![徽墨](docs/screenshots/07_theme_ink.png) |

后三套是中国传统色：朱砂和徽墨偏仪式感，适合年会和颁奖；青瓷适合白天、亮场、以及要截图放进文档的时候。

名单页和奖品页：

| 参与者 | 奖品管理 |
| --- | --- |
| ![参与者](docs/screenshots/02_participants.png) | ![奖品管理](docs/screenshots/03_prizes.png) |

大屏的待抽与开抽两态：

| 待抽 | 滚动中 |
| --- | --- |
| ![大屏待抽](docs/screenshots/08_stage_idle.png) | ![大屏滚动中](docs/screenshots/09_stage_rolling.png) |

开抽是两段式的：按一次空格名字滚起来，主持人喊停，再按一次空格才落定。鼠标点一下屏幕、或者点底栏那个「停」也一样。滚多久由现场决定，不由计时器决定——这是国内现场的常规打法，程序自己数秒反而跟不上主持人的节奏。

不想这么用，设置里把「两段式」关掉，就回到一口气滚完、自己减速停下的老手感。

### 设置

设置页十组、九十项，全部接到真实逻辑上，没有摆着好看的开关。改完保存就生效，不用重启：

| 组 | 管什么 |
| --- | --- |
| 品牌 | 软件名、英文名、出品方、图标缺省字、自定义图标文件 |
| 文案与称谓 | 活动名、副标题、按钮文字、空状态提示、单位称谓（公司/学校/政府/医院/社区/门店六套预设，也能逐条改） |
| 动画 | 滚动时长、节奏、是否两段式（喊停才落定）、是否减速、揭晓入场方式与时长、纸屑数量、落定后是否自动接下一轮 |
| 舞台 | 皮肤、标题字号、字距、是否显示副标题与种子 |
| 抽奖规则 | 默认模式、每批人数、能否重复中奖、最多中几次、分组限流、抽前确认、空池拦住 |
| 名单显示 | 是否显示工号/小组/头像、手机号打码、每页行数、默认排序 |
| 导入 | 编码、姓名列、工号列、小组列、是否去空白、是否跳过重复 |
| 导出 | 默认格式、是否含作废记录、是否含手机号原文、导完是否打开文件夹 |
| 音效 | 开关、音量、全屏静音、循环、四段声音各自的文件 |
| 窗口 | 记住尺寸、置顶、高对比、最小字号、Esc/空格/F11 三键各自是否生效 |

唯一不给改的是布局尺寸：工具栏 52、侧栏 216、状态栏 30。这几个数写死在代码里。理由很实际——现场的人靠肌肉记忆找按钮，位置一变就得重新找。

## 三、换自己的名字和图标

这个程序是给「心飞为你飞」做的，但别人拿去用在自家年会上，顶栏总不能还写着我的名字。所以品牌这一组做成了正式的设置项，不是藏着改代码。

打开「设置 → 品牌」：

| 项 | 说明 |
| --- | --- |
| 软件名称 | 窗口标题、任务栏、状态栏都跟着它 |
| 英文名 | 大屏活动名下面那行小字，默认取它的大写 |
| 出品方 | 设置页底部的署名 |
| 图标缺省字 | 没有图标图片时，方块里显示的那个字 |
| 图标文件 | 自己的 PNG / ICO / SVG，路径存在设置里 |

换图标只需要一张方图，建议 512×512、透明底或纯色底都有。程序不把图片嵌进配置，只记路径，所以：

- 换回来的方式是点「内置」，立刻回到随包带的那张
- 路径失效（U 盘拔了、文件删了）不会崩，自动退回内置图标
- 顶栏 36 像素、大屏 48 像素、封面预览 56 像素，都是同一张图现缩的，换了立刻全换

想把内置图标永久换成自己的，替换 `app/resources/logo-source.png` 再跑一次：

```bash
python tools/make_icon.py
```

它会按源图缩出 512 的 `app/resources/logo.png` 和 256 的 `app/resources/app.ico`。后者是打包和任务栏用的。`docs/assets/logo-b.png` 是当初另一个方案（抽奖箱线稿），留着当参考。

## 四、关于公平

这段写清楚，免得现场被问住。

抽样用 Python 的 `random`，种子默认取 `secrets.randbits(32)`，系统级的密码学熵源。同时支持从外部传种子：同一个种子进去，抽样顺序完全一致。

这是个有意的设计——平时不可预测，需要证明的时候能复现。把种子当场公开，比如直接拿现场某个公开数字（日期、签到号）当种子，事后谁都能拿这套名单跑一遍，验证抽出来的是不是这些人、是不是这个顺序。

这套机制扛不住有人提前把名单换掉，但它能保证几件事：名单固定、程序没有后门、全程断网、结果可复现。至于"信不信这台机器"，那是流程问题，不是代码问题。

再补一句合规上的边界，省得有人拿它去踩线：**《反不正当竞争法》明令禁止"故意让内定人员中奖"**，抽奖式有奖销售的最高奖也不得超过五万元。所以软件里没有"指定某人必中"这种开关，一个都不做。要做定向，做的是限定范围——只抽某个部门、只抽客户组、只抽年资满几年的——这既合法，现场也确实用得上。

不同场子怎么配，见 [docs/SCENARIOS.md](docs/SCENARIOS.md)：年会、答谢宴、商场促销、学校班会、社区活动各一套组合，外加开抽前的检查表。

## 五、快速开始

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

三个入口等价，打开的是同一个桌面版：

```bash
python main.py        # 根目录入口
python -m app         # 包入口
python -m app.main    # 模块入口
```

Windows 上不想敲命令，双击根目录的 `run.cmd`。

> 依赖装在虚拟环境里。没激活 `.venv` 就直接跑系统的 `python`，会报 `No module named 'PySide6'`——不是程序坏了，是跑错了 Python。

Linux 上如果报 Qt 平台插件加载失败（`xcb` 相关），补两个系统库：Debian/Ubuntu 用 `apt install libxcb-cursor0 libxkbcommon-x11-0`。

## 六、开发与测试

160 个单元测试，覆盖数据模型校验、抽样引擎、导入导出、音效、主题、大屏文字渲染：

```bash
pytest tests -q
```

界面另有一套巡检，直接起窗口按顺序点按钮，把"点了没反应"这种问题当断言抓。当前 321 项全过：

```bash
python tools/ui_audit/run_all.py
```

设置项有没有真的接上，有个静态盘点脚本，扫一遍代码里对设置字段的引用：

```bash
python tools/audit_settings_wiring.py --unwired
```

README 里这些图也是脚本出的，改完界面重跑一次就换新：

```bash
python tools/capture_readme_shots.py
```

## 七、打包分发

`XinfeiLottery.spec` 按 3.x 的入口和资源路径配好了，路径取 spec 所在目录，换机器也能打包：

```bash
pip install pyinstaller
pyinstaller --noconfirm XinfeiLottery.spec
```

产物是 `dist/XinfeiLottery/` 整个目录，里面是 `XinfeiLottery.exe` 加依赖。分发时把整个目录打包带走（U 盘、压缩包都行），双击 exe 就能跑，目标机器不需要装 Python，也不需要联网。

**为什么不是单文件**：单文件模式每次启动都要把几十 MB 解压到临时目录，冷启明显更慢，杀软也更容易对「自己解压自己运行」的程序报毒。目录模式只在首次拷过去时占一次时间，之后启动就是直接加载。

打包时容易漏的是资源：QSS 模板和 SVG 图标必须一起进包，否则下拉箭头、上下按钮、复选框的勾都会露白底；内置品牌图标也必须一起进，否则顶栏会退成一块字。spec 里这几条已经写好了，`PySide6.QtSvg` 也放进了 `hiddenimports`。

## 八、项目结构

```
xfcj/
├── app/
│   ├── main.py             # 入口：QApplication + 主窗口
│   ├── context.py          # 应用上下文，仓库与会话的单例入口
│   ├── core/               # 领域层：数据模型、抽奖引擎、仓库、设置模型
│   ├── services/           # 导入导出、音效合成与播放、隐私处理
│   ├── resources/          # 内置品牌图标：logo.png / app.ico / 设计源图
│   └── ui/
│       ├── main_window.py  # 主控窗口
│       ├── stage_window.py # 大屏窗口（独立窗口、独立皮肤）
│       ├── brand.py        # 软件名、出品方、图标的统一出口
│       ├── stage_paint.py  # 大屏背景与贴图的公共绘制
│       ├── vector.py       # SVG / 位图按目标像素重渲染
│       ├── theme_manager.py# 五套配色 token 与 QSS 注入
│       ├── themes/         # base.qss 模板（只写结构，配色由 token 填）
│       ├── widgets/        # 倒计时、滚动、九宫格、老虎机、揭晓、粒子
│       └── pages/          # 十个功能页
├── tests/                  # pytest 单元测试
├── tools/
│   ├── ui_audit/           # 界面巡检，逐按钮点检
│   ├── audit_settings_wiring.py
│   ├── capture_readme_shots.py
│   └── make_icon.py        # 源图 → 512 png + 256 ico
├── docs/
│   ├── screenshots/        # README 引用的界面图
│   ├── assets/             # 图标方案留档
│   └── SCENARIOS.md        # 各类场子的配置方案
├── design/                 # 改版前的设计稿与说明
├── legacy/                 # 1.x 的 tkinter 单文件实现，留作参考
├── data/                   # 运行期数据：JSON 配置与 lottery.db
├── XinfeiLottery.spec
├── requirements.txt
└── README.md
```

1.x 那个零依赖的单文件版本没有删，`legacy/tkinter_main.py` 还能直接跑。留着是因为确实有人就要"U 盘拷过去双击"这种形态。

## 九、常见问题

**1、Linux 上启动报 `could not load the Qt platform plugin "xcb"`**

缺系统库，不是 Python 包的锅。Debian/Ubuntu 装 `libxcb-cursor0 libxkbcommon-x11-0`，CentOS 系对应 `libxcb libxkbcommon-x11`。

**2、界面中文显示成方块**

系统缺中文字体。Windows 上一般不会遇到；Linux 装一套中文字体（比如 `fonts-noto-cjk`）再重启程序。

**3、投影到大屏后字太小、或者边缘发虚**

先按 F11 进全屏，字号会按屏幕高度重算。还显小就把显示分辨率调低一档，比改界面省事——投影仪的分辨率往往远低于电脑屏幕，硬拉高只会更糊。

另外别用系统的缩放倍率（125%、150% 这类）。窗口缩放和照片缩放不是一回事，字会被重新采样。

**4、抽奖结果能作弊吗**

程序不联网、没有后门、结果可复现，但它自证不了"我没动过名单"。要更硬的公信力，靠公开种子加现场监督，见「四、关于公平」。

**5、数据存在哪**

参与者、奖品、设置在 `data/` 下的 JSON 里，抽奖历史在 `data/lottery.db`。程序不往系统目录写东西，拷走整个文件夹就能带走全部数据。

**6、没有音效声音**

音效依赖 `pygame`，没装的时候程序自动禁用，不影响抽奖。要开就 `pip install pygame`，四段声音可以在设置页里各换成自己的 WAV。

**7、界面配色想换一种**

顶栏右侧的下拉里五套随时切，下次打开还是这一套。想加第六套，在 `app/ui/theme_manager.py` 里补一组色值就行，不用再抄一份样式表。

**8、设置改了没反应**

先确认点的是「保存」不是「关闭」。如果确实保存了还不生效，跑一次 `python tools/audit_settings_wiring.py --unwired`，它会把"有字段但没人读"的地方列出来。

**9、想换成自己公司的名字和图标**

设置页「品牌」组里改，改完顶栏和大屏当场就换。想连安装包图标一起换，替换 `app/resources/logo-source.png` 后跑 `python tools/make_icon.py`，再重新打包。详见「三、换自己的名字和图标」。

## 十、开源协议

本项目采用 Apache License 2.0（SPDX `Apache-2.0`），全称见 [LICENSE](LICENSE)，第三方组件的许可清单见 [NOTICE](NOTICE)。

简单说：商用、私有化部署、二次开发、改完再卖，都不用另外找我要授权 —— 只要保留版权声明和 NOTICE，改过的文件注明改动即可。

| 你可以 | 你需要 |
|---|---|
| 商用、内部部署、客户现场交付 | 保留 LICENSE 与 NOTICE，不得删掉版权声明 |
| 修改源码、二次开发、换皮重发 | 改过的文件上注明「已修改」 |
| 打包进自己的产品或服务里卖 | 附上 Apache-2.0 的许可副本 |
| 再分发，包括商业再分发 | 用了专利商标的，不得暗示作者为你背书 |

不提供任何担保。年会上抽错奖、名单导出错、电脑当场蓝屏，责任都在使用者这边 —— 正式场合请提前演练一遍，重要名单导出留档。

本仓库早期版本曾在 MIT 与 BUSL-1.1 下发布，那些版本的权利按当时各自的许可证继续有效，不因本版本改变而回收；自本版本起适用 Apache-2.0。

参与开发前看一眼 [CONTRIBUTING.md](CONTRIBUTING.md)：提交信息用中文 `type: 简述`，一个 PR 只做一件事。安全问题走 [SECURITY.md](SECURITY.md)。

## 十一、交流与授权

<p align="center">
  <a href="https://qm.qq.com/cgi-bin/qm/qr?k=0&group_code=661543188"><img src="https://img.shields.io/badge/QQ%E7%BE%A4-661543188-blue.svg?logo=tencentqq&logoColor=white" alt="QQ群"></a>
  <a href="mailto:itxinfei@gmail.com"><img src="https://img.shields.io/badge/email-itxinfei%40gmail.com-orange.svg" alt="email"></a>
  <a href="https://gitee.com/itxinfei"><img src="https://img.shields.io/badge/Gitee-itxinfei-C71D23.svg?logo=gitee&logoColor=white" alt="gitee"></a>
</p>

商业授权、定制开发、现场支持：QQ 747011882 ｜ 邮箱 itxinfei@gmail.com ｜ 公众号「心飞为你飞」

心飞抽奖属于「心飞」系列（Gitee `itxinfei`）。

---

<p align="center">
  <b>如果这个工具帮你省了一个通宵的调试，点个 Star 就是最好的回报。</b>
</p>

## 联系

技术问题、bug 反馈、合作与闭源商用授权，都可以直接找我：

- 邮箱：[itxinfei@gmail.com](mailto:itxinfei@gmail.com)
- QQ：747011882 · QQ 群：[661543188](https://qm.qq.com/cgi-bin/qm/qr?k=gNgch-wCkfUu-QbI7DZSudrax2BN7vY0)
- 微信公众号：心飞为你飞 · 扫码关注
  <img src="docs/心飞为你飞.jpg" alt="心飞为你飞 公众号二维码" width="160">
- Gitee：[gitee.com/itxinfei](https://gitee.com/itxinfei) · GitHub：[github.com/itxinfei](https://github.com/itxinfei)
