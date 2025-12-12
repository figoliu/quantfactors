FROM ubuntu:22.04

# 设置环境变量
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-venv \
    git \
    cron \
    wget \
    unzip \
    && rm -rf /var/lib/apt/lists/*

# 安装Python依赖
RUN pip3 install --upgrade pip
RUN pip3 install \
    pyqlib==0.9.7 \
    lightgbm==4.3.0 \
    pandas>=2.0.0 \
    numpy>=1.24.0 \
    scipy>=1.9.0 \
    jupyter==1.1.1 \
    requests>=2.31.0

# 创建工作目录
WORKDIR /app

# 复制项目文件
COPY . /app

# 创建数据目录
RUN mkdir -p ~/.qlib/qlib_data/cn_data ~/.qlib/qlib_data/cn_data/pickle

# 复制cron配置
COPY quant_factors/docker/cronjob /etc/cron.d/quant-factors
RUN chmod 0644 /etc/cron.d/quant-factors
RUN crontab /etc/cron.d/quant-factors

# 复制入口脚本
COPY quant_factors/docker/entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh

# 确保Notebook目录存在
RUN mkdir -p /app/notebooks

# 将Notebook文件复制到Jupyter工作目录
COPY quant_factors/notebooks/*.ipynb /app/notebooks/

# 暴露端口
EXPOSE 8888

# 设置入口点
ENTRYPOINT ["/app/entrypoint.sh"]