# ⚡ Local OJ — 本地在线判题系统

一个纯本地运行的在线判题练习系统，无需登录，开箱即用。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python FastAPI + uvicorn |
| 前端 | React 18 + Vite + Monaco Editor |
| 判题 | 本地编译运行，subprocess 沙箱 |

## 支持的编程语言

- **C** (gcc)
- **C++** (g++)
- **Java** (javac)
- **Python** (python)
- **JavaScript** (node)

## 快速开始

### 1. 安装依赖

```bash
# Python 依赖
pip install -r backend/requirements.txt

# 前端依赖（首次需要）
cd frontend
npm install
npm run build
cd ..
```

### 2. 启动

```bash
python run.py
```

浏览器自动打开 `http://127.0.0.1:8000`。

### 开发模式

```bash
# 终端1: 启动后端
python run.py --dev

# 终端2: 启动前端热更新
cd frontend
npm run dev
```

前端开发服务器运行在 `http://localhost:5173`，自动代理 API 到后端。

## 目录结构

```
oj/
├── backend/
│   ├── main.py          # FastAPI 服务
│   ├── judge.py         # 判题引擎（编译+运行+比对）
│   ├── problems.py      # 题目加载器
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── App.jsx           # 主应用
│       ├── App.css           # 暗色主题样式
│       └── pages/
│           ├── ProblemList.jsx    # 题目列表
│           └── ProblemDetail.jsx  # 题目详情+编辑器+结果
├── problems/             # 题目存储目录
│   ├── 001-a-plus-b/
│   │   ├── problem.json
│   │   └── testcases.json
│   └── ...
└── run.py               # 启动入口
```

## 添加新题目

在 `problems/` 目录下创建新文件夹：

```
problems/005-my-problem/
├── problem.json      # 题目描述
└── testcases.json    # 测试用例
```

### problem.json 格式

```json
{
  "id": "005",
  "title": "题目名称",
  "difficulty": "Easy / Medium / Hard",
  "description": "题目描述（支持 Markdown）",
  "input_format": "输入格式说明",
  "output_format": "输出格式说明",
  "constraints": "限制条件",
  "time_limit_ms": 1000,
  "memory_limit_mb": 256,
  "samples": [
    {"input": "样例输入", "output": "样例输出"}
  ],
  "templates": {
    "python": "模板代码",
    "cpp": "模板代码"
  }
}
```

### testcases.json 格式

```json
{
  "testcases": [
    {"input": "输入1", "expected": "期望输出1"},
    {"input": "输入2", "expected": "期望输出2"}
  ]
}
```

## 判题结果

| 结果 | 含义 |
|------|------|
| ✅ Accepted (AC) | 通过全部测试 |
| ❌ Wrong Answer (WA) | 输出与预期不符 |
| ⏱ Time Limit Exceeded (TLE) | 运行超时 |
| 💥 Runtime Error (RE) | 运行时错误 |
| 🔧 Compilation Error (CE) | 编译失败 |

## API 端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/problems` | 题目列表 |
| GET | `/api/problems/{id}` | 题目详情 |
| POST | `/api/judge` | 提交代码判题 |
