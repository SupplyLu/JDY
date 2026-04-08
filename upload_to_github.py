#!/usr/bin/env python3
"""
JDY 项目一键上传到 GitHub 脚本

使用方法：
1. 在 GitHub 创建 Personal Access Token (Settings > Developer settings > Personal access tokens)
   需要权限: repo (全部)
2. 运行: python upload_to_github.py
3. 按提示输入 Token 和仓库名称
"""

import subprocess
import sys
import os
from pathlib import Path

def run_command(cmd, cwd=None):
    """执行命令并返回结果"""
    result = subprocess.run(
        cmd,
        shell=True,
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding='utf-8'
    )
    return result.returncode, result.stdout, result.stderr

def main():
    project_root = Path(__file__).resolve().parent

    print("=" * 60)
    print("JDY 项目 GitHub 上传工具")
    print("=" * 60)

    # 检查 git 状态
    print("\n[1/5] 检查 Git 状态...")
    returncode, stdout, stderr = run_command("git status", cwd=project_root)
    if returncode != 0:
        print(f"错误: 当前目录不是 Git 仓库\n{stderr}")
        sys.exit(1)
    print("✓ Git 仓库正常")

    # 获取用户输入
    print("\n[2/5] 配置 GitHub 信息...")
    github_token = input("请输入 GitHub Personal Access Token: ").strip()
    if not github_token:
        print("错误: Token 不能为空")
        sys.exit(1)

    repo_name = input("请输入仓库名称 (例如: JDY-Charging-Station): ").strip()
    if not repo_name:
        print("错误: 仓库名称不能为空")
        sys.exit(1)

    repo_description = input("仓库描述 (可选，直接回车跳过): ").strip()
    if not repo_description:
        repo_description = "基于NSGA-III多目标优化算法的充电站智能推荐系统"

    is_private = input("是否设为私有仓库? (y/N): ").strip().lower() == 'y'

    # 创建 GitHub 仓库
    print("\n[3/5] 创建 GitHub 仓库...")
    import requests

    headers = {
        "Authorization": f"token {github_token}",
        "Accept": "application/vnd.github.v3+json"
    }

    data = {
        "name": repo_name,
        "description": repo_description,
        "private": is_private,
        "auto_init": False
    }

    response = requests.post(
        "https://api.github.com/user/repos",
        headers=headers,
        json=data
    )

    if response.status_code == 201:
        repo_info = response.json()
        clone_url = repo_info["clone_url"]
        html_url = repo_info["html_url"]
        print(f"✓ 仓库创建成功: {html_url}")
    elif response.status_code == 422:
        print("仓库已存在，尝试使用现有仓库...")
        # 获取用户信息
        user_response = requests.get("https://api.github.com/user", headers=headers)
        if user_response.status_code == 200:
            username = user_response.json()["login"]
            clone_url = f"https://github.com/{username}/{repo_name}.git"
            html_url = f"https://github.com/{username}/{repo_name}"
            print(f"✓ 使用现有仓库: {html_url}")
        else:
            print(f"错误: 无法获取用户信息\n{user_response.text}")
            sys.exit(1)
    else:
        print(f"错误: 创建仓库失败 (HTTP {response.status_code})")
        print(response.text)
        sys.exit(1)

    # 配置 Git 远程仓库
    print("\n[4/5] 配置 Git 远程仓库...")

    # 检查是否已有 origin
    returncode, stdout, stderr = run_command("git remote get-url origin", cwd=project_root)
    if returncode == 0:
        print("检测到已有 origin，移除旧配置...")
        run_command("git remote remove origin", cwd=project_root)

    # 添加新的 origin (使用 token 认证)
    auth_url = clone_url.replace("https://", f"https://{github_token}@")
    returncode, stdout, stderr = run_command(f'git remote add origin "{auth_url}"', cwd=project_root)
    if returncode != 0:
        print(f"错误: 添加远程仓库失败\n{stderr}")
        sys.exit(1)
    print("✓ 远程仓库配置完成")

    # 推送到 GitHub
    print("\n[5/5] 推送代码到 GitHub...")
    returncode, stdout, stderr = run_command("git push -u origin master", cwd=project_root)
    if returncode != 0:
        print(f"错误: 推送失败\n{stderr}")
        # 尝试强制推送
        print("尝试强制推送...")
        returncode, stdout, stderr = run_command("git push -u origin master --force", cwd=project_root)
        if returncode != 0:
            print(f"错误: 强制推送也失败\n{stderr}")
            sys.exit(1)

    print("✓ 代码推送成功")

    # 完成
    print("\n" + "=" * 60)
    print("上传完成！")
    print("=" * 60)
    print(f"\nGitHub 仓库地址: {html_url}")
    print(f"克隆命令: git clone {clone_url}")
    print("\n部署方法:")
    print("1. git clone <仓库地址>")
    print("2. cd <仓库目录>")
    print("3. python install.py")
    print("4. 运行 run_all.bat (Windows) 或 ./run_all.sh (Linux/macOS)")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {e}")
        sys.exit(1)
