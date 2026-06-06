#!/usr/bin/env python
"""
Local OJ — 本地在线判题系统启动脚本

用法:
    python run.py              # 启动后端 + 打开浏览器（需先构建前端）
    python run.py --dev        # 开发模式：启动后端（前端用 npm run dev）
    python run.py --build      # 构建前端，然后启动

首次使用:
    cd frontend && npm install && npm run build && cd ..
    pip install -r backend/requirements.txt
    python run.py
"""

import sys
import os
import subprocess
import webbrowser
from pathlib import Path

ROOT = Path(__file__).parent


def start_backend():
    """Start FastAPI backend."""
    os.chdir(ROOT)
    import uvicorn
    from backend.main import app
    print("🚀 Local OJ 后端启动: http://127.0.0.1:8000")
    uvicorn.run(app, host="127.0.0.1", port=8000)


def build_frontend():
    """Build React frontend."""
    frontend_dir = ROOT / "frontend"
    if not (frontend_dir / "node_modules").exists():
        print("📦 安装前端依赖...")
        subprocess.run(["npm", "install"], cwd=frontend_dir, check=True)
    print("🔨 构建前端...")
    subprocess.run(["npm", "run", "build"], cwd=frontend_dir, check=True)
    print("✅ 前端构建完成")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""

    if mode == "--dev":
        print("🔧 开发模式")
        print("   后端: http://127.0.0.1:8000")
        print("   前端: http://localhost:5173（请手动运行 cd frontend && npm run dev）")
        start_backend()

    elif mode == "--build":
        build_frontend()
        webbrowser.open("http://127.0.0.1:8000")
        start_backend()

    else:
        # Default: serve pre-built frontend or show instructions
        dist = ROOT / "frontend" / "dist"
        if not dist.exists():
            print("⚠ 未找到前端构建文件。")
            print()
            print("请先运行以下命令构建前端：")
            print("  cd frontend")
            print("  npm install")
            print("  npm run build")
            print("  cd ..")
            print()
            print("或使用 --build 自动构建：")
            print("  python run.py --build")
            print()
            print("或使用开发模式：")
            print("  python run.py --dev")
            sys.exit(1)

        webbrowser.open("http://127.0.0.1:8000")
        start_backend()
