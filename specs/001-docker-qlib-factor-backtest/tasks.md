---
description: "功能实现任务列表模板"
---

# 任务: Docker QLib因子回测环境

**输入**: 来自 `/specs/001-docker-qlib-factor-backtest/` 的设计文件
**前置条件**: plan.md(必需), spec.md(必需), research.md, data-model.md

**测试**: 以下示例包含测试任务。测试是可选的 - 仅在功能规范中明确要求时才包含。

**组织结构**: 任务按用户故事分组，以便每个故事可以独立实现和测试。

## 格式: `[ID] [P] [Story] 描述`
- **[P]**: 可以并行执行(不同文件，无依赖关系)
- **[Story]**: 该任务属于哪个用户故事，例如: US1, US2, US3
- 在实现中包含确切的文件路径

## 路径约定
- **单项目**: 仓库根目录下的 `src/` & `tests/`

## 阶段 1: 设置(共享基础设施)

**目标**: 项目初始化和共享基础设施设置

- [X] T001 [P] 初始化项目目录结构
- [X] T002 [P] 创建.gitignore文件，排除不需要的文件
- [X] T003 [P] 创建pyproject.toml或setup.py配置文件
- [X] T004 [P] 安装开发依赖，包括pytest等

---

## 阶段 2: 基础(所有故事的前置条件)

**目标**: 在任何用户故事开始前必须完成的先决条件

**关键**: 在此阶段完成之前，无法开始任何用户故事

- [X] T005 [P] 创建src/docker/Dockerfile，基于Ubuntu 22.04
- [X] T006 [P] 创建src/docker/docker-compose.yml配置文件
- [X] T007 [P] 创建src/docker/entrypoint.sh启动脚本
- [X] T008 [P] 创建src/utils/logger.py日志工具
- [X] T009 [P] 创建src/cli/main.py主CLI入口

**检查点**: 基础设置完成 - 现在可以开始用户故事实现

---

## 阶段 3: 用户故事 1 - Docker环境搭建 (P1)

**目标**: 创建标准化的Docker环境，包含QLib、Jupyter Notebook和相关依赖

**验收测试**: 能够通过单一命令启动Docker容器，容器内包含QLib、Jupyter Notebook和所有必需的依赖

### 用户故事 1 的实现
- [X] T010 [P] US1 配置Dockerfile，安装QLib 0.8.9和相关依赖
- [X] T011 [P] US1 配置docker-compose.yml，映射端口和数据卷
- [X] T012 [P] US1 编写entrypoint.sh脚本，启动Jupyter Notebook
- [ ] T013 [P] US1 测试Docker容器启动，验证QLib和Jupyter Notebook可用

**检查点**: Docker环境搭建完成 - US1 已实现

---

## 阶段 4: 用户故事 2 - 自动数据更新 (P1)

**目标**: 实现每天19点45自动从GitHub下载最新数据并覆盖旧数据

**验收测试**: 系统能够每天19点45自动下载最新的qlib_bin.tar.gz文件，解压并覆盖指定目录下的数据

### 用户故事 2 的实现
- [X] T014 [P] US2 创建src/data/downloader.py，实现GitHub数据下载功能
- [X] T015 [P] US2 创建src/data/updater.py，实现数据更新和调度功能
- [X] T016 [P] US2 配置cronjob，每天19:45执行数据更新
- [X] T017 [P] US2 实现数据更新锁定机制，确保不影响Jupyter Notebook正常使用
- [ ] T018 [P] US2 测试数据下载和更新功能

**检查点**: 自动数据更新实现完成 - US2 已实现

---

## 阶段 5: 用户故事 3 - Alpha158因子计算 (P1)

**目标**: 自动计算QLib自带的Alpha158因子并保存为pickle文件

**验收测试**: 系统能够计算Alpha158因子并将结果保存为pickle文件到指定目录

### 用户故事 3 的实现
- [X] T019 [P] US3 创建src/factor/alpha158.py，实现Alpha158因子计算功能
- [X] T020 [P] US3 配置因子计算结果保存路径
- [ ] T021 [P] US3 实现并行计算优化
- [ ] T022 [P] US3 测试因子计算功能，验证结果正确性

**检查点**: Alpha158因子计算实现完成 - US3 已实现

---

## 阶段 6: 用户故事 4 - CSI300股票池回测Notebook (P2)

**目标**: 生成Jupyter Notebook文件，用于CSI300股票池回测

**验收测试**: Notebook能够正常运行，生成回测结果和因子分析报告

### 用户故事 4 的实现
- [X] T023 [P] US4 创建src/notebooks/csi300_backtest.ipynb模板
- [ ] T024 [P] US4 实现CSI300股票池选择功能
- [ ] T025 [P] US4 配置LGBModel模型参数
- [ ] T026 [P] US4 实现1日、5日、10日回报率标签生成
- [ ] T027 [P] US4 实现回测结果可视化和分析
- [ ] T028 [P] US4 测试Notebook运行，验证回测结果正确性

**检查点**: CSI300股票池回测Notebook实现完成 - US4 已实现

---

## 阶段 7: 用户故事 5 - 涨幅前300股票回测Notebook (P2)

**目标**: 生成Jupyter Notebook文件，用于过去5天涨幅最大的300只股票回测

**验收测试**: Notebook能够正常运行，生成回测结果和因子分析报告，且避免了未来函数

### 用户故事 5 的实现
- [X] T029 [P] US5 创建src/notebooks/top300_backtest.ipynb模板
- [X] T030 [P] US5 实现过去5天涨幅最大的300只股票选择功能
- [X] T031 [P] US5 确保股票选择避免未来函数
- [X] T032 [P] US5 配置LGBModel模型参数
- [X] T033 [P] US5 实现1日、5日、10日回报率标签生成
- [X] T034 [P] US5 实现回测结果可视化和分析
- [ ] T035 [P] US5 测试Notebook运行，验证回测结果正确性

**检查点**: 涨幅前300股票回测Notebook实现完成 - US5 已实现

---

## 阶段 8: 完善与横切关注点

**目标**: 跨多个用户故事的改进
- [ ] T036 [P] 更新docs/quickstart.md文档，添加完整的使用示例和故障排除指南
- [ ] T037 [P] 代码清理和重构
- [ ] T038 [P] 优化所有故事的性能
- [ ] T039 [P] 在tests/unit/ 中添加额外的单元测试(如需要)
- [ ] T040 [P] 执行quickstart.md验证，按照文档步骤执行所有命令并验证结果

---

## 依赖关系与执行顺序
### 阶段依赖关系

- **设置(阶段 1)**: 无依赖 - 可独立开始
- **基础(阶段 2)**: 依赖设置阶段完成
- **用户故事(阶段 3+)**: 
  依赖基础阶段完成
  可按照优先级顺序(P1 → P2)执行
  用户故事之间相对独立，可并行执行
- **完善(最终阶段)**: 依赖所有用户故事完成

### 用户故事依赖关系

- **US1**: 依赖基础阶段完成
- **US2**: 依赖基础阶段完成，与US1并行
- **US3**: 依赖基础阶段和US2完成
- **US4**: 依赖基础阶段和US3完成
- **US5**: 依赖基础阶段和US3完成，与US4并行

### 并行执行示例

```bash
# 并行执行设置阶段任务
python -m pytest -xvs tests/unit/test_downloader.py &
python -m pytest -xvs tests/unit/test_updater.py &
python -m pytest -xvs tests/unit/test_alpha158.py &
wait

# 并行执行用户故事 4 和 5
python -m pytest -xvs tests/integration/test_csi300_backtest.py &
python -m pytest -xvs tests/integration/test_top300_backtest.py &
wait
```

## 实现策略
### MVP(仅用户故事 1, 2, 3)

1. 完成设置(阶段 1)和基础(阶段 2)
2. 实现US1: Docker环境搭建
3. 实现US2: 自动数据更新
4. 实现US3: Alpha158因子计算
5. **停止并演示**: 验证Docker环境和因子计算功能

### 增量交付

1. 完成设置 + 基础 → 基础就绪
2. 添加US1 → 测试 → 部署(MVP!)
3. 添加US2 → 测试 → 部署
4. 添加US3 → 测试 → 部署
5. 添加US4 → 测试 → 部署
6. 添加US5 → 测试 → 部署
7. 每个故事在不破坏先前故事的情况下添加功能

### 并行团队策略

多开发人员时:

1. 团队一起完成设置 + 基础
2. 基础完成后:
   - 开发人员 A: US1 + US2
   - 开发人员 B: US3
   - 开发人员 C: US4 + US5
3. 故事完成后集成和测试

## 注意事项

- [P] 任务 = 不同文件, 无依赖关系
- [Story] 标签将任务映射到特定用户故事以实现可追溯性
- 每个用户故事应该可独立完成和可测试
- 在实现前确保测试失败
- 在每个任务或逻辑组合后提交
- 在任何检查点停止以独立验证故事
- 避免: 耦合任务、相同文件竞争、破坏独立验证的路径

## 最终检查

- [ ] 所有P1用户故事已实现和测试
- [ ] 所有P2用户故事已实现和测试
- [ ] 代码符合项目章程原则
- [ ] 文档已更新
- [ ] 系统能够正常运行

---

**任务总数**: 40个任务
**并行机会**: 多个任务可并行执行，特别是在不同阶段和用户故事之间
**MVP范围**: 包含3个P1用户故事，共16个任务
**完整范围**: 包含5个用户故事，共40个任务

**建议的提交消息**: `tasks: add implementation tasks for docker qlib factor backtest environment`