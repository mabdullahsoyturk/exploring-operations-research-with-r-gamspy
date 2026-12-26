"""Peak hospital load for 2500 combinations of two policies (Part III/15 System Dynamics/Chapter15.R).

The rate at which mobility declines (alpha, 0 to 0.2) and the vaccination rate (v, 0 to 0.05) take 50 values
each. For each vaccination rate the 50 runs over 75 days are one equation system (see _sirh.py). The script
summarises the runs by the peak of the hospital stock, and by mean and 5% and 95% quantiles for each time.
"""

import numpy as np
from _sirh import DT, Sirh

DAYS = [10, 25, 50, 75]


def solve():
    alphas = np.linspace(0, 0.2, 50)
    vaccination_rates = np.linspace(0, 0.05, 50)
    model = Sirh(days=75, alphas=alphas)
    hospital = []
    for v in vaccination_rates:
        model.run(vaccination=v)
        hospital.append(model.stocks["H"].toDense())
    hospital = np.array(hospital)  # vaccination rate, alpha, time

    peaks = hospital.max(axis=2)
    at_days = hospital.reshape(2500, -1)[:, [round(day / DT) for day in DAYS]]
    return {
        "objective": float(peaks.max()),
        "peak_hospital": peaks.tolist(),
        "mean_hospital": at_days.mean(axis=0).tolist(),
        "q05_hospital": np.quantile(at_days, 0.05, axis=0).tolist(),
        "q95_hospital": np.quantile(at_days, 0.95, axis=0).tolist(),
    }


if __name__ == "__main__":
    result = solve()
    print({key: value for key, value in result.items() if key != "peak_hospital"})
