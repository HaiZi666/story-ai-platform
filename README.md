# 课前AI教学资源生成平台

纯Python实现的AI教学资源生成工具，支持生成课前故事、数学动画和互动游戏。

## 功能特性

### 📖 模块一：AI生成故事
- AI生成原创故事（冒险、童话、历史穿越等风格）
- 历史故事·趣事模块（搜索历史典故引出知识点）
- 支持生成配套视频（需配置豆包SeedAce API）

### 📐 模块二：AI数学动画
- 基于Manim框架生成数学可视化动画
- AI自动设计分镜脚本
- AI自动生成Manim Python代码
- 支持多种动画风格（学术风、色彩丰富风、粉笔画风）

### 🎮 模块三：AI生成H5游戏
- 支持多种游戏类型：选择题、判断题、填空题、消消乐、抢答
- 自动生成题目和答案
- 生成可浏览器直接运行的H5游戏
- 支持投影到大屏进行课堂互动

## 技术栈

- **语言**：Python 3.10+
- **GUI**：tkinter（内置库，无需额外安装）
- **AI服务**：MiniMax API（火山引擎开放平台）
- **动画引擎**：ManimCE
- **视频生成**：豆包SeedAce 2.0（火山引擎开放平台，可选）

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API Key

```bash
cp .env.example .env
# 编辑 .env，填入实际API Key
```

### 3. 配置Manim（可选，用于数学动画功能）

```bash
# 安装ManimCE
pip install manim

# 确认Manim已安装
manim --version
```

### 4. 运行程序

```bash
python main.py
```

## 目录结构

```
story-ai-platform/
├── main.py                    # 主程序入口
├── requirements.txt           # Python依赖
├── .env.example               # 环境变量示例
├── core/                     # 核心模块
│   ├── __init__.py
│   ├── config.py             # 配置管理
│   ├── minimax_client.py     # MiniMax API客户端
│   ├── seedace_client.py     # 豆包SeedAce客户端
│   ├── manim_renderer.py     # Manim渲染器
│   └── h5_game_generator.py  # H5游戏生成器
├── ui/                       # UI模块
│   ├── __init__.py
│   └── main_window.py        # 主窗口界面
├── utils/                    # 工具模块
│   └── __init__.py
└── output/                   # 输出目录
    ├── stories/              # 生成的故事
    ├── animations/           # 生成的动画
    ├── games/                # 生成的游戏
    └── manim_scripts/        # Manim脚本备份
```

## 使用说明

### AI生成故事
1. 输入知识点（如：勾股定理、光合作用）
2. 选择年级和故事风格
3. 点击「生成故事」
4. 可对生成的故事进行编辑
5. 故事自动保存到 output/stories/ 目录

### AI数学动画
1. 输入数学知识点（如：三角函数、圆的面积）
2. 选择动画风格和时长
3. 点击「生成分镜脚本」→ AI生成分镜和Manim代码
4. 点击「渲染动画」→ 系统执行Manim渲染
5. 动画视频保存到 output/animations/ 目录

### AI生成游戏
1. 输入知识点
2. 选择游戏类型（选择题/填空题/消消乐/抢答）
3. 选择题目数量和难度
4. 点击「生成游戏」
5. 点击「打开游戏」在浏览器中体验
6. 游戏文件保存到 output/games/ 目录

## API配置

### MiniMax API
- 申请地址：https://www.minimax.chat/
- 用于：故事生成、动画分镜生成、游戏题目生成

### 豆包SeedAce 2.0 API
- 申请地址：https://www.volcengine.com/docs/82379/2291680
- 用于：故事视频生成（可选功能）

## 常见问题

**Q: 运行报错"MINIMAX_API_KEY 未配置"**
A: 请复制 .env.example 为 .env，并填入有效的API Key

**Q: 数学动画渲染失败**
A: 请确保已安装ManimCE：pip install manim

**Q: 界面显示不完整**
A: 请使用Python 3.10及以上版本，并确保屏幕分辨率足够

## License

MIT
