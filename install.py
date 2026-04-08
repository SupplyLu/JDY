#!/usr/bin/env python3
"""
JDY 项目一键安装脚本
支持 Windows/Linux/macOS
"""
import os
import sys
import subprocess
import platform
from pathlib import Path

# 项目根目录（基于脚本位置动态定位）
PROJECT_ROOT = Path(__file__).resolve().parent
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
DATA_DIR = PROJECT_ROOT / "data" / "raw"
VENV_DIR = PROJECT_ROOT / ".venv"


def print_header(text):
    """打印带格式的标题"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def check_python_version():
    """检查 Python 版本"""
    print_header("检查 Python 版本")
    version = sys.version_info
    print(f"当前 Python 版本: {version.major}.{version.minor}.{version.micro}")

    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ 错误: 需要 Python 3.8 或更高版本")
        sys.exit(1)

    print("✓ Python 版本符合要求")


def create_venv():
    """创建虚拟环境"""
    print_header("创建 Python 虚拟环境")

    if VENV_DIR.exists():
        print(f"虚拟环境已存在: {VENV_DIR}")
        response = input("是否重新创建？(y/N): ").strip().lower()
        if response == 'y':
            import shutil
            shutil.rmtree(VENV_DIR)
        else:
            print("跳过虚拟环境创建")
            return

    print(f"正在创建虚拟环境: {VENV_DIR}")
    subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)
    print("✓ 虚拟环境创建成功")


def get_venv_python():
    """获取虚拟环境中的 Python 可执行文件路径"""
    if platform.system() == "Windows":
        return VENV_DIR / "Scripts" / "python.exe"
    else:
        return VENV_DIR / "bin" / "python"


def get_venv_pip():
    """获取虚拟环境中的 pip 可执行文件路径"""
    if platform.system() == "Windows":
        return VENV_DIR / "Scripts" / "pip.exe"
    else:
        return VENV_DIR / "bin" / "pip"


def install_python_deps():
    """安装 Python 依赖"""
    print_header("安装 Python 依赖")

    requirements_file = PROJECT_ROOT / "requirements.txt"
    if not requirements_file.exists():
        print("❌ 错误: requirements.txt 不存在")
        sys.exit(1)

    pip_exe = get_venv_pip()
    print(f"使用 pip: {pip_exe}")
    print(f"安装依赖: {requirements_file}")

    subprocess.run([str(pip_exe), "install", "--upgrade", "pip"], check=True)
    subprocess.run([str(pip_exe), "install", "-r", str(requirements_file)], check=True)

    print("✓ Python 依赖安装成功")


def check_node():
    """检查 Node.js 和 npm 是否安装"""
    print_header("检查 Node.js 环境")

    try:
        node_version = subprocess.run(
            ["node", "--version"],
            capture_output=True,
            text=True,
            check=True
        )
        npm_version = subprocess.run(
            ["npm", "--version"],
            capture_output=True,
            text=True,
            check=True
        )

        print(f"Node.js 版本: {node_version.stdout.strip()}")
        print(f"npm 版本: {npm_version.stdout.strip()}")
        print("✓ Node.js 环境检测成功")
        return True

    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ 未检测到 Node.js 或 npm")
        print("\n前端需要 Node.js 环境，请访问以下地址下载安装:")
        print("  https://nodejs.org/")
        print("\n推荐版本: Node.js 18 LTS 或 20 LTS")
        return False


def install_frontend_deps():
    """安装前端依赖"""
    print_header("安装前端依赖")

    if not FRONTEND_DIR.exists():
        print("⚠ 警告: frontend 目录不存在，跳过前端依赖安装")
        return

    package_json = FRONTEND_DIR / "package.json"
    if not package_json.exists():
        print("⚠ 警告: package.json 不存在，跳过前端依赖安装")
        return

    print(f"前端目录: {FRONTEND_DIR}")
    print("正在安装 npm 依赖...")

    subprocess.run(
        ["npm", "install"],
        cwd=str(FRONTEND_DIR),
        check=True
    )

    print("✓ 前端依赖安装成功")


def create_data_dirs():
    """创建数据目录"""
    print_header("创建数据目录")

    dirs = [
        DATA_DIR,
        PROJECT_ROOT / "data" / "processed",
        PROJECT_ROOT / "logs",
    ]

    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ {dir_path}")

    print("✓ 数据目录创建成功")


def create_startup_scripts():
    """创建启动脚本"""
    print_header("创建启动脚本")

    # Windows 后端启动脚本
    if platform.system() == "Windows":
        backend_script = PROJECT_ROOT / "run_backend.bat"
        backend_script.write_text(
            f"""@echo off
cd /d "{PROJECT_ROOT}"
call "{VENV_DIR}\\Scripts\\activate.bat"
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
""",
            encoding="utf-8"
        )
        print(f"✓ {backend_script}")

        # Windows 前端启动脚本
        frontend_script = PROJECT_ROOT / "run_frontend.bat"
        frontend_script.write_text(
            f"""@echo off
cd /d "{FRONTEND_DIR}"
npm run dev
""",
            encoding="utf-8"
        )
        print(f"✓ {frontend_script}")

    else:
        # Unix 后端启动脚本
        backend_script = PROJECT_ROOT / "run_backend.sh"
        backend_script.write_text(
            f"""#!/bin/bash
cd "{PROJECT_ROOT}"
source "{VENV_DIR}/bin/activate"
python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
""",
            encoding="utf-8"
        )
        backend_script.chmod(0o755)
        print(f"✓ {backend_script}")

        # Unix 前端启动脚本
        frontend_script = PROJECT_ROOT / "run_frontend.sh"
        frontend_script.write_text(
            f"""#!/bin/bash
cd "{FRONTEND_DIR}"
npm run dev
""",
            encoding="utf-8"
        )
        frontend_script.chmod(0o755)
        print(f"✓ {frontend_script}")

    print("✓ 启动脚本创建成功")


def print_next_steps():
    """打印后续步骤"""
    print_header("安装完成")

    print("\n📋 后续步骤:\n")

    print("1. 生成模拟数据:")
    if platform.system() == "Windows":
        venv_python = f"{VENV_DIR}\\Scripts\\python.exe"
    else:
        venv_python = f"{VENV_DIR}/bin/python"

    print(f"""
   {venv_python} simulation/station_generator.py --city beijing --count 240
   {venv_python} simulation/station_generator.py --city shanghai --count 200
   {venv_python} simulation/vehicle_generator.py --count 60
   {venv_python} simulation/traffic_generator.py
   {venv_python} simulation/grid_generator.py
""")

    print("2. 启动后端服务:")
    if platform.system() == "Windows":
        print(f"   run_backend.bat")
    else:
        print(f"   ./run_backend.sh")
    print("   访问: http://localhost:8000")

    print("\n3. 启动前端服务 (另开终端):")
    if platform.system() == "Windows":
        print(f"   run_frontend.bat")
    else:
        print(f"   ./run_frontend.sh")
    print("   访问: http://localhost:5173")

    print("\n4. 运行测试:")
    print(f"   {venv_python} -m pytest tests/ -v")

    print("\n📖 详细文档请查看: JDY开发手册.md")
    print("=" * 60 + "\n")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("  JDY 充电站推荐系统 - 一键安装")
    print("=" * 60)
    print(f"\n项目根目录: {PROJECT_ROOT}")
    print(f"操作系统: {platform.system()} {platform.release()}")

    try:
        # 1. 检查 Python 版本
        check_python_version()

        # 2. 创建虚拟环境
        create_venv()

        # 3. 安装 Python 依赖
        install_python_deps()

        # 4. 检查 Node.js
        has_node = check_node()

        # 5. 安装前端依赖（如果有 Node.js）
        if has_node:
            install_frontend_deps()
        else:
            print("\n⚠ 跳过前端依赖安装（需要先安装 Node.js）")

        # 6. 创建数据目录
        create_data_dirs()

        # 7. 创建启动脚本
        create_startup_scripts()

        # 8. 打印后续步骤
        print_next_steps()

    except subprocess.CalledProcessError as e:
        print(f"\n❌ 安装失败: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\n\n⚠ 安装被用户中断")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 未知错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
