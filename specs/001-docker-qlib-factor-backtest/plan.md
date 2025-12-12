# 实施计划: Docker QLib因子回测环境

**分类**: `001-docker-qlib-factor-backtest` | **日期**: 2025-12-11 | **规范**: [link]
**输入**: 来自 `/specs/001-docker-qlib-factor-backtest/spec.md` 的功能规范
**注意**: 此模板由 `/speckit.plan` 命令填充. 执行工作流程请参考 `.specify/templates/commands/plan.md`.

## 核心

从功能规范中提取: 主要需求 + 研究得出的技术方案

1. 创建标准化的Docker环境，包含QLib、Jupyter Notebook和相关依赖
2. 实现每天19点45自动从GitHub仓库下载最新数据并覆盖旧数据
3. 自动计算QLib自带的Alpha158因子并保存为pickle文件
4. 生成两个Jupyter Notebook文件，分别用于CSI300股票池回测和涨幅前300股票回测
5. 使用QLib自带的LGBModel进行回测，标签为1日、5日、10日回报率
6. 回测范围为过去两个月，分析top5因子对不同回报率的影响

## 技术假设

**语言/版本**: Python 3.8+ (QLib要求)
**主要依赖**: QLib 0.8.9, Jupyter Notebook, Docker, LightGBM, pandas, numpy, scipy
**存储**: 本地文件系统 (Docker卷挂载)
**测试**: pytest
**目标平台**: Linux/macOS/Windows (Docker兼容)
**项目类型**: 单项目 - 命令行工具
**性能目标**: Docker容器启动时间 < 60秒, 因子计算时间 < 30分钟
**规模**: 支持5年中国A股数据，覆盖3000+股票

## 章程检查
*必须在阶段 0 研究前通过. 阶段 1 设计后重新检查.*

1. **模块化设计**: ✅ 功能将按模块划分，包括Docker配置、数据更新、因子计算和Notebook生成
2. **无图形界面**: ✅ 纯命令行工具，无图形用户界面
3. **CLI优先**: ✅ 所有功能通过CLI暴露
4. **测试优先**: ✅ 使用pytest进行测试
5. **数据驱动**: ✅ 所有计算基于明确的数据模型
6. **性能优化**: ✅ 支持并行计算，提供性能指标

## 项目结构

### 文档(此功能)

```
specs/001-docker-qlib-factor-backtest/
├── plan.md              # 此文件 (/speckit.plan 命令输出)
├── research.md          # 阶段 0 输出 (/speckit.plan 命令)
├── data-model.md        # 阶段 1 输出 (/speckit.plan 命令)
├── quickstart.md        # 阶段 1 输出 (/speckit.plan 命令)
├── contracts/           # 阶段 1 输出 (/speckit.plan 命令)
└── tasks.md             # 阶段 2 输出 (/speckit.tasks 命令 - 基于 /speckit.plan 创建)
```

### 源代码(仓库结构)

```
src/
├── docker/              # Docker相关配置和脚本
│   ├── Dockerfile       # 主Dockerfile
│   ├── docker-compose.yml # Docker Compose配置
│   └── entrypoint.sh    # 容器启动脚本
├── data/                # 数据更新相关代码
│   ├── downloader.py    # GitHub数据下载器
│   └── updater.py       # 自动更新调度
├── factor/              # 因子计算相关代码
│   └── alpha158.py      # Alpha158因子计算
├── notebooks/           # Jupyter Notebook模板
│   ├── csi300_backtest.ipynb # CSI300股票池回测模板
│   └── top300_backtest.ipynb # 涨幅前300股票回测模板
├── cli/                 # 命令行接口
│   └── main.py          # 主CLI入口
└── utils/               # 通用工具函数
    └── logger.py        # 日志工具

tests/
├── unit/                # 单元测试
│   ├── test_downloader.py
│   ├── test_updater.py
│   └── test_alpha158.py
└── integration/         # 集成测试
    └── test_end_to_end.py
```

**结构原则**: 采用模块化设计，按功能划分目录，便于维护和扩展

## 复杂度与权衡
*仅在章程检查有必要证明合规时填写*

| 权衡 | 为什么需要? | 选择更简单解决方案的原因 |
|------|------------|--------------------------|
| 采用Docker容器化 | 确保环境一致性，简化部署 | 避免用户手动配置复杂的依赖环境 |
| 自动数据更新 | 确保数据时效性，提高研究效率 | 减少用户手动更新数据的工作量 |
| 使用QLib自带的Alpha158 | 利用成熟的因子库，保证因子质量 | 避免从零开始实现复杂的因子计算 |
| 生成Jupyter Notebook模板 | 提供标准化的回测流程，节省用户时间 | 减少用户编写回测代码的工作量 |