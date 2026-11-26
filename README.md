# AWDAC-Organon-DAE

从本目录运行，外围层需要 Python 3.11+，仅使用标准库。配置使用 YAML 的 JSON 子集。

```powershell
python -B -m scripts.run_awdac
python -B -m scripts.run_ablation
python -B -m scripts.run_original --inspect-run <task/run>
python -B -m unittest discover -s tests -v
```

Mock 以两次候选分配验证数据流，基线免费。Mock 分数模拟算法工作量，不能用于估计真实收益。ACU 针对 Python AST，非 Python / 解析失败记录未知。编译、运行、正确性诊断只消费正式评价已经提供的状态，缺失时标记未知。缓存默认为 Mock 使用，仅复用完整条件匹配且确定的成功证据。缓存不改变候选分配、计费、评价或存活决策。

## 实验与运行产物

`experiments/` 中有五份可执行配置。使用同一个确定性 Mock 后端，每个配置计两次候选分配。

| 配置 | 行为 |
| --- | --- |
| `baseline` | 仅运行 Mock 后端 |
| `acu` | 启用 ACU，关闭 HDPE |
| `hdpe` | 启用 HDPE，关闭 ACU |
| `awdac` | 同时启用 ACU 和 HDPE |
| `ablation` | 运行上述四组并写入汇总 |

```text
python -B -m scripts.run_ablation --profile baseline
python -B -m scripts.run_ablation --profile ablation
python -B -m scripts.compare_results runtime/reports/baseline.json runtime/reports/awdac.json
```

`runtime/` 跟踪各目录的用途说明。执行后会在其中生成 Seed 证据、能力画像、运行摘要、报告和按配置隔离的 SQLite 数据库。报告与 JSON 摘要每次运行更新，数据库保留历史。实时 DSH 和历史回放使用独立的数据库。使用 `--runtime` 可指定另一处实验输出目录。

## 真实 Organon 接口映射

- `Organon_original/` 是原版源码快照，用于审阅和完整性检查。按其 README 在独立的可写环境配置 Linux、DSH、Node、pnpm、模型和任务，原版主循环及配置留在快照内。
- 只读适配 `inspect_run` 读取 `population.jsonl`、`evals/<id>.json` 和 `budget.json`，按 `candidates/cNNNNNN` 计算候选分配，排除免费基线。应在原版运行暂停或结束后读取一致快照。
- `providers/evaluate.js` 的整体 fitness 可以从原版产物读取。各任务的正式 Seed ID、逐项得分、可行性、编译与运行状态须由任务自己的评价结果映射。缺字段时保留未知状态，不以整体 fitness 反造逐 Seed 证据。

## DSH 原版桥接

在已经能启动原版 Evolve Mode 的 DSH Host 组合中，添加下面这条插件记录。将路径换成本工程中桥接文件的路径，保留原版 Evolve 插件与预设。

```yaml
- id: awdac-dae
  name: /path/to/AWDAC-Organon-DAE/awdac/integration/dsh_bridge.mjs
```

插件用 Python 3.11+ 处理本地证据。如 DSH 进程的 PATH 中没有正确的 Python，在启动 DSH 时设置 `AWDAC_PYTHON` 为解释器路径。Agent 可在已有 Session 中按需调用 `awdac_context`。Worker 的默认调用附带可选证据，Worker 可以在同一次回复中提交自主方向、反驳和修改意图。活动的 DSH provider 仍执行候选生成、评价与存活。

从项目根目录运行：

```text
node tests/native_bridge_smoke.mjs
python -B -m scripts.run_original --replay-run /path/to/task/run
python -B -m scripts.run_original --agent-context /path/to/task
```

桥接测试运行原版 Kernel Builder 主循环、候选分配和真实评价器，使用固定回复模拟 DSH 模型 Worker。AHC015 回放只读既有的候选、评价和种群文件，回放报告的预算是最终快照。当前正式产物只包含汇总分与判题状态，逐 Seed 对比为空。

本机 DSH CLI 启动时缺少 `@deepseek-ai/dsh-app-boot`。WSL 调用返回访问拒绝，Docker Linux 引擎未运行，当前环境无法解析 npm Registry。真实 DSH Host 加载与模型 Session 尚未验证。
