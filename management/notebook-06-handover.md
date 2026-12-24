# Notebook 06 coordinator handover | Cessna 172P adaptive camber



## 1. Recommendation and coordinator brief







## 2. Principal investigator approval



| ID | Approved decision |
|---|---|
| 06-A | Use one optimized fixed-camber aircraft as the principal comparator. Preserve matched comparison bases. |
| 06-B | Use incremental propulsive efficiency 0.75 with 0.60–0.90 sensitivity. |
| 06-C | Use incremental engine-to-bus efficiency 0.55 with 0.40–0.70 sensitivity. |
| 06-D | Use two mechanically retained P16-class drives as the reference concept, conditional on demonstrated retention. |
| 06-E | Use 0.80, 1.60 and 3.00 kg differential equipment budgets. |
| 06-F | Retain 2.65 kg at 2 m as the existing benchmark. |
| 06-G | Retain zero-net-mass biased operation as an inverse feasibility bound. |
| 06-H | Use 0.02, 0.10 and 1.00 aircraft drag counts as construction sensitivities. |
| 06-I | Use 1 W continuous bus electronics and 10 J per paired movement as reference inputs. |
| 06-J | Preserve D019 operational fuel reconstructions. |
| 06-K | Use deterministic uncertainty envelopes until statistical evidence exists. |
| 06-L | Use 0% for physical break-even and 1%, 2%, 3%, 5% for decision sensitivities. |
| 06-M | Preserve unresolved AP5 inverse equilibrium and supplementary AP6. Both remain overweight for positive added mass at unchanged manifest. |
| 06-N | Report missing hardware or uncertainty evidence separately from a negative power balance. |



## 3. Upstream record and accounting boundaries







| AP | Refined rigid gain W | Stock-rest installed W | Biased inverse W | Biased fixed W | W/count | Rigid mesh proxy W |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 14.32123 | −20.31149 | 12.71381 | 48395.80 | 177.366 | 0.46886 |
| 2 | 6.10916 | −40.17 | 4.89605 | 47061.64 | 164.584 | 0.26978 |
| 3 | 2.50958 | −42.21 | 1.79372 | 41832.19 | 138.034 | 0.15937 |
| 4 | 0.03380 | −54.56 | 0.11208 | 40857.43 | 126.197 | 0.00381 |
| 5 | 14.32123 | Overweight | Unresolved | 36803.58 | 93.695 | 0.37280 |
| 6 | 4.14387 | Overweight | 2.93419 | 54457.71 | 188.288 | 0.18123 |





| AP | Gross elastic W | 2.65 kg charge W | 2 m secant W/kg | Tracking charge W |
|---|---:|---:|---:|---:|
| 1 | 12.009 | 30.998 | 11.697 | 1.322 |
| 2 | −0.299 | 37.416 | 14.119 | 2.455 |
| 3 | 0 | 43.985 | 16.598 | −1.771 |
| 4 | 0 | 53.282 | 20.106 | 1.283 |
| 5 | 14.886 | 67.694 | 25.545 | — |
| 6 | 0 | 41.411 | 15.627 | — |



## 4. Evidence and numerical inputs



### 4.1 Propulsion and generation



| AP | ft / RPM label | KTAS | TAS m/s | q Pa | J | % BHP | US gal/h |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | 4000 / 2500 | 114 | 58.647 | 1870.89 | .739 | 73 | 8.1 |
| 2 | 2000 / 2400 | 109 | 56.074 | 1815.70 | .736 | 69 | 7.7 |
| 3 | 6000 / 2400 | 107 | 55.046 | 1551.26 | .722 | 63 | 7.0 |
| 4 | 8000 / 2400 | 106 | 54.531 | 1431.61 | .716 | 60 | 6.7 |
| 5 | 10000 / 2300 | 98 | 50.416 | 1149.67 | .690 | 53 | 6.0 |
| 6 | 2000 / 2500 | 114 | 58.647 | 1986.09 | .739 | 76 | 8.5 |



| Parameter and unit | Values | Basis, coupling and consequence | B |
|---|---|---|---|
| Diameter Dp m | 1.8796 / 1.905 / 1.905 | P McCauley 74 in repair minimum, 75 nominal. Affects J | 09 |
| Rated brake power W | 119312 | P/D 160 hp × 745.6999. Handbook scale | 09,12 |
| Average ηp | .68 / .78 / .85 | A/C cruise screen only, depends on J and load | 09 |
| Incremental ηpΔ | .60 / .75 / .90 | A, local map slopes unknown. High influence on conversion | 04,07,09 |
| Average BSFC kg/J | 6.67e−8 / 7.08e−8 / 8.06e−8 | D/A 240/255/290 g/kWh, mixture dependent. Low priority | 09 |
| DC bus / battery V | 28 / 24 respectively | P POH §7. Belt-driven 60 A alternator, 1680 W nominal capacity, spare unknown | 04,09 |
| Belt ηb | .90 / .96 / .98 | C/A DOE V-belt analogy, wear dependent | 09 |
| Incremental alternator ηa | .45 / .58 / .72 | C/A generic alternators, speed, temperature and baseline load matter | 09 |
| Distribution ηw | .97 / .99 / .995 | A current and wiring drop | 09 |
| Combined ηgΔ | .40 / .55 / .70 | D/A .96 × .58 × .99 = .5512, rounded envelope. Use once | 04,07,09 |
| Useful W per bus W | .857 / 1.364 / 2.25 | D ηpΔ/ηgΔ, joint corners. Reference shaft W per bus W = 1.818 | 04,07 |











### 4.2 Actuator, transmission and electrical loads



| Parameter and unit | Values | Basis, coupling and consequence | B |
|---|---|---|---|
| Drives N, ratio r = dxₐ/ddTE | 2 or 4, r = .5 / 1 / 2 / 4 | U D028. Count affects sharing and mass. Ratio changes force, travel and backlash | 03,06,08 |
| P16 mass, gear, stroke, voltage | .095 kg each, 256:1, .050 m, 12 V | P. 97 mm closed length. Requires converter and packaging | 03,06 |
| Speed m/s | .0025 at 250 N, .0034 at 150 N, .0048 unloaded | P peak power .625 W, peak efficiency point .510 W mechanical per drive. Coupled points | 06 |
| Lift / static / backdrive N | 300 / 500 / >500 respectively | P. Side load limit 20 N. No continuous force rating inferred | 06,08 |
| Duty, temperature | ≤.20, −10 to +50 °C | P. Check cold soak, event duration, thermal recovery | 06 |
| Motor ηm | .30 / .50 / .70 | A speed and torque dependent | 06 |
| Gear and screw ηt | .20 / .40 / .60 | A retention versus friction trade-off | 06,08 |
| External linkage ηl | .60 / .80 / .95 | A preload and joint losses | 06 |
| DC conversion ηDC during motion | .80 / .90 / .95 | A depends on converter load. Idle loss in auxiliaries | 06 |
| Moving current A per motor | .10 / .20 / .60 | A low-load screen. P stall 1 A at 12 V, zero mechanical output | 06 |
| Backlash / repeatability m | .0003 each | P repeatability with specified controller. Avoid counting overlapping errors twice | 08,10 |
| Additional position error m | 0 / .0003 / .0005 | A/X also retain D028 .0001 case. Couple to r | 08,10 |
| Extra parasitic force N per drive | 0 / 5 / 20 | A/X only losses outside ηl, preload, seals and hysteresis | 06 |
| Peak sharing multiplier | 1 / 1.25 / 1.5 | A/X local overload screen. Preserve total work | 06 |
| Motor hold W, retained | 0 conditional | A/R requires power-off retention under service loads | 04,08 |
| Powered holding W, pair | 1 / 5 / 20 | X loaded current unknown. Scale by active units and load, check heating | 04,08 |
| Shared auxiliary bus W | .25 / 1 / 3 | A high influence. Reference .35 control + .20 sensing + .20 idle conversion + .25 monitoring | 04,07 |
| Paired event energy J | 1 / 10 / 100 | D/A at aircraft bus. Use path or current traces when available | 06 |
| Event duration s | .5 / 2 / 10 | A depends on stroke, speed and ratio. D028 five-second diagnostic | 06 |
| Recovered energy J | 0 | U no regenerative credit | 06 |











### 4.3 Installation mass and balance





| Component | Favourable kg | Reference kg | Adverse kg | Arm m aft datum | Basis |
|---|---:|---:|---:|---:|---|
| P16 | .19 | .19 | .38 | 1.80 | 2/2/4 units |
| Mounts | .10 | .20 | .40 | 1.80 | 50–100 g per drive |
| Linkages | .12 | .30 | .55 | 2.00 | Pushrods, joints, distribution |
| Local reinforcement | .10 | .25 | .45 | 1.80 | Load introduction |
| Differential compliant support | .06 | .15 | .30 | 2.00 | Extra ribs/support |
| Wiring and protection | .08 | .15 | .25 | 1.40 | Harness, connectors |
| Controller and conversion | .08 | .18 | .30 | .60 | Shared electronics |
| Extra sensors | .02 | .06 | .12 | 2.00 | Position or shape |
| Fasteners and allowance | .05 | .12 | .25 | 1.90 | Retained hardware |
| **Δm kg** | **.80** | **1.60** | **3.00** | | Adaptive minus fixed |
| **ΔM kg·m** | **1.357** | **2.718** | **5.159** | | Σ Δmi xi |
| **Equivalent arm m** | **1.696** | **1.699** | **1.720** | | ΔM/Δm |
| Partial gross adaptive kg | 3.275 | 4.075 | 5.475 | | Shared structure included |









### 4.4 Structural uncertainty



| Input and unit | Values | Basis and linked effects | B |
|---|---|---|---|
| G10 modulus GPa | 15.2 / 18.6 / 20.46 | U/X transverse, longitudinal and +10% stress. Orientation differs from scatter | 08,10 |
| Density kg/m³ | 1820 | U G10, provisional 379 MPa longitudinal flexural reference only | 03,10 |
| Thickness mm | 1.8 / 2 / 2.2 | A ±10%, mass linear and EI cubic | 03,10 |
| Individual EI N·m² | .185 / .310 / .454 | D Ebt³/12, linked corners | 08,10 |
| Generalized spine stiffness J/η² | 182 / 305.118 / 447 | D same EI scaling, fixed geometry | 08,10 |
| Membrane thickness mm | .5 / .5 / 1.5 | U affects mass and strain energy, include 1 mm intermediate | 03,08 |
| Membrane density kg/m³ | 1080 | U density proxy only, 3.59704 m² surfaces at stock rest | 03 |
| Membrane modulus MPa | 2.28 / 4.56 / 9.12 | C/X half/double prototype value. Separate material from density proxy | 08,10 |
| Span/chord stiffness | 1 / 1 / 5 | U reinforcement mass unknown | 08 |
| Effective drive ka J/η² | 1e4 / 1e5 / 1e6 | U aggregate motor, gear, mount and linkage compliance | 08,10 |
| Rest error magnitude η | 0 / .0002 / .0005 | A/X test both signs, couples preload and tracking | 08,10 |
| Whole-wing EI N·m² | 5e6 / 1e7 / 2e7 | U/X response scales only, strut proxy at 60% semispan | 10 |
| Whole-wing GJ N·m² | 5e5 / 1e6 / 2e6 | U/X torsion sensitivity, coupled trim uses linear twist | 10 |
| Lift eccentricity m | .05 / .10 / .20 | U/X positive incidence convention, drives twist | 10 |





### 4.5 Additional surface and hardware drag



| Mechanism | Favourable | Reference | Adverse |
|---|---:|---:|---:|
| Waviness | .005 | .030 | .200 |
| Roughness and finish | .005 | .020 | .100 |
| Local steps and region transitions | .005 | .025 | .150 |
| Gaps, seals and edges | .005 | .015 | .150 |
| Exposed hardware and interference | 0 | .010 | .400 |
| **Aircraft counts** | **.020** | **.100** | **1.000** |
| Aircraft ΔCD | 2e−6 | 1e−5 | 1e−4 |
| Equivalent full-section Δcd | 5.44e−6 | 2.72e−5 | 2.72e−4 |
| Equivalent patch coefficient | 1.81e−5 | 9.06e−5 | 9.06e−4 |









### 4.6 Operations and fuel



| Cruise h | Cruise burn gal | Required initial usable gal |
|---|---:|---:|
| 1 | 7 | 15.55 |
| 2 | 14 | 22.55 |
| 3 | 21 | 29.55 |



## 5. Break-even equations and implementation rules















## 6. Correlated configurations

| Quantity | C1 ambitious | C2 reference | C3 adverse | C4 ideal | C5 existing |
|---|---:|---:|---:|---:|---:|
| Rest | Biased | Biased | Biased | Biased | Stock |
| Δm kg / ΔM kg·m | .8 / 1.357 | 1.6 / 2.718 | 3 / 5.159 | 0 / 0 | 2.65 / 5.30 |
| Drives / r | 2 / 2 | 2 / 1 | 4 / 1 | Ideal constraint | Upstream |
| ka J/η² | 1e5 | 1e5 | 1e5 aggregate | See below | 1e5 |
| Hold W / auxiliary W | 0 / .5 | 0 / 1 | 5 / 3 | 0 / 0 | Unknown |
| J per adjustment / events per h | 15 / 2 | 10 / 4 | 50 / 12 | 0 / as needed | Unknown |
| Extra counts | .02 | .10 | 1 | 0 | Excluded upstream |
| ηpΔ / ηgΔ | .75 / .55 | .75 / .55 | .75 / .55 | .75 / immaterial | Unspecified upstream |





## 7. Resolution, uncertainty and significance







| AP | Required error strictly below W | % of matched useful fixed power |
|---|---:|---:|
| 1 | 12.714 | .0263 |
| 2 | 4.896 | .0104 |
| 3 | 1.794 | .00429 |
| 4 | .112 | .000274 |
| 5 | Unresolved | — |
| 6 | 2.934 | .00539 |



## 8. Work order for the coordinator

| Experiment | Required analysis and suggested grid |
|---|---|
| B01 | Register source locator, class, SI unit, range, applicability, dependencies, configuration and approval for each input. |
| B02 | Separate refined rigid, sampled elastic, achieved stock and inverse biased margins. Reconcile signs, flags and embedded charges. |
| B03 | Screen 0/.05/.10/.25/.50/.75/.80/1/1.6/2/2.65/3 kg, arms and component moments. Flag extrapolation and enforce manifests. |
| B04 | Bus W 0/.1/.25/.5/1/2/3/5/10/20/50. Separate sustained, average motion and instantaneous capacity. |
| B05 | Aircraft counts 0/.001/.005/.01/.02/.05/.10/.20/.50/1/2/5. Report ΔCD, local equivalent, drag area, N and W. |
| B06 | Paired J 0/1/5/10/25/50/100/250 × 0/1/2/4/12/60 events/h. Include D019 durations and dwell edge cases. |
| B07 | Plot mass versus bus W, mass versus counts and bus W versus counts. Overlay C1–C5, uncertainty and loading exclusions. |
| B08 | Compare rests on identified bases. Vary retention, stiffness, backlash, transmission and signed rest errors. Flag borrowed slopes. |
| B09 | ηpΔ .60/.70/.75/.80/.90 × ηgΔ .40/.50/.55/.60/.70. Show J. Keep historical .5 and 1 useful W per bus W as separate screens. |
| B10 | Paired discrepancy ±.01/.1/.25/.5/1/2/5/10/20 W. Use 5 W as a stress example only. Show numerical and physical sources separately. |
| B11 | Report strict allowable error for rigid, biased, installed and threshold residuals. Preserve nonpositive requirements. |
| B12 | Report 0/1/2/3/5% targets, denominator, absolute W and whether a claim is resolved. |
| B13 | Independently check new maths per checks below. Keep upstream evidence frozen. |
| B14 | Cross-tab loading, hardware, evidence status, signed outcome, envelope and target. AP6 supplementary. Preserve unresolved AP5. |





## 9. Evidence locator and remaining work





| External source | Locator, use and limit |
|---|---|
| Cessna 172P POH | §5 Fig 5-7 p 5-16 cruise, §7 Fig 7-7 electrical architecture. Cross-check against project D001/D014 edition. |
| McCauley Application Guide | Fixed Pitch Applications J-55, Nov 2016. 172P engine, propeller and diameters. No efficiency map. |
| Lycoming O-320 Operator’s Manual 60297-30 | §3 Operating Conditions, B/D series and D2J footnote. Engine family ratings. |
| NACA, Characteristics of Five Propellers in Flight and NASA Glenn, Propeller Thrust | Flight versus model context and momentum theory. No numerical efficiency transfer. |
| NACFE, High Efficiency Alternators | Truck standard peak efficiency about 55–60%, high efficiency 68–75%. Analogy only. |
| US DOE, Improving Motor and Drive System Performance | Belt drives p 81. New V-belt peak 95–98%, deterioration possible. |
| Actuonix P16 specifications and product | 256:1 column and 50 mm stroke. No loaded hold or full current map inferred. |
| Ultra Motion A2 and configurator | Family limits via NB010 evidence. Verify selected screw and mass. |
| Volz DA 30-HT Rev H | Feb 2026 §2 p 4 operating data. Ratings at specified conditions. |
| G10 FR4 sheet and Dragon Skin 20 | D028 and NB010 provisional transcription and density proxy. G10 source extraction remains limited. |
| Woods et al., FishBAC fluid–structure interaction | Table 1 PDF p 23. Separate 4.56 MPa, 1.5 mm membrane precedent. |
| Rivero et al., FishBAC wind tunnel study | Fig 2 and Table 5. Balance, wake and actuation measurement precedent. |
| NACA TN 695 and NASA ACTE | Roughness scaling p 13 and interface-load monitoring. No drag or structural value transferred. |
| NIST TN 1297 Appendix A | Law of propagation, A.3. Covariance requires evidence. |



