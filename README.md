# Exploring Operations Research with R in GAMSPy

GAMSPy translations of the optimisation and system dynamics models in the code repository of *Exploring Operations
Research with R* (Jim Duggan, 2024). Most of the book teaches R and data analysis; the repository contains one linear
program and one system of difference equations, which are translated here.

Translated from [JimDuggan/explore_or](https://github.com/JimDuggan/explore_or) at commit
`9c6a4f27f0f8c32a0b0805266e972c5e35fbeb20`. This is an independent adaptation, not affiliated with the author.

The system dynamics model (susceptible, infected, hospitalised, recovered, with vaccination and mobility) is written as
equations over an ordered set of time steps, linked with `lead`, and all steps are solved at once as a square system
(CNS). Method (Euler) and step (0.25 days) are those of the R script.

## Usage

```sh
uv sync
uv run python models/part_3/chapter_15_system_dynamics.py   # run one model
uv run pytest -n auto                                       # compare every model with its reference value
```

The solvers used (CPLEX, CONOPT) are bundled with GAMSPy. `chapter_15_policy_analysis` solves 50 systems of 90,000
equations, which takes about 45 seconds and needs a full or academic GAMSPy license.

## How the translations are checked

Each model defines `solve()`, which returns its results. The tests compare them with `oracle/expected.json`, which was
recorded by running the R scripts without their plots (R 4.5.2 with `lpSolve` and `deSolve`):

```sh
Rscript oracle/run_reference.R <checkout of JimDuggan/explore_or> [R library folder]
```

All values agree to a relative tolerance of 1e-6, including the peak hospital load of the 2500 runs.

## Models

| Model | Description | Translated from | Reference value |
|---|---|---|---|
| [part_3/chapter_13_linear_programming](models/part_3/chapter_13_linear_programming.py) | Reddy Mikks product mix (Part III/13 Linear Programming/Chapter13.R). | `Part III/13 Linear Programming/Chapter13.R` | executed |
| [part_3/chapter_15_policy_analysis](models/part_3/chapter_15_policy_analysis.py) | Peak hospital load for 2500 combinations of two policies (Part III/15 System Dynamics/Chapter15.R). | `Part III/15 System Dynamics/Chapter15.R` | executed |
| [part_3/chapter_15_system_dynamics](models/part_3/chapter_15_system_dynamics.py) | SIRH epidemic model, one run over 50 days (Part III/15 System Dynamics/Chapter15.R). | `Part III/15 System Dynamics/Chapter15.R` | executed |

## Not translated

- Part I (chapters 1-6) and Part II (chapters 7-11): R language, plots, data manipulation and Shiny apps.
- Chapter 12: exploratory data analysis.
- Chapter 14: agent based simulation of diffusion on a random network. It draws random numbers in every step and has
  no equation system.
- `Courses/OR Society`: chapters 13 and 15 are identical copies of the scripts in Part III; the other scripts are
  exercises on R and data analysis.
- `Courses/CT5102` and `Courses/Archive`: exercises on R and data analysis.
- The plots of chapter 15.

## License

MIT, as the original. The copyright notice of Jim Duggan is kept in [LICENSE](LICENSE). The models were rewritten for
GAMSPy.
