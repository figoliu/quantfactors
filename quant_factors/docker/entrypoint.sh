#!/bin/bash

# 启动cron服务
echo "Starting cron service..."
/etc/init.d/cron start

# 检查数据目录是否为空，如果为空则首次下载数据
echo "Checking data directory..."
if [ ! -d "$DATA_DIR" ] || [ -z "$(ls -A "$DATA_DIR")" ]; then
    echo "Data directory is empty, downloading initial data..."
    python3 /app/quant_factors/data/downloader.py
fi

# 启动Jupyter Notebook
echo "Starting Jupyter Notebook..."
jupyter notebook --ip=0.0.0.0 --port=8888 --no-browser --allow-root --NotebookApp.token='' --NotebookApp.password='' --notebook-dir=/app/notebooks