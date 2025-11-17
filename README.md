# SageMath Web 界面

这是一个基于 Flask 的 SageMath Web 界面，让用户能够通过浏览器方便地使用 SageMath 进行数学计算。

## 功能特性

1. **表达式验证** - 验证用户输入的数学表达式是否有效
2. **求导数** - 计算表达式的导数
3. **不定积分** - 计算不定积分，并提供多种形式（标准、简化、展开、因式分解）
4. **定积分** - 计算定积分，并提供数值结果
5. **LaTeX 渲染** - 使用 MathJax 将结果渲染为美观的数学公式
6. **图像绘制** - 绘制函数的图像

## 安装要求

- Python 3.12+
- SageMath（如果已安装）或 SymPy（作为后备）
- uv（用于包管理）

## 安装步骤

1. 确保已安装 uv：
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

2. 安装项目依赖：
```bash
uv sync
```

3. 如果系统已安装 SageMath，应用会自动使用 SageMath。如果没有，应用会使用 SymPy 作为后备。

## 运行应用

### 方法 1: 使用启动脚本（推荐）

```bash
./run.sh
```

### 方法 2: 直接使用 uv

```bash
uv run python app.py
```

### 方法 3: 使用 Flask 命令

```bash
uv run flask run
```

应用将在 `http://localhost:5000` 启动。

打开浏览器访问 `http://localhost:5000` 即可使用。

## 使用说明

1. 在输入框中输入数学表达式（使用 `x` 作为变量）
2. 点击相应的按钮执行操作：
   - **验证表达式** - 检查表达式是否有效
   - **求导数** - 计算导数
   - **不定积分** - 计算不定积分（显示多种形式）
   - **定积分** - 计算定积分（需要输入上下限）
   - **绘制图像** - 绘制函数图像

## 表达式示例

- `x^2 + 3*x + 2`
- `sin(x)`
- `exp(x)`
- `x^3 - 2*x + 1`
- `1/(x^2 + 1)`

## 技术栈

- **后端**: Flask
- **数学计算**: SageMath / SymPy
- **图像绘制**: Matplotlib
- **前端**: HTML, CSS, JavaScript
- **LaTeX 渲染**: MathJax
- **包管理**: uv

## 项目结构

```
sage_web/
├── app.py              # Flask 应用主文件
├── run.sh              # 启动脚本
├── templates/          # HTML 模板
│   └── index.html      # 主页面
├── static/             # 静态文件
│   ├── css/           # CSS 文件
│   └── js/            # JavaScript 文件
├── pyproject.toml      # 项目配置和依赖
├── README.md           # 项目说明
└── .gitignore          # Git 忽略文件
```

## 注意事项

- 如果系统未安装 SageMath，应用会自动使用 SymPy，功能基本相同
- 某些复杂的积分可能需要较长时间计算
- 图像绘制默认范围为 x ∈ [-10, 10]

## 界面展示

### 验证输入格式

![](./doc/image1.png)

### 求导数

![](./doc/image2.png)

### 不定积分

![](./doc/image3.png)

### 定积分

![](./doc/image4.png)

### 绘制图像

![](./doc/image5.png)
