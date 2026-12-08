---
license: apache-2.0
task_categories:
- text-generation
- question-answering
- summarization
language:
- en
tags:
- llm-routing
- agent-routing
- benchmark
- swe-bench
- function-calling
- rag
- summarization
pretty_name: TwinRouterBench Static
size_categories:
- n<1K
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train.parquet
---

# TwinRouterBench Static

This dataset contains the static track for **TwinRouterBench: Fast Static and Live Dynamic Evaluation for Realistic Agentic LLM Routing**.

Paper: [arXiv:2605.18859](https://arxiv.org/abs/2605.18859)

## Contents

- `data/train.parquet`: Hugging Face viewer-friendly table with 970 rows. Nested fields such as `messages` and optional tool/function schemas are stored as JSON strings so all benchmark sources share a stable schema.
- `question_bank.jsonl`: the original static question bank exported by TwinRouterBench.
- `manifest.json`: source counts, schema metadata, and target field description. This file is repository metadata, not a dataset split.

Each row contains the router-visible conversation prefix and tier supervision fields:

- `target_tier`
- `target_tier_id`

The records intentionally do not expose concrete model IDs as targets.

## Loading

```python
from datasets import load_dataset
import json

ds = load_dataset("Amorph/TwinRouterBench", split="train")
row = ds[0]
messages = json.loads(row["messages"])
print(row["id"], row["target_tier"], messages[0])
```

For exact raw records, download `question_bank.jsonl` directly from the repository.

## Citation

```bibtex
@misc{yang2026twinrouterbench,
  title={TwinRouterBench: Fast Static and Live Dynamic Evaluation for Realistic Agentic LLM Routing},
  author={Pei Yang and Wanyi Chen and Tongyun Yang and Pengbin Feng and Jiarong Xing and Wentao Guo and Yuhang Yao and Yuhang Han and Hanchen Li and Xu Wang and Zeyu Wang and Jie Xiao and Anjie Yang and Liang Tian and Lynn Ai and Eric Yang and Tianyu Shi},
  year={2026},
  eprint={2605.18859},
  archivePrefix={arXiv},
  primaryClass={cs.LG},
  url={https://arxiv.org/abs/2605.18859}
}
```

## License

Apache-2.0.
