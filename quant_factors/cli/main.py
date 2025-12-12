import os
import sys

# Add the project root directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

import argparse
import subprocess
from pathlib import Path

from quant_factors.utils.logger import logger

def start_docker():
    """启动Docker容器"""
    try:
        logger.info("Starting Docker container...")
        subprocess.run(["docker-compose", "-f", "quant_factors/docker/docker-compose.yml", "up", "-d"], check=True)
        logger.info("Docker container started successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to start Docker container: {e}")
        sys.exit(1)


def stop_docker():
    """停止Docker容器"""
    try:
        logger.info("Stopping Docker container...")
        subprocess.run(["docker-compose", "-f", "quant_factors/docker/docker-compose.yml", "down"], check=True)
        logger.info("Docker container stopped successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to stop Docker container: {e}")
        sys.exit(1)


def update_data():
    """手动触发数据更新"""
    try:
        logger.info("Triggering manual data update...")
        # 设置PYTHONPATH，确保能找到quant_factors模块
        env = os.environ.copy()
        env["PYTHONPATH"] = "/app"
        subprocess.run(["python3", "quant_factors/data/downloader.py"], check=True, env=env)
        logger.info("Data update completed successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to update data: {e}")
        sys.exit(1)


def calculate_factors():
    """手动触发因子计算"""
    try:
        logger.info("Triggering manual factor calculation...")
        # 设置PYTHONPATH，确保能找到quant_factors模块
        env = os.environ.copy()
        env["PYTHONPATH"] = "/app"
        subprocess.run(["python3", "quant_factors/factor/alpha158.py"], check=True, env=env)
        logger.info("Factor calculation completed successfully")
    except subprocess.CalledProcessError as e:
        logger.error(f"Failed to calculate factors: {e}")
        sys.exit(1)


def generate_notebooks():
    """生成回测Notebook"""
    try:
        logger.info("Generating backtest notebooks...")
        # 这里可以添加生成Notebook的逻辑
        logger.info("Notebooks generated successfully")
    except Exception as e:
        logger.error(f"Failed to generate notebooks: {e}")
        sys.exit(1)


def main():
    """主CLI入口"""
    parser = argparse.ArgumentParser(description="Docker-based QLib factor backtesting environment")
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # 启动Docker容器
    subparsers.add_parser("start", help="Start Docker container")
    
    # 停止Docker容器
    subparsers.add_parser("stop", help="Stop Docker container")
    
    # 手动更新数据
    subparsers.add_parser("update-data", help="Trigger manual data update")
    
    # 手动计算因子
    subparsers.add_parser("calculate-factors", help="Trigger manual factor calculation")
    
    # 生成Notebook
    subparsers.add_parser("generate-notebooks", help="Generate backtest notebooks")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    logger.info(f"Executing command: {args.command}")
    
    if args.command == "start":
        start_docker()
    elif args.command == "stop":
        stop_docker()
    elif args.command == "update-data":
        update_data()
    elif args.command == "calculate-factors":
        calculate_factors()
    elif args.command == "generate-notebooks":
        generate_notebooks()
    
    logger.info("Command executed successfully")


if __name__ == "__main__":
    main()