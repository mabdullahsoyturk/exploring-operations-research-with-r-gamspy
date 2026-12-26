"""Reddy Mikks product mix (Part III/13 Linear Programming/Chapter13.R)."""

import gamspy as gp


def solve():
    m = gp.Container()
    i = gp.Set(m, "i", records=["c1", "c2", "c3", "c4"], description="constraints")
    j = gp.Set(m, "j", records=["x1", "x2"], description="decision variables")
    z = gp.Parameter(m, "z", domain=j, records=[("x1", 3), ("x2", 2)], description="objective coefficients")
    cons = gp.Parameter(
        m,
        "cons",
        domain=[i, j],
        records=[
            ("c1", "x1", 1),
            ("c1", "x2", 2),
            ("c2", "x1", 2),
            ("c2", "x2", 1),
            ("c3", "x1", -1),
            ("c3", "x2", 1),
            ("c4", "x2", 1),
        ],
        description="constraint matrix",
    )
    rhs = gp.Parameter(m, "rhs", domain=i, records=[("c1", 6), ("c2", 8), ("c3", 1), ("c4", 2)])

    x = gp.Variable(m, "x", type="positive", domain=j)
    limit = gp.Equation(m, "limit", domain=i)
    limit[i] = gp.Sum(j, cons[i, j] * x[j]) <= rhs[i]

    mikks = gp.Model(m, "mikks", equations=[limit], problem="LP", sense="max", objective=gp.Sum(j, z[j] * x[j]))
    mikks.solve(solver="CPLEX")
    assert mikks.status == gp.ModelStatus.OptimalGlobal, mikks.status
    values = x.toDict()
    return {"objective": float(mikks.objective_value), "x": [values["x1"], values["x2"]]}


if __name__ == "__main__":
    print(solve())
