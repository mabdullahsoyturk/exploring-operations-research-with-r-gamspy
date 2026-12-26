"""SIRH epidemic model, one run over 50 days (Part III/15 System Dynamics/Chapter15.R).

run_scenario() of the script with its default parameters; the equations are in _sirh.py.
"""

from _sirh import DT, Sirh


def solve():
    model = Sirh(days=50, alphas=[0.5])
    model.run(vaccination=0.1)
    levels = {name: stock.toDense()[0] for name, stock in model.stocks.items()}
    names = {"S": "S", "I": "I", "H": "H", "Rec": "R", "Mob": "M"}
    return {
        "final": {names[name]: float(level[-1]) for name, level in levels.items()},
        "peak_infected": float(levels["I"].max()),
        "peak_hospital": float(levels["H"].max()),
        "total_infections": float(model.infections.toDense()[0][:-1].sum() * DT),
    }


if __name__ == "__main__":
    print(solve())
