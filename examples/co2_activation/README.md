# CO₂ activation of bamboo char

[Training rows](train.csv) · [Withheld rows](held_out.csv) · [Planner settings](config.yaml) · [中文说明](#中文说明)

**How much char is lost as the accessible area changes?** The same precursor treatment and 120 min activation give a useful comparison. At 900 °C the paper reports 907 m²/g and 46.2% burn-off. At 950 °C it reports 884 m²/g and 58.9% burn-off. The hotter run consumed a larger fraction of the char and returned a slightly lower area per gram of product. Replicate uncertainty is unavailable here.

## Source and basis

Krittamet Phothong, Chaiyot Tangsathitkulchai and Panuwat Lawtae, [The Analysis of Pore Development and Formation of Surface Functional Groups in Bamboo-Based Activated Carbon during CO₂ Activation](https://doi.org/10.3390/molecules26185641), *Molecules* 26 (2021), 5641. [Open article](https://pmc.ncbi.nlm.nih.gov/articles/PMC8469776/). © 2021 the authors. The selected values and their adaptation here are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

We transcribed only BET area and char burn-off with their run labels from **Appendix A, Table A1, C400-90 block, runs 1–3, 5–7 and 9–11**. We separated temperature and time from the product codes and chose the split for this exercise. Use `source_doi` + `table_run` as the key. The same product code can occur under different precursor treatments.

| Source | Conditions for these rows |
| --- | --- |
| §3.1 and §3.3 | Bamboo, mean particle size 2.03 mm, dried at 110 °C for 24 h. Char preparation at 400 °C for 90 min under N₂ (C400-90). |
| §3.4, Eq. 20 | 25 g char in a vertical quartz reactor. Ramp at 10 °C/min in N₂, switch to CO₂ for the indicated hold, cool under N₂. Each gas was reported at 100 cm³/min. The reference state is unspecified, so `co2_flow_sccm` stays unfilled. Burn-off is 100 × (char mass − product mass) / char mass. |
| §3.5 | N₂ adsorption at −196 °C after 12 h vacuum degassing at 300 °C below 10 µmHg. BET fit over P/P₀ = 0.05–0.25. `bet_m2_g` is per gram of activated carbon. |

The CSVs contain **reported experimental summaries**. The fraction retained after activation is derived as 100% minus burn-off. It excludes the earlier carbonization loss. These rows supply neither raw isotherms for refitting nor Pt deposition or electrode results. Keep them separate from the synthetic support example and from other papers.

## Replay a process decision

Place this repository beside the [Bayesian planner](https://github.com/ANDYPENG09/bayesian-optimization-electrocatalyst), install its requirements, and run from the **planner** root.

```bash
case_dir=../ai4ms-porous-carbon-engineering/examples/co2_activation
python scripts/bo_pipeline.py --data "$case_dir/train.csv" --config "$case_dir/config.yaml" --batch 1 --seed 0 --out carbon.json --no-trace
```

The question is which condition to check next if we seek a larger BET area with **at most 50% char burn-off**. That limit is an illustrative design choice. Six rows train the area and burn-off models. Temperature and time are categorical so the planner considers only the three remaining combinations on the original grid. It does not interpolate between temperatures. The default feasibility threshold is 0.8.

1. Read `next_experiment`, `predicted_mean` (numerically m²/g with this single unit-scale objective) and `constraints[0]` (burn-off in percent). The feasibility probability is a forecast.
2. Look up the temperature and time in `held_out.csv`. In a seed-0 run the planner chose 850 °C for 60 min. Table A1 run 1 reports 584 m²/g and 32.9% burn-off. Run 10, also withheld, met the illustrative limit with a larger area. This replay missed it.
3. Before considering scale-up, repeat matched runs with independent char preparations. Record actual temperature profiles, flow reference conditions and recovered dry masses. Check batch variation and the raw isotherms before setting a process window.

## 中文说明

这组竹炭活化实验取自论文附表 A1 的 C400-90 组，按 DOI 和表中序号识别。烧失率以活化前的炭重为基准，不包含炭化阶段的损失。文献未说明气体流量的参比状态，保留原单位 cm³/min。BET 数据为论文报告值，未复算原始等温线。

回放把烧失率上限暂设为 50%，用六行数据训练，在三组留出条件中选一组。固定种子的一次运行选中 850 °C、60 分钟。第 1 组虽满足限制，第 10 组在同一限制下的比表面积更高。这个结果适合检查模型判断，放大前还需独立批次和实际温度、流量、干重记录。
