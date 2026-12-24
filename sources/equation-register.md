# Equation register

[Report and Appendix A](../Report.pdf) · [Supporting computational records](../Report.pdf#page=35) · [Selected exports](../data/)

NBnnn/ expands to tasks/NBnnn/candidate/ and X/ to tasks/NB012/candidate/extension/. Equation references in the source column denote algebraic derivation within this study. A data locator identifies the application, not a claim that all theoretical branches were evaluated. The four design boxes repeat E4, E7, E9 and E10.

|ID|Relationship|Meaning|Origin|Notebook|Implementation or evidence|Applicability|Section|
|---|---|---|---|---|---|---|---|
|E1|G = PF − PA|Increment available to fund adaptation|P5|05|NB011/comparisons.csv|Matched comparator and trim|3.1|
|M1|q = ρV²/2, Re, Ma, CL|Flight regime|1 P0|00|src/morphing/cruise.py|Dry air, level flight|3.1|
|M2|x′ = (mx+ΔJ)/(m+d)|Mass and CG update|P0|00/06|src/morphing/loading.py, NB012/signed.csv|Consistent datum and manifest|3.1|
|M3|Δz = −cηWφ|Imposed displacement|P2|02|NB008/core.py shape, NB901/analytic_family.py analytic|Symmetric C70|3.2|
|M4|L, D, My, Cp normalization|Pressure and loads|2 3 P1 P2|01/02|NB007/baseline.py, NB008/loads.py|Local versus reference q|3.2|
|M5|L = mg, My = 0, T = D|Trim closure|P3 P4|03/04|NB009/air.py solve, NB901/bridge04.py trim04|Horizontal thrust at CG|3.3|
|M6|SM = −cr Cmα/(MAC CLα)|Restoring slope|4 P3|03|NB901/authority.py|Locked controls, nonzero lift slope|3.3|
|M7|U = ∫EI w″²/2|Spine energy|5 P4|04|NB010/model.py beam|Small slopes, slender beam|3.4|
|M8|Qel = Kη(η−η₀)|Two-wing stiffness|P4|04|NB901/integrated/nb4.py M02|Prescribed shape, uncoupled skin|3.4|
|M9|Qair = ∫ traction · rη|Pressure virtual work|5 P2 P4|02/04|NB008/loads.py, NB901/pressure901.py|Frozen pressure variation|3.4|
|M10|Qel = Qair + Qact|Finite-drive equilibrium|P4|04/05|NB901/integrated/nb4.py M07, NB011/inverse.csv|Supported pressure and twist|3.4|
|M11|F dx, ∫Q dη|Travel and movement work|P4 P6|04/06|NB010/structure.py, NB012/transmission.csv|Equal sharing, ideal transmission|3.4|
|M12|min max regret|Common-position design|P5|05|NB011/grid.py scores|Complete compatible state set|4.2|
|E2|P = qVSa + j₁ugV + Pi|Lift-dependent power|6 7 P6|06 B15|X/physics.py polar_power|Frozen quadratic polar|6.1|
|E3|Md = Pi(2μ+μ²)+j₁dgV|Finite mass cost|E2 P6|06 B15|X/physics.py mass_increment|Adaptive coefficients|6.1|
|E4|K* = 2λ + κ|Fixed normalization and own elasticity|E3 P6|06 B16|X/mass.csv, X/synthetic.csv|Positive matched powers|6.1|
|E5|N = ΔP/d, Ksec|Matched finite sensitivities|P5 P6|05/06 B16|X/physics.py secant_compare|2.65 kg at 2 m, sampled basis|6.1|
|E6|Φ = non-mass costs/PF|Common useful-power basis|P6|06 B17|X/physics.py charges|Incremental efficiencies, unique costs|6.2|
|E7|εreq = λμ² + K*μ + Φ|Forward threshold|E3 E4 E6|06 B17|X/boundaries.csv|Frozen shape and costs|6.2|
|E8|B = G − C|Signed benefit|P6|06 B17–20|X/physics.py balance|Consistent endpoints|6.2|
|M13|Bus, surface and dwell caps|Residual resource budgets|E6 E8 P6|06|NB012/signed.csv|One variable at a time|6.2|
|E9|Quadratic upper root|Allowable net mass|E7 E8 P6|06 B18|X/physics.py inverse_cap|Increasing branch, see A17|6.3|
|M14|8.473311/N|AP1 C1 crossing|P6|06 B18–21|X/inverse_limits.csv, X/ratios.csv|Borrowed slope, conditional|6.4|
|E10|R = G/C|Repayment test|E8 P6|06 B21|X/physics.py safe_ratio|Complete positive denominator|7.3|
|E11|inf B, sup B|Paired sign bounds|P6|06 B21|X/paired_stress.csv|Joint scenarios only|7.3|
|A1|ISA and viscosity|State reconstruction|1 P0 P7|00|src/morphing/cruise.py|Troposphere|A1|
|A2|Mass and moment depletion|Loading limits|P0|00/06|src/morphing/loadcases.py, NB012/operations.csv|Known fuel station|A1|
|A3|Chord, twist, leading edge|G3-214 model|P1|01|NB007/baseline.py stations|Nominal geometry|A2|
|A4|∫c²/∫c|Physical MAC|P1|01|src/morphing/geometry.py panels|Projected linear panels|A2|
|A5|Mean line and normal offset|NACA section generator|P1 P2|01/02|NB007/sections.py profile, NB008/core.py shape|Finite trailing edge|A3|
|A6|Mode polynomial constraints|Candidate shape family|P2 P4|02/04|NB008/core.py poly|Prescribed boundary conditions|A3|
|A7|Quintic ramp and curvature|Blend and regularity|P2|02|NB008/core.py W, geometry02.py check|Local material coordinates|A3|
|A8|ρVΓ = qc cl|Strip closure|2 P1|01–03|NB007/baseline.py, NB009/air.py direct|Solver foundation|A4|
|A9|Σ Cp n · Δr|Pressure work quadrature|P2 P4|02/04|NB008/loads.py, NB901/integrated/nb4.py|Symmetric strips|A4|
|A10|Secant Jacobian update|Loaded retrim|P4|04|NB901/bridge04.py trim04|Independent residual checks|A5|
|A11|Longitudinal first variation|Rigid modes|4 P3|03|NB009/modes.py matrix, NB901/rate901.py|Frozen trim, linear perturbations|A5|
|A12|EI w″ and derivatives|Beam resultants and stress|5 P4|04|NB010/structure.py fixtures|Small strain|A6|
|A13|Weighted strain squares|Skin energy screen|P4|04|NB010/structure.py skin|No preload or coupling|A6|
|A14|Support compatibility and torsion|Whole-wing proxy|P4 P7|04|NB010/couple.py wing_response|Assumed arm and rigidity|A6|
|A15|Incremental propeller slope|Shaft conversion|P6|06|06 handover §4, X/physics.py charges|Analytical origin, scenario slopes only|A7|
|A16|Endpoint cancellation|Charge partition|P5 P6|05/06|NB011/installed.csv, NB012/signed.csv|Same endpoints|A8|
|A17|Root interval|Nonmonotone inverse|P6|06 B18|X/physics.py inverse_cap|Convex quadratic|A9|
|A18|Variance identity and sign test|Resolution requirement|P6|06 B21|X/paired_stress.csv|Statistical identity explanatory only|A9|

