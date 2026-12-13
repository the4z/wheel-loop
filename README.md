# Wheel Loop

**How quickly should a speed controller unwind after saturation?**

After a 2 s overload, fast back-calculation reduced mean integrated absolute error from **33.36 to 3.41 rad** versus plain PI. Slow back-calculation kept peak undershoot smaller than the fast version on every paired motor.

![Integrated absolute error (rad) across saturation request (s) conditions](results.svg)

[Study design and limitations](REPORT.md) · [Raw trials](trials.csv) · [Paired intervals](summary.csv) · [Portfolio](https://github.com/the4z)

## Reproduce the experiment

Use a fresh Python 3.13 environment. From this directory run

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python study.py
python inspect_trial.py 2 --compare Fast Slow
python inspect_trial.py 2 --seed 113
```

The study writes fresh CSV files under `results/`. Compare them with the root snapshots. Add `--data results/trials.csv` to the comparison command to analyze the new run. For a quick smoke test use `python study.py --runs 4 --out smoke`.

Open [explore.html](explore.html) **locally after downloading** to switch metrics, compare means and medians, and inspect a selected condition. It embeds the published summary and works offline. The final command writes `trace.csv`. Time, setpoint, pre-update speed, clipped and raw commands, updated integral, delayed drive and load are exported at every sample.

## Read the experiment

- [Core model](control.py) implements the scenario and all four methods.
- [Runner](study.py) pairs trials by seed and computes bootstrap intervals.
- [Trace and pair comparison](inspect_trial.py) lets you inspect a single case or change the reference method.
- [Model tests](test_control.py) and [study tests](test_study.py) cover numerical behavior and reproducibility.

## Tóm tắt tiếng Việt

Sau khi yêu cầu tốc độ vượt giới hạn trong 2 giây, cơ chế hồi tiếp nhanh giảm tích phân sai số tuyệt đối nhưng làm tốc độ tụt sâu hơn dưới mục tiêu. Hai chỉ tiêu dẫn đến hai lựa chọn khác nhau.

This is an AI-assisted computational study with synthetic data. No hardware measurements or peer review are claimed.
