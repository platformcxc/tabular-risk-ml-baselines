# Tabular Risk ML Baselines

[![CI](https://github.com/platformcxc/tabular-risk-ml-baselines/actions/workflows/ci.yml/badge.svg)](https://github.com/platformcxc/tabular-risk-ml-baselines/actions/workflows/ci.yml)

一个无第三方运行时依赖的风控数据基线示例，使用完全合成的 CSV 数据演示字段质检、词表重合口径、规则基线、Bernoulli Naive Bayes 对照和分类指标报告。

> 数据、词表和字段均为人工构造，不包含真实用户、处罚记录、内部词表、业务规则或线上指标。

## 快速开始

```bash
python -m risk_baselines.cli \
  --data data/synthetic_records.csv \
  --terms lexicon/synthetic_terms.txt \
  --output examples/sample_report.md
```

运行测试：

```bash
python -m unittest discover -s tests -v
```

## 关键口径

词表命中备注只能说明文本重合，**不是模型召回率、线上拦截率或处罚准确率**。计算召回必须明确样本总体、金标、预测结果和时间窗口。

## 结构

- `data/`：合成样本
- `lexicon/`：合成词表
- `risk_baselines/`：质检、特征、模型和报告代码
- `sql/`：数仓质量检查 SQL 模板
- `examples/`：生成的示例报告
- `tests/`：单元测试

## 后续扩展

pandas/SQL 接入、LightGBM 与逻辑回归、阈值扫描、按语言/时间/来源分桶、PR 曲线和校准报告。
