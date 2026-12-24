# Can adaptive camber pay for itself in cruise?

**[Python source](src/morphing/) · [All eight notebooks](notebooks/) · [Code by topic](#where-to-find-the-python-code) · [Run the analysis](#run-the-analysis)**

**[Read the 53-page report](Report.pdf)** · [Design example, pp. 26–27](Report.pdf#page=26) · [Assumptions](assumptions.csv) · [Figure sources](figure-manifest.csv) · [Equation register](sources/equation-register.md)

I’m [Julian Nthoyiwa](https://github.com/saintjulian123). I recently graduated with a BEng in Mechanical Engineering, and I’m new to aerospace. This project started with a question I couldn’t quite leave alone. As an aircraft burns fuel and gets lighter, would it help to change the curvature of its wings?

I picked the Cessna 172P as a case study. I modelled a flexible section along the back of each wing and asked what it would take to move it, hold it in place and carry the equipment around.

The tricky part was choosing a fair comparison. If changing the wing’s curvature (its *camber*) helps, how much of that improvement could I get by simply building a better fixed shape? I gave the fixed wing its best chance by choosing **one optimised shape for each series of cruise conditions**. Only the extra saving from adjusting that shape in flight could justify the mechanism.

## What I found

For the cases I modelled, I’d choose the fixed wing. When only aircraft mass changed, adjustment saved at most **1.97 W**. With the lightweight design’s estimated surface drag and electrical consumption, even the best case fell **1.48 W short** before accounting for the weight of the mechanism or errors in the shape it achieved.

## What would it take to break even?

![At AP1 the available power saving falls below the required saving at the proposed installation mass.](fig06.svg)

In a separate comparison where loading and cruise conditions varied together, the closest case was the lightweight design (C1) at operating point AP1. The model estimated that each additional kilogram would require 11.70 W of extra cruise power. That estimate came from a different installation, so the crossing is conditional.

| AP1 power balance | Equivalent useful power |
|---|---:|
| Saving after allowing for wing flexibility | +12.71 W |
| Additional surface drag | −3.55 W |
| Electrical demand | −0.69 W |
| Carrying 0.80 kg of equipment | −9.36 W |
| **Net balance** | **−0.88 W** |

In my model, the design covered **93.5%** of its estimated penalties. With everything else held constant, it would reach break-even at **0.7244 kg**, about 76 g below the proposed mass. A 1 W shift in the predicted difference could reverse the result. That sensitivity example is not a measured uncertainty bound.

[See the inverse design map](fig09.svg) · [Inspect the mass limits](data/inverse_limits.csv) · [Explore the power balances](data/ratios.csv)

## Where the opportunity changes

![Gross opportunity and remaining allowance across fourteen cruise conditions at fixed loading.](fig10.svg)

At fixed loading, four of fourteen cruise conditions retained a positive margin after the C1 surface and electrical charges. The largest was **3.41 W** at 10,000 ft and the 2,300 rpm handbook reference. That margin still has to cover equipment mass and shape errors. In the mixed comparison, all twelve primary C1–C3 estimates that met the loading constraints showed a deficit.

These comparisons use different fixed shapes. The [operating-point records](data/opportunity.csv) identify each group. In the [staged results](data/stages.csv), keep the comparison basis, support and feasibility flags with the values. Missing results are not zero.

## Where to find the Python code

| What I modelled | Open the code |
|---|---|
| Inputs, cruise conditions and coordinate systems | [inputs.py](src/morphing/inputs.py) · [cruise.py](src/morphing/cruise.py) · [frames.py](src/morphing/frames.py) |
| Aircraft mass and centre of gravity | [loading.py](src/morphing/loading.py) · [loadcases.py](src/morphing/loadcases.py) · [loadfigures.py](src/morphing/loadfigures.py) |
| Wing geometry and reference dimensions | [geometry.py](src/morphing/geometry.py) |
| Aerodynamics, trim and beam mechanics | [01–04 notebook cells](#follow-the-calculations) · [shared calculations](tasks/NB901/candidate/integrated/interfaces.py) |
| Fixed versus adaptive camber | [grid search](tasks/NB011/candidate/grid.py) · [installed comparison](tasks/NB011/candidate/installed.py) · [pressure checks](tasks/NB011/candidate/pressure05.py) |
| System penalties and break-even | [model.py](tasks/NB012/candidate/model.py) · [physics.py](tasks/NB012/candidate/extension/physics.py) · [design maps](tasks/NB012/candidate/extension/maps.py) |
| Report figures | [figures.py](figures.py) |

## Follow the calculations

- [00 Aircraft Requirements and Operating Conditions](notebooks/Recovered_00_Aircraft_Requirements_and_Operating_Conditions.ipynb)
- [01 aircraft geometry and baseline aerodynamics](notebooks/01_aircraft_geometry_and_baseline_aerodynamics.ipynb)
- [02 Trailing Edge Morphing](notebooks/02_Trailing_Edge_Morphing.ipynb)
- [03 Trim and Longitudinal Stability](notebooks/03_Trim_and_Longitudinal_Stability.ipynb)
- [04 Structural Mechanics](notebooks/04_Structural_Mechanics.ipynb)
- [05 Camber Comparison](notebooks/05_Camber_Comparison.ipynb)
- [06 Mechanical Break Even](notebooks/06_Mechanical_Break_Even.ipynb)
- [06 extension](notebooks/06_extension.ipynb)

The [Python modules](src/morphing/) cover inputs, frames, geometry and loading. The [notebook helpers and numerical inputs](tasks/) cover the later comparisons. The notebooks replay the analysis from saved solver tables. This includes the trim and pressure records used in the calculations. It does not regenerate the original aerodynamic solver campaigns.

### Run the analysis

For a clean replay on Windows with Python 3.13, run these commands from the repository root. The [runner](replay.py) uses a fresh kernel for each notebook and writes results to replay-output/notebooks/. Move that output folder before repeating the run.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-notebooks.txt
.\.venv\Scripts\python.exe replay.py
```

## How the model works

I started with the aircraft’s mass, centre of gravity, airspeed and atmospheric conditions. At each cruise point I compared wing shapes at the same speed and altitude. I also accounted for the elevator adjustment needed to keep the aircraft in balance, since that can change the drag.

### From a wing shape to an actuator load

Two trailing edges can move the same distance at the tip and take very different amounts of work to bend. I compared a cubic curve, a beam bent by a force at its tip, and a fourth-degree curve (a quartic).

![Three deformation shapes and the displacement used to calculate work](fig02.svg)

For the main study, bending began 70% of the way from the leading edge to the trailing edge. Along the flexible part, I described the motion with $\phi(s)=2s^3-s^4$, where $s$ runs from zero at the start of the bend to one at the trailing edge. The quartic joins the fixed section smoothly, with no sudden change in curvature. In the simple beam model, it also gives zero bending moment at the trailing edge.

I then fitted the airfoil coordinates using Kulfan’s **class–shape transformation (CST)**. This describes the upper and lower surfaces with a compact set of coefficients for the NeuralFoil calculations. The quartic sets the motion. CST describes the resulting cross-section. The section fit remains a source of uncertainty.

**Virtual work connected the aerodynamics to the mechanics.** Imagine nudging the wing through a tiny additional change in camber. Each patch of skin moves a different distance and direction. Weighting the pressure force on each patch by that movement tells me how much the air helps or resists the change. I compared that work with the increase in elastic strain energy stored in the bent structure. At equilibrium the actuator accounts for the difference.

That calculation gives the effort needed at a particular shape. To estimate energy per adjustment, I also needed the work along the movement path and the losses in the drive. How often the wing moves and how much electricity it draws between adjustments then determine the average power demand. The [report](Report.pdf#page=15) shows the beam checks and explains where I used engineering estimates.

### How much aerodynamic improvement would make the mechanism worthwhile?

I wanted a way to set a design target before choosing a mechanism. If I know how much it weighs, how much electricity it draws and how it affects the wing surface, what percentage of cruise power must the new shape save?

I used the **required aerodynamic improvement fraction** $\epsilon_{\mathrm{req}}$. Under the report’s quadratic drag model, at a given speed and altitude,

$$
\epsilon_{\mathrm{req}} = K^{*}\mu + \lambda\mu^2 + \Phi
$$

- $\mu = \Delta m/m$ is the net added mass of structure, drives and equipment divided by the starting aircraft mass. Count replaced parts as a credit only where justified.
- $K^{*}$ describes how sensitive cruise power is to a small fractional mass increase, normalised by the optimised fixed wing’s useful power $P_F$.
- $\lambda$ accounts for the curvature of the power-versus-mass relationship. For a centred parabolic drag polar, $K^{*}=2\lambda$.
- $\Phi$ is the sum of the remaining penalties divided by $P_F$. It includes extra surface drag, electrical demand converted to equivalent useful power, and any mechanical or tracking losses still unaccounted for. Count each loss once.

Multiply the result by 100 to get the **percentage reduction in useful cruise power needed to break even**. At matched speed, that is also the required percentage reduction in drag. A net saving requires a larger improvement.

![Required aerodynamic improvement versus net mass fraction for illustrative drag models](fig08.svg)

**What that meant for the Cessna.** At AP1, the fixed wing required about 48,396 W. The lightweight installation needed a saving of 13.60 W (**0.0281%**). The model predicted 12.71 W (**0.0263%**). The difference was less than a watt, small enough for uncertainty to matter.

For that example I used the numerical mass penalty of 11.70 W/kg in place of the two analytical mass terms. The [design guide on page 27](Report.pdf#page=27) explains both approaches and how to work backwards from an expected saving to the maximum added mass. For another aircraft, the designer would need its own trimmed power, mass sensitivity and installation penalties at each operating point.

## What I’d want to measure next

The closest result came down to less than a watt. I’d want to weigh the assemblies, measure the wing shape under load and compare drag at the same speed and lift. I’d also want to measure how much electricity the drives use while moving and while holding a setting. Those measurements could change the answer.

If you work on aerodynamics or compliant mechanisms, I’d welcome feedback on where my assumptions are weakest, particularly the drag from the surface finish and the power penalty I assigned to each kilogram.

## Rebuild the report and figures

This repository reproduces the manuscript and 14 Python-generated figures from frozen numerical exports. The full aircraft simulation workspace and upstream notebooks are outside this release. The checked-in PDF can be read without installing anything.

Use Python 3.13. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py --figures
```

On macOS or Linux use `.venv/bin/python` after creating the environment. Run `build.py` without `--figures` to compile [main.typ](main.typ) using the supplied SVGs. The build replaces the PDF and, with the flag, the figures and manifest. Font availability, including Libertinus Serif, can affect pagination.

## Reading the supporting records

- [Figure manifest](figure-manifest.csv) and [plotting code](figures.py) identify the data behind each illustration. For archival paths beginning with `tasks/`, look for the CSV filename under [data](data/).
- [Traceability](traceability.csv) and [equation register](sources/equation-register.md) connect the text to the original investigation. Some record identifiers refer to the larger research archive.
- Appendix B, p. 48 documents an S61 discrepancy. The controlled series uses 107 kt (55.04556 m/s). The historical register lists 55.0478 m/s. The archived values are preserved.
- The implementation checks document numerical consistency. Independent review and physical validation remain outstanding.

**Report** · *Aerodynamic–Structural Break-Even Analysis of Adaptive Trailing-Edge Camber: A Computational Investigation of the Cessna 172P* · 24 December 2026.


## Licence and citation

I’ve released my original code and accompanying documentation under the [MIT License](LICENSE). Third-party works cited in the report remain subject to their own terms. If you use this study, I’d appreciate a [citation](CITATION.cff).
