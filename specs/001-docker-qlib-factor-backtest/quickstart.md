# 快速开始: Docker QLib因子回测环境

**日期**: 2025-12-11
**功能**: Docker QLib因子回测环境
**来源**: `specs/001-docker-qlib-factor-backtest/spec.md`

## 环境要求

- Docker 20.10+（推荐Docker Desktop）
- Docker Compose 2.0+（如使用Docker Desktop，已包含）
- 至少8GB RAM（推荐16GB）
- 至少50GB可用磁盘空间
- 支持Linux/macOS/Windows系统

## 安装和启动

### 1. 克隆仓库

```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. 启动Docker容器

```bash
# 使用docker-compose启动容器
docker-compose up -d

# 或使用docker命令直接启动
docker build -t qlib-factor-backtest .
docker run -d -p 8888:8888 -v ~/.qlib:/root/.qlib qlib-factor-backtest
```

### 3. 访问Jupyter Notebook

容器启动后，在浏览器中访问：
```
http://localhost:8888
```

首次访问需要输入token，可通过以下命令获取：
```bash
docker logs <container-id> | grep token
```

## 基本使用

### 1. 自动数据更新

系统会在每天19:45自动从GitHub下载最新数据。首次启动时会自动下载最新数据。

也可以手动触发数据更新：

```bash
# 进入容器
docker exec -it <container-id> bash

# 手动触发数据更新
python src/data/updater.py --force
```

### 2. 因子计算

```bash
# 进入容器
docker exec -it <container-id> bash

# 执行因子计算
python src/factor/alpha158.py
```

因子计算结果将保存到：
```
~/.qlib/qlib_data/cn_data/pickle/
```

### 3. 运行回测Notebook

在Jupyter Notebook中，导航到`notebooks/`目录，选择要运行的回测Notebook：

- `csi300_backtest.ipynb`：CSI300股票池回测
- `top300_backtest.ipynb`：涨幅前300股票回测

点击"Kernel" -> "Restart & Run All"运行整个Notebook。

## 高级配置

### 1. 修改数据更新时间

编辑`src/data/updater.py`文件，修改`CRON_SCHEDULE`变量：

```python
# 默认每天19:45
CRON_SCHEDULE = "45 19 * * *"
```

### 2. 调整回测参数

编辑`src/notebooks/config.py`文件，修改回测配置：

```python
# 回测参数配置
BACKTEST_CONFIG = {
    "start_date": "2025-01-01",
    "end_date": "2025-12-31",
    "stock_pool": "csi300",  # 或 "top300"
    "labels": ["1d", "5d", "10d"],
    "model": "lgb",
    "params": {
        "learning_rate": 0.01,
        "max_depth": 3,
        "num_leaves": 63,
        "n_estimators": 100
    }
}
```

### 3. 调整Docker资源限制

编辑`docker-compose.yml`文件，修改资源限制：

```yaml
version: '3.8'
services:
  qlib-factor-backtest:
    build: .
    ports:
      - "8888:8888"
    volumes:
      - ~/.qlib:/root/.qlib
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: '16G'
        reservations:
          cpus: '2'
          memory: '8G'
```

## 目录结构

```
├── src/
│   ├── docker/              # Docker相关配置和脚本
│   ├── data/                # 数据更新相关代码
│   ├── factor/              # 因子计算相关代码
│   ├── notebooks/           # Jupyter Notebook模板
│   ├── cli/                 # 命令行接口
│   └── utils/               # 通用工具函数
├── tests/                   # 测试代码
├── specs/                   # 规格文档
├── docker-compose.yml       # Docker Compose配置
└── README.md                # 项目说明
```

## 日志查看

```bash
# 查看容器日志
docker logs -f <container-id>

# 查看特定日志文件
docker exec -it <container-id> cat /root/.qlib/logs/qlib.log
docker exec -it <container-id> cat /root/.qlib/logs/data_updater.log
docker exec -it <container-id> cat /root/.qlib/logs/factor_calculator.log
```

## 常见问题

### 1. 容器启动失败

**问题**：容器启动后立即退出
**解决方案**：
- 检查Docker版本是否符合要求
- 检查系统资源是否充足
- 查看容器日志获取具体错误信息

### 2. Jupyter Notebook无法访问

**问题**：无法通过localhost:8888访问Notebook
**解决方案**：
- 检查容器是否正在运行
- 检查端口映射是否正确
- 检查防火墙设置

### 3. 数据下载失败

**问题**：无法从GitHub下载数据
**解决方案**：
- 检查网络连接
- 检查GitHub仓库是否可用
- 手动下载数据并解压到~/.qlib/qlib_data/cn_data目录

### 4. 因子计算超时

**问题**：因子计算时间过长或超时
**解决方案**：
- 增加Docker容器的内存限制
- 调整因子计算的并行进程数
- 只计算部分因子或部分股票

### 5. Notebook运行报错

**问题**：Notebook运行时出现错误
**解决方案**：
- 检查数据是否已正确下载
- 检查因子计算是否已完成
- 检查依赖包是否已正确安装
- 查看错误信息，针对性解决

## 性能优化建议

1. **增加Docker容器资源**：根据实际情况调整CPU和内存限制
2. **使用SSD存储**：提高数据读写速度
3. **定期清理旧数据**：删除不需要的历史数据，节省存储空间
4. **优化因子计算**：调整并行进程数，平衡CPU和内存使用
5. **使用缓存**：启用Jupyter Notebook的输出缓存，提高重复运行速度

## 升级和维护

### 1. 更新镜像

```bash
# 拉取最新代码
git pull

# 重新构建镜像
docker-compose build

# 重启容器
docker-compose down
docker-compose up -d
```

### 2. 备份数据

```bash
# 备份QLib数据
tar -czf qlib_data_backup.tar.gz ~/.qlib/qlib_data
```

### 3. 恢复数据

```bash
# 恢复QLib数据
tar -xzf qlib_data_backup.tar.gz -C ~/.qlib/
```

## 联系和支持

- 项目文档：查看项目README.md
- 问题反馈：提交GitHub Issue
- 技术支持：联系项目维护者

## 许可证

[MIT License](LICENSE)

## 贡献

欢迎提交Pull Request贡献代码！请确保遵循项目的编码规范和测试要求。

## 致谢

- [QLib](https://github.com/microsoft/QLib)：微软开源的量化投资框架
- [LightGBM](https://github.com/microsoft/LightGBM)：高效的梯度提升框架
- [Jupyter](https://jupyter.org/)：交互式数据分析工具
- [Docker](https://www.docker.com/)：容器化平台

---

**注意**：本项目仅供研究和学习使用，不构成投资建议。投资有风险，入市需谨慎。