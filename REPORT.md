# Wheel Loop · Experiment notes

How quickly should a speed controller unwind after saturation?

## Experimental design

Draw free speed uniformly from 25 to 35 rad/s, time constant from 0.12 to 0.26 s and delay from 10 to 40 ms rounded to the nearest 10 ms. Sample at 100 Hz. Advance the first-order plant exactly under held inputs using target + (speed − target) exp(−dt/τ). Target equals free speed times delayed normalized drive minus a load offset. Measurement noise has standard deviation 0.12 rad/s.

Command 44 rad/s for the chosen duration, then 12 rad/s for four seconds. A load offset of 4 rad/s acts from 1.5 to 2.5 s after release. PI gains are 0.055 and 0.32. Clip the raw output to [−1, 1]. Plain always integrates. Clamp freezes integration only when it would drive saturation further. Slow and Fast add (clipped − raw)/T to the integrator derivative, with T of 0.30 and 0.05 s respectively.

Score the four seconds after release. IAE is the sum of absolute true speed errors times dt. Undershoot is the largest shortfall below 12 rad/s. Settling reports one sample after the last violation of ±0.6 rad/s including the load event, censored at 4 s. Variation sums absolute successive command changes.

## Results

Mean across seeds for **integrated absolute error (rad)**. Lower is better for this outcome.

| Saturation request (s) | Plain | Clamp | Slow | Fast |
|---|---:|---:|---:|---:|
| 0.25 | 7.9283 | 3.1836 | 3.7184 | 3.2667 |
| 0.5 | 12.7664 | 3.7202 | 4.5586 | 3.2923 |
| 1 | 19.9685 | 3.7886 | 4.6290 | 3.3909 |
| 2 | 33.3602 | 3.7796 | 4.5543 | 3.4079 |
| 4 | 54.9826 | 3.7700 | 4.5468 | 3.4060 |

With a 2 s hold, Fast minus Slow averaged −1.146 rad of IAE (95% interval −1.205 to −1.089). Fast won 253 out of 256 pairs. Its peak undershoot increased by 2.440 rad/s (interval 2.338 to 2.545). All 256 pairs moved in this direction. Seed 113 produces the largest absolute IAE difference.

Plain PI has just 0.23 rad/s mean undershoot at this setting. It spends time above the target while discharging its integrator, so this single metric rewards sluggish behavior. At a 0.25 s hold, Clamp slightly beats Fast on mean IAE (3.18 vs 3.27 rad). The preferred method depends on the overload duration and the cost of a speed dip.

## Uncertainty and replication

The unit of replication is one simulated case. Each condition uses seeds 0 through 255 and evaluates all four methods on the same realization. This gives 1,280 seed–condition combinations and 5,120 method evaluations. Seeds recur across conditions. Treat conditions as related, and avoid pooling the rows as independent observations.

The [summary](summary.csv) uses Plain as the reference. Within each condition, subtract reference values before resampling paired differences with replacement. Use 2,000 draws of the original sample size, random seed 2026 and the 2.5th and 97.5th percentiles of the simulated means. These are pointwise exploratory intervals. They do not correct for multiple comparisons or capture uncertainty about the simulator itself.

To check another pair or run on new seeds, use

```bash
python inspect_trial.py 2 --compare Fast Slow --metric iae
python study.py --first 10000 --runs 64 --out replication
python inspect_trial.py 2 --compare Fast Slow --metric iae --data replication/trials.csv
```

## Limits and next experiment

This normalized motor has no stiction, current loop or encoder quantization. The gains describe this simulation only. Next, vary the load arrival time independently of the release event and inspect censored runs.

## Background

[MathWorks, Anti-Windup Control](https://www.mathworks.com/help/simulink/slref/anti-windup-control-using-a-pid-controller.html) describes clamping and back-calculation for saturated actuators. The numbers above come from this repository's simulator. They are independent of the reference's examples.
