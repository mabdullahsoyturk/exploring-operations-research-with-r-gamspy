"""SIRH model with vaccination and declining mobility, used by both chapter 15 models.

Stocks: susceptible S, infected I, in hospital H, recovered R, and mobility M, which moves towards M_min at rate
alpha and multiplies the infections. Difference equations of the Euler method with a step of 0.25 days, the
method and step of the script. Runs with different values of alpha are solved together.
"""

import gamspy as gp

DT = 0.25


class Sirh:
    def __init__(self, days, alphas):
        m = self.m = gp.Container()
        t = self.t = gp.Set(m, "t", records=[f"t{k}" for k in range(round(days / DT) + 1)], description="time steps")
        r = self.r = gp.Set(m, "r", records=[f"r{k}" for k in range(len(alphas))], description="runs")
        alpha = gp.Parameter(m, "alpha", domain=r, records=[(f"r{k}", a) for k, a in enumerate(alphas)])
        beta = gp.Parameter(m, "beta", records=1, description="contact rate")
        gamma = gp.Parameter(m, "gamma", records=0.25, description="rate of leaving the infected stock")
        hf = gp.Parameter(m, "hf", records=0.1, description="fraction of infected who go to hospital")
        d = gp.Parameter(m, "d", records=0.1, description="discharge rate")
        M_min = gp.Parameter(m, "M_min", records=0.3, description="lowest mobility")
        v = self.v = gp.Parameter(m, "v", description="vaccination rate")

        self.stocks = {name: gp.Variable(m, name, domain=[r, t]) for name in ("S", "I", "H", "Rec", "Mob")}
        S, I, H, R, M = self.stocks.values()  # noqa: E741
        infections = self.infections = gp.Variable(m, "infections", domain=[r, t], description="new infections per day")

        infect = gp.Equation(m, "infect", domain=[r, t])
        population = S[r, t] + I[r, t] + R[r, t] + H[r, t]
        infect[r, t] = infections[r, t] == beta * I[r, t] * S[r, t] / population * M[r, t]
        recovering = (1 - hf) * gamma * I[r, t]
        hospitalised = hf * gamma * I[r, t]
        discharged = d * H[r, t]
        vaccinated = v * S[r, t]
        flows = {
            S: -infections[r, t] - vaccinated,
            I: infections[r, t] - hospitalised - recovering,
            H: hospitalised - discharged,
            R: recovering + discharged + vaccinated,
            M: (M_min - M[r, t]) * alpha[r],
        }
        for stock, net_flow in flows.items():
            step = gp.Equation(m, f"step_{stock.name}", domain=[r, t])
            step[r, t].where[~t.last] = stock[r, t.lead(1)] == stock[r, t] + DT * net_flow
        self.model = gp.Model(m, "sirh", equations=m.getEquations(), problem="CNS")

    def run(self, vaccination):
        """Simulate all runs with the given vaccination rate; results are the levels of the variables."""
        self.v.setRecords(vaccination)
        start = dict(zip(self.stocks, (9999, 1, 0, 0, 1)))
        for name, stock in self.stocks.items():
            stock.l[self.r, self.t] = start[name]
            stock.fx[self.r, "t0"] = start[name]
        self.model.solve(solver="CONOPT")
        assert self.model.status in (gp.ModelStatus.Solved, gp.ModelStatus.SolvedUnique), self.model.status
