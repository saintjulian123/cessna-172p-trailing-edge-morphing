#let navy=black
#let teal=black
#let pale=white
#set document(author:"Julian Nthoyiwa",title:"Aerodynamic–Structural Break-Even Analysis of Adaptive Trailing-Edge Camber: A Computational Investigation of the Cessna 172P")
#set page(paper:"a4",margin:(x:23mm,top:24mm,bottom:23mm),footer:context if counter(page).get().first()>1 {align(center,text(10pt,counter(page).display()))})
#set text(font:"Libertinus Serif",size:11pt,lang:"en",region:"GB",fill:navy)
#set par(justify:true,leading:.68em,spacing:.94em)
#show heading: set text(font:"Libertinus Serif",fill:teal)
#show heading.where(level:1): it=>{pagebreak(weak:true);block(below:16pt)[#text(16pt,weight:"bold",fill:black,it.body)]}
#show heading.where(level:2): set text(size:12pt)
#set table(stroke:(top:0.35pt+black,bottom:0.35pt+black),inset:5pt,fill:white)
#show table.cell.where(y:0): set text(fill:black,weight:"bold")
#show table: set text(size:9pt,font:"Libertinus Serif")
#show table: set par(justify:false,leading:.48em)
#show figure.caption: set text(size:9pt)
#show figure.caption: set par(justify:false)
#show figure.where(kind:table): set figure.caption(position:top)
#let formula(body,id)=block(width:100%,above:9pt,below:9pt,breakable:false)[
#grid(columns:(1fr,32pt),align:(center+horizon,right+horizon),layout(s=>{set text(10.5pt);let w=measure(body,width:1000pt).width; if w>s.width {scale(x:s.width/w*100%,y:s.width/w*100%,reflow:true,box(width:w,body))} else {body}}),text(9pt,fill:teal,[(#id)]))]
#let plot(n,caption)=figure(image("fig"+(if n < 10 {"0"} else {""})+str(n)+".svg",width:99%),caption:caption)
#let tab(cols,caption,..args)=figure(table(columns:cols,..args),caption:caption)
#v(44mm)
#align(center)[
#set par(justify:false,leading:6pt)
#text(size:20pt,weight:"bold")[Aerodynamic–Structural Break-Even Analysis of Adaptive Trailing-Edge Camber: A Computational Investigation of the Cessna 172P]
#v(18mm)
#text(14pt,weight:"bold")[Julian Nthoyiwa]
#parbreak()
#text(12pt)[BEng in Mechanical Engineering]
#v(6mm)
#text(12pt)[Computational aerospace engineering · Public edition]
#parbreak()
Clean cruise, normal-category landplane
#v(16mm)
24 December 2026
]
= Abstract
Can an aircraft save enough power by adjusting the curvature of its wing in flight to carry and operate the mechanism? This computational study examined a Cessna 172P equipped in the model with an actively driven, flexible trailing edge. Aircraft loading and cruise conditions determined the target curvature, or camber. Each comparison used one fixed shape chosen to minimise the largest power penalty across that series of conditions.

At matched payload, fuel, speed and atmosphere, the model balanced forces and pitching moments to find the power needed to overcome drag. Calculations of pressure and structural deformation then examined how closely the wing could follow its target. A generalised aerodynamic–structural break-even relation gives both the improvement a mechanism requires and the maximum additional mass a given improvement can accommodate.

When only aircraft mass varied, adjusting camber saved about 1 W on average and at most 2 W. Even the lightweight design fell about 1.5 W short in the best case of covering extra surface drag and electricity alone. A separate series varying cruise conditions at fixed loading left some power for mass and shape errors at four of fourteen conditions.

When loading and cruise conditions varied together, all twelve eligible installation estimates showed a deficit. In the closest case the predicted saving was 12.71 W against an additional demand equivalent to 13.60 W of useful power. With all other penalties fixed, the mechanism would have to lose about 76 g from its estimated 0.80 kg just to break even. That estimate assumes each kilogram costs as much power as in a different modelled installation.

The calculations favour fixed camber. A change of 1 W in the predicted difference could reverse the closest result. Which wing would use less power in that physical comparison remains uncertain. The study establishes no fuel saving and draws no conclusion about passive wings.

#v(10pt)
*Keywords*  adaptive camber · aircraft trim · compliant structures · mass sensitivity · cruise power · break-even analysis

#outline(title:[Contents],depth:1)
#pagebreak()
#let indexlist(kind,names,label)=context {
  let items=query(figure.where(kind:kind))
  assert(items.len()==names.len())
  for (i,item) in items.enumerate(){
    let loc=item.location()
    block(width:100%,below:6pt,link(loc,[#label #(i+1)  #h(6pt) #names.at(i) #h(1fr) #counter(page).at(loc).first()]))
  }
}
#text(size:15pt,weight:"bold")[List of figures]
#indexlist(image,("Wing planform and spanwise blending","Three displacement profiles","Trim response at AP1","Separate effects of mass and centre of gravity","Loaded power balance with the original resting shape","Required and available power at AP1","Power sensitivity to added mass","Curvature and offset in the drag model","Maximum net added mass for C1","Cruise conditions at fixed loading","Three installations at four operating points","Break-even combinations of mass and bus power","Permanent and scheduled gains on two meshes","Power uncertainty for lightweight C1 at AP1"),"Figure")
#v(12pt)
#text(size:15pt,weight:"bold")[List of tables]
#indexlist(table,("Mixed operating points and rigid gains","Extra power with a restricted choice of settings","Mass, drag and electrical assumptions","Power remaining before mass and tracking","Inputs that could change the decision"),"Table")
#set table(inset:4pt)
= Nomenclature
All quantities use SI internally. A dash denotes a dimensionless quantity. Angles in the equations are radians unless degrees are shown. Section numbers follow the main report. A denotes the supplementary derivations. In the single-beam example only, L is beam length, d is displacement and J is the integral of the mode. Elsewhere these symbols can denote lift, added mass and propeller advance ratio.


  #table(
    columns: (27%, 43%, 17%, 13%),
    align: (auto,auto,auto,auto,),
    table.header([Symbol], [Definition and positive sense], [SI unit], [Section],),
    table.hline(),
    [$F \, A \, s$ as subscripts], [Common optimised fixed wing, adaptive wing, operating state], [—], [3–7],
    [$h \, T \, T_s \, T_0 \, Delta T$], [Pressure altitude, absolute temperature, standard local and sea-level temperatures, departure], [m, K], [3.1, A1],
    [$p \, p_0 \, p_ell \, p_oo$], [Static, sea-level, local and free-stream pressures], [Pa], [3.1–2],
    [$R_a \, L_T \, S_mu$], [Dry-air gas constant, positive lapse magnitude, Sutherland temperature], [J/(kg K), K/m, K], [A1],
    [$rho \, rho_0 \, mu_a \, mu_0 \, gamma$], [Density and reference density, dynamic and reference viscosity, heat-capacity ratio], [kg/m³, Pa s, —], [3.1],
    [$V \, V_ell \, q \, q_ell$], [True and local speeds, free-stream and local dynamic pressure], [m/s, Pa], [3.1–2],
    [$R e \, M a \, A R \, e$], [Reynolds number, Mach number, aspect ratio and span efficiency], [—], [3, 6],
    [$m \, m_i \, m_0 \, m_L \, u \, d \, d_b$], [Baseline, component, initial, loaded, trial, differential and benchmark masses], [kg], [3, 6, A1],
    [$m_f \, dot(m)_b \, t_f$], [Cumulative fuel removed, positive burn rate, elapsed time], [kg, kg/s, s], [A1],
    [$g \, x \, x_i \, x_f \, x' \, x_L \, r$], [Gravity magnitude, aft CG, component and fuel arms, updated and loaded CG, net addition arm], [m/s², m], [3.1],
    [$J_0 \, Delta J_m$], [Initial and differential mass moments, positive aft], [kg m], [3.1, A1],
    [$x \, y \, z$ in geometry], [Aft, right and up, relative to declared origin. Body axes forward, right and down], [m], [A2],
    [$S \, S_g \, b$], [Coefficient area, integrated geometric area and reference span], [m², m², m], [3.2],
    [$c \, c_p \, c_r \, macron(c) \, c_s$], [Local, projected, coefficient, mean aerodynamic and stroke chords], [m], [3.2–4],
    [$h_i \, a_i \, b_i \, x_(upright(L E)) \, z_(upright(L E)) \, i$], [Panel width and end chords, leading-edge coordinates and incidence], [m, rad], [A2],
    [$xi \, xi_m \, s \, theta.alt$], [Undeformed chord fraction, onset, active chord coordinate, cosine sampling angle], [—, rad], [3.2, A3],
    [$w_s \, h_w \, u_w \, W$], [Wing station and blend width expressed in inches, ramp coordinate and symmetric blend], [m after conversion, —], [A3],
    [$eta \, eta_0 \, eta_c \, phi.alt$], [Down-positive normalised displacement, rest, command and chord mode], [—], [3.2–4],
    [$f_0 \, f \, h_t \, D_xi \, psi \, k_g$], [Baseline and deformed mean line, half-thickness, camber denominator, line angle and curvature], [—, rad, m⁻¹], [A3],
    [$L \, D \, T_p \, M_y$], [Upward lift, resisting drag, forward thrust and nose-up pitching moment], [N, N, N, N m], [3.2–3],
    [$C_L \, C_D \, C_m \, C_p$], [Lift, drag, pitch and pressure coefficients. Lowercase $c_l \, c_d$ denote section lift and drag], [—], [3.2],
    [$Gamma \, L' \, D'_p \, A_D$], [Circulation, section lift and profile drag per span, equivalent drag area], [m²/s, N/m, m²], [A4],
    [$alpha \, alpha_(upright(e f f)) \, delta_e \, x_n \, S M$], [Incidence, effective incidence, elevator positive down, neutral point aft, static margin positive restoring for positive lift slope], [rad, m, —], [3.3],
    [$C_(m alpha) \, C_(L alpha)$], [Fixed-control incidence derivatives], [rad⁻¹], [3.3],
    [$delta u \, delta w \, q_b \, delta theta \, I_y$], [Forward and down speed perturbations, pitch rate, attitude perturbation and pitch inertia], [m/s, rad/s, rad, kg m²], [A5],
    [$A_L \, z \, omega_n \, zeta \, a_T$], [State matrix, eigenvalue, natural frequency, damping ratio, thrust exponent], [mixed, s⁻¹, rad/s, —, —], [A5],
    [$X \, ell \, w \, z_b \, b_s \, t_b$], [Beam coordinate and length, down displacement, signed fibre distance, spine width and thickness], [m], [3.4, A6],
    [$E \, I \, M_b \, V_b \, p_b$], [Young modulus, section area inertia, bending moment, internal shear, distributed load], [Pa, m⁴, N m, N, N/m], [3.4, A6],
    [$U_b \, U \, K_eta \, K_d$], [Single-spine and total energy, modal and drive stiffness], [J, J per squared amplitude], [3.4],
    [$Q_(upright(e l)) \, Q_(upright(a i r)) \, Q_(upright(a c t)) \, Q'$], [Elastic demand, pressure and actuator effort, local effort per span], [J per amplitude, J/m per amplitude], [3.4, A4],
    [$upright(bold(n)) \, upright(bold(r)) \, cal(A)$], [Outward normal, material position, wetted surface], [—, m, m²], [3.4],
    [$n_a \, r_d \, x_a \, F_a \, eta_l$], [Drive count, travel ratio, actuator displacement, ideal per-drive force and linkage efficiency], [—, —, m, N, —], [3.4, A6],
    [$W_a \, W_a^(+) \, W_(upright(a i r)) \, E_b$], [Signed actuator work, positive work, air work, electrical energy per paired event], [J], [3.4, 6],
    [$sigma \, E_s \, t_s$], [Fibre stress, membrane modulus, and thickness], [Pa, Pa, m], [A6],
    [$epsilon.alt_x \, epsilon.alt_y \, gamma_s \, r_s \, u_s$], [Chord and span strains, shear angle change, span weight and membrane energy density], [—, rad, —, J/m²], [A6],
    [$a_s \, R_s \, G_s J_t \, theta_(upright(t i p))$], [Support location, reaction, torsional rigidity, elastic tip twist], [m, N, N m², rad], [A6],
    [$cal(E)_s \, cal(D) \, k_d \, g_s \, P_s^star.op$], [Supported settings, shared set, position count, power regret, state optimum], [sets, count, W, W], [4],
    [$P_F \, P_A \, G \, C \, B$], [Fixed and adaptive matched powers, gross saving, total charge and net benefit. Positive saving favours adaptation], [W], [3–7],
    [$a \, j_1 \, k \, C_(L \, d) \, P_i$], [Drag intercept, signed linear coefficient, curvature, minimum-drag lift coefficient and quadratic power], [—, W], [6],
    [$mu \, lambda \, kappa \, beta \, K^(*) \, cal(E)_A$], [Mass fraction, normalised quadratic and linear powers, normalised slope $beta = K^(*)$, own elasticity], [—], [6],
    [$M_d \, K_m \, K_(upright(s e c)) \, N$], [Mass power cost, tangent, analytical and numerical secants], [W, W/kg], [6],
    [$n_D \, P_(upright(s u r f)) \, P_(upright(b u s)) \, P_c \, f_h$], [Aircraft counts, surface charge, bus demand, continuous demand, paired event frequency], [—, W, events/h converted to s⁻¹], [6],
    [$P_(upright(t r)) \, P_u \, P_(upright(s h))$], [Signed tracking increment, residual useful and shaft charges], [W], [6],
    [$p_Delta \, y_Delta$], [Incremental propulsive and generation slopes, both per input shaft watt], [—], [6],
    [$n_p \, D_p \, J \, C_T \, C_P \, P_p$], [Propeller frequency, diameter, advance ratio, thrust and power coefficients and shaft power], [s⁻¹, m, —, W], [A7],
    [$epsilon \, epsilon_(upright(r e q)) \, Phi \, t \, H \, R$], [Gross fraction, required fraction, normalised non-mass costs, target fraction, headroom and benefit/cost ratio], [—], [6–7],
    [$A_0 \, t_(upright(d w e l l) \, min) \, cal(D)_q$], [Pre-surface and bus budget, minimum interval and inverse discriminant], [W, s, —], [6, A9],
    [$theta \, cal(U) \, B_(-) \, B_(+) \, U_B$], [Joint scenario, admissible set, balance bounds and absolute discrepancy bound], [mixed, set, W, W], [7, A9],
  )

A prime denotes differentiation with respect to the argument unless identified as a distributed load or updated position. The scalar $s$ in a mode is a coordinate. A subscript $s$ on state power indexes conditions. The symbol $t$ in a time integral denotes time in seconds. The target $t$ in the design inequality is a fraction. A drag count equals $10^(- 4)$ in aircraft drag coefficient.
#set table(inset:5pt)
= 1  The engineering decision
== 1.1  What does adjusting camber add beyond a fixed redesign?
A permanent change to the curvature of a wing section, its camber, can reduce drag in cruise. How much more could an aircraft save by adjusting that curvature in flight? As the aircraft burns fuel, the wing needs to support less weight. A different curvature may then produce the required lift with less drag.

For the 1981 Cessna 172P, the production wing provides a starting point. Comparing it directly with an adjustable wing would credit the mechanism for improvements available from a permanent redesign. Each series therefore has its own fixed comparator, one shape optimised across the conditions in that series.

This investigation examines whether actively actuated trailing-edge camber, scheduled according to aircraft loading and cruise conditions, reduces trimmed cruise power enough to justify the additional structural, mechanical, electrical and aerodynamic demands of installation. Trim means that the forces and moments balance. At the same speed and altitude, a change in the load carried by the tail can alter the drag of the whole aircraft.

At matched payload and fuel, the study favours fixed camber unless the predicted net saving exceeds the uncertainty in the difference. This engineering criterion carries no statistical significance level.

== 1.2  Questions and objectives
The first comparison isolates changes in loading. The second asks how much of the aerodynamic advantage survives when the structure deflects under load. Any saving must cover the power needed to carry the equipment, overcome additional surface drag and supply electricity to the mechanism.

This balance poses two design questions. How much aerodynamic improvement does a specified installation require? Conversely, given the available improvement, how much mass can the mechanism add? A design can meet the aircraft’s permitted mass limit yet still be too heavy to save power.

#pagebreak()
== 1.3  Aircraft, scope and power boundary
The reference is a normal-category landplane with a Lycoming O-320-D2J and a McCauley 1C160/DTM7557 fixed-pitch propeller [P0, P8]. Clean cruise excludes high-lift operation. Symmetric deformation leaves the ailerons unchanged. Straight, steady flight removes the need to model changes of kinetic and potential energy. The prescribed altitude and true airspeed remain the same on both sides of a comparison.

In steady level cruise the propeller must overcome drag. Drag multiplied by true airspeed (TAS), the speed relative to the air, gives the useful propulsive power. The engine supplies more power at the shaft because the propeller loses energy. Engine speed in revolutions per minute (rpm) identifies a handbook condition. It does not determine the shaft power saved. Converting a small change of useful power to a change at the shaft requires the local slope of the installed propeller characteristic. A handbook speed and engine setting supply neither that slope nor its change with slipstream. The analysis therefore carries electrical and shaft costs back to useful watts under stated incremental efficiencies. Appendix A7 gives the conditions under which the conversion is meaningful.

The distinction affects the interpretation of a watt. A watt saved in drag power reduces the thrust demand. A watt consumed continuously on the electrical bus increases engine demand through the generator. A joule drawn once during adjustment enters the comparison only after specifying the interval between adjustments. A joule stored elastically need never pass back through the electrical bus.

== 1.4  What the results can decide
If surface drag and electricity already consume the entire saving, reducing the mass of a positive-mass installation cannot produce a net benefit while the remaining penalties are non-negative. Any surplus must still cover those penalties, and the loaded aircraft must remain within its mass and balance limits.

The test concerns an incremental cruise installation. It assigns no monetary value to payload, range, noise or other flight phases. No allowance is made for removing payload to meet a weight limit. A positive power balance would still require acceptable trim, control authority, pressure support and structural behaviour. The analysis cannot approve a modification, qualify a drive or establish a mission fuel saving.

= 2  Evidence for an adaptive trailing edge
== 2.1  Shape change at equal lift
Woods, Bilgen and Friswell [8] compared a compliant trailing edge with a conventional flap in a low-speed tunnel. Both arrangements could generate comparable lift, with lower drag reported for the continuous geometry. This result motivates a smooth change of curvature inboard of the ailerons. The tunnel test compared two moving surfaces. It leaves open how much adjustment adds beyond a smooth fixed wing in cruise.

A section at a prescribed angle can gain lift by changing camber. In level cruise the pilot would generally have to reduce the angle of attack, the angle between the chord and the oncoming flow, to restore the required lift. Comparing the two drags at unchanged angle would then include a change in flight condition. Interpolating the supported section branches at equal lift addresses that first problem. The finite wing introduces a second. Spanwise redistribution alters downwash beyond the moving region and changes the incidence seen by the tail. A pitching-moment change may consume part of a section gain in retrimming the aircraft.

Classical level-flight drag theory [6, 7] provides a useful check on scale. At fixed speed the extra lift required by added mass increases the quadratic part of power. A cambered section may reach minimum profile drag at positive lift. A centred quadratic fitted by assumption can therefore miss a signed contribution to the local mass slope. Chapter 6 retains that term and uses an ideal lifting-line reference only to interpret the numerical increment.

== 2.2  What the aerodynamic tools establish
NeuralFoil [2] approximates section performance for repeated comparisons as the local Reynolds number changes. This number describes the relative importance of inertia and viscosity in the flow. XFOIL [3] supplies sectional pressure distributions. Neither calculation independently verifies the pressure on the flexible wing. A drag estimate tells little about where the pressure acts along a compliant surface. The force needed to change shape weights that pressure by the local displacement per unit command. Errors near a mobile trailing edge can consequently matter to drive force even when their contribution to integrated lift is small.

#pagebreak()
== 2.3  Compliant structure and retention
A flexible structural member, or spine, distributes curvature along a finite length. Beam theory [5] relates its stored energy to the integral of squared curvature. Two profiles with the same trailing-edge displacement can demand different end moments, and a skin stretched over the same profiles can add appreciable resistance. A mechanism that reproduces the endpoint alone has yet to demonstrate the aerodynamic shape used in a power comparison.

A mechanically retained screw can in principle sustain a static reaction with little motor current. The catalogue gives the load that can drive a particular component backwards [9]. Load reversals, joints and support deflection intervene between that component and the aerodynamic surface. Eliminating clearance by preload can increase friction. Increasing the transmission ratio can lower motor force at the cost of stroke. These couplings motivate the grouped installations in Chapter 6.

Longitudinal stability poses an independent constraint. The locked-control restoring derivative [4] describes the local response to a change of incidence. A moving surface introduces compliance, delay and possible free play. A rigid mode calculation cannot measure the damping of this assembled system. Static margin and available elevator travel remain useful rejection tests even where dynamic acceptance is unresolved.

== 2.4  How the wing changes shape
Aerodynamic forces can reshape a passive wing as its flexible structure responds to load (#link("https://doi.org/10.1299/jsmemecj.2025.J052p-10")[Sumi and colleagues, 2025]). An active wing draws energy from an external source to reach a selected shape (#link("https://ntrs.nasa.gov/citations/20110023698")[NASA, 20110023698, p. 30]). Either can respond to changes in aircraft loading.

The Cessna concept combines active actuation with a compliant trailing edge. Loading and cruise conditions determine which curvature the aerodynamic calculation favours. Electromechanical actuators must bend the structure against its elastic resistance and the air loads, which may assist or oppose movement. The shape under load can differ from the target (M9–M11).

Mechanical retention could reduce the electricity needed between adjustments. Moving to another setting still requires work. The schedule compares steady conditions. The study implemented neither real-time optimisation nor a feedback controller, and it did not assess passive performance.

== 2.5  Research gap and testable comparison
A smooth fixed wing can already avoid the discontinuity at a flap hinge. Three comparisons separate that benefit from the value of adjustment. The first compares production and optimised fixed shapes. The second imposes the best tested shape for each condition on a rigid wing. Where data permit, the third estimates what remains after deformation and installation. Converting that difference in watts to a mass limit distinguishes a power constraint from a loading constraint.

= 3  Aircraft and physical model
== 3.1 Operating state and comparison
The engineering question is whether changing camber during cruise saves enough propulsion power to support the equipment needed to change it. A permanently reshaped wing can obtain part of the improvement over the original aircraft without in-flight actuation. Accordingly, the reference is one optimised fixed shape shared by the states in each experiment. Both aircraft initially carry the same payload and fuel at the same mass, centre of gravity (CG), atmosphere and true airspeed. The installation subsequently changes mass and moment. For trimmed useful powers in watts, define

#formula([$ G = P_F - P_A \, #h(2em) epsilon = G \/ P_F \, #h(2em) P_F > 0 . $
], "E1")
Positive $G$ favours adaptation. A requested shape is the target imposed in the rigid aerodynamic calculation. Air loads and elastic resistance can move the surface away from that target. When the comparison already uses the predicted loaded shape, subtracting the same loss again would understate the gain. Useful power is thrust times true airspeed for path-aligned thrust. It does not measure engine fuel flow.

Pressure altitude and handbook engine speed identify each cruise reference. The International Standard Atmosphere (ISA) supplies the reference temperature at altitude. Density and speed set the dynamic pressure available to support the weight. Viscosity also enters the Reynolds number used to evaluate each section. With pressure $p$, temperature $T$, dry-air gas constant $R_a$, dynamic viscosity $mu_a$ and specific-heat ratio $gamma$, the flight state is \[1, P0\]

#formula([$ rho = frac(p, R_a T) \, quad q = frac(rho V^2, 2) \, quad R e = frac(rho V c_r, mu_a) \, quad M a = V / sqrt(gamma R_a T) \, quad C_(L \, upright(r e q)) = frac(m g, q S) . $
], "M1")
The last relation assumes steady level flight with horizontal thrust. It describes total aircraft lift, including the tail. The reference area $S = 16.16512896$ m² and span $b = 10.9728$ m give $c_r = S \/ b = 1.4732$ m. The adopted gravitational acceleration is $9.80665$ m/s². The controlled loading series fixes 6000 ft pressure altitude, standard temperature, 107 kt true airspeed, 20 US gal usable fuel and CG at approximately 1.09563 m aft of datum. The five masses span 824.9822–1088.6217 kg. Separate experiments vary CG, environmental reference or both loading and flight conditions \[P0, P5\].

For component masses $m_i$ and aft stations $x_i$, conservation of first moment gives the loaded position after adding net mass $d$ and net mass moment $Delta J_m$,

#formula([$ m = sum_i m_i \, quad x = frac(sum_i m_i x_i, m) \, quad x' = frac(m x + Delta J_m, m + d) \, #h(2em) x' - x = frac(d \( r - x \), m + d) quad \( Delta J_m = r d \) . $
], "M2")
Removal credits enter both sums with their signs. Equal added and removed masses can still change CG. Each design must satisfy the applicable mass and CG envelope at unchanged manifest throughout the reconstructed fuel history (Appendix A1).

The handbook sample pairs 665.420007 kg empty mass with 660.167407 kg m of first moment (Fig. 6-5 [P8]). Combining the catalogue standard empty mass with this sample moment would move the reconstructed CG. The paired example represents a generic aircraft. Individual equipment lists would change both terms.

Nominal front, rear and baggage stations are 37, 73, 95 and 123 inches aft of datum. Fuel is charged at 6 lb per US gallon (about 719 kg/m³). Usable fuel acts at 48 inches. The controlled CG lies in the intersection attainable at 20 US gallons. The loading reconstruction retained 463 distinct states across 702 overlapping memberships [P0]. Membership counts are neither independent observations nor probability weights. The heaviest state has no spare mass.

The one-, two- and three-hour reference histories charge 1.1 US gallons on the ground and 2.2 in climb once. At the reference cruise setting a 45-minute reserve corresponds to 5.25 US gallons. These histories test mass and moment as fuel leaves the aircraft. Applying handbook flow to lighter cases is an extrapolation, so the histories cannot establish a fuel benefit.

== 3.2 Geometry, camber and aerodynamic loading
The reconstruction places NACA 2412 sections along the span. The chord runs from the leading edge to the trailing edge. Geometry coordinates point aft, right and up. Body coordinates point forward, right and down. The nominal G3-214 wing has a constant inboard projected chord followed by linear taper and a short tip cap. The decreasing angle of the sections towards the tip, or washout, is $- 3^compose$ from wing station 100.50 to 208. Integration of the squared projected chord gives the physical mean aerodynamic chord $macron(c) = 1.506695$ m used in stability calculations. Coefficients retain $c_r$ throughout. Appendix A2 gives the coordinate map and distinguishes geometric and reference areas \[P1\].

Let $xi$ denote undeformed chord fraction and $s$ the fraction of flexible length measured from onset $xi_m$. Positive $eta$ moves the trailing edge down. For the local section chord $c$, upward coordinate $z$ and symmetric span weight $W$,

#formula([$ s = max #h(-1em) (0 \, frac(xi - xi_m, 1 - xi_m)) \, #h(2em) Delta z = - c eta W \( y \) phi.alt \( s \) \, #h(2em) phi.alt_C \( s \) = 2 s^3 - s^4 . $
], "M3")
At full span weight the trailing-edge displacement is $- c eta$. The selected C70-analytic-v1 representation begins 70% of the way along the undeformed local chord. A smooth spanwise weighting brings the motion to zero at both ends of the moving region (A7). Its quartic has zero displacement, slope and added curvature at onset and zero mode curvature at the tip. It permits nonzero end rotation. The section retains its thickness distribution along the new camber-line normal. Only the inboard flap region changes. Analytic evaluation at each physical station prevents changes in strip width from redefining the commanded shape. Appendix A3 derives all three candidate modes and the span transition. The selected geometry defines a displacement constraint, not a proof that a particular mechanism can impose it \[P2\].

Bending the mean line redistributes pressure. This changes both the total lift and where it acts. Section profile drag includes viscous losses, while the downwash generated by a lifting wing tilts its aerodynamic force aft and produces induced drag.

The finite-wing calculation used AeroSandbox lifting-line aerodynamics with viscous section estimates from NeuralFoil. Circulation induces a velocity at each strip, changing local incidence and hence the section lift required for consistency. A vortex-lattice calculation supplied a separate inviscid check. The baseline lifting-line drag lay outside the project’s absolute drag criterion [P1]. The comparison therefore relies on differences at matched conditions. XFOIL supplied sectional pressures for work calculations without resolving the full three-dimensional pressure field \[2, 3, P1–P3\]. The force and moment normalisations and local pressure recovery are

#formula([$ C_L = frac(L, q S) \, quad C_D = frac(D, q S) \, quad C_m = frac(M_y, q S c_r) \, #h(2em) p_ell - p_oo = q_ell C_p . $
], "M4")
The subscript $ell$ denotes local flow. Comparing sections at equal lift removes the first-order effect of comparing different loads at the same incidence. It leaves differences in profile drag, moment and loading distribution. These affect the aircraft through induced drag, tail force and elevator demand. The aircraft model adds the tail and represents other drag sources by equivalent areas. Their forces act opposite the flight direction and contribute moments about the CG. The trimmed calculation retains the solver\'s total aerodynamic forces. No separate analytical induced drag is added to those forces.

#plot(1,[Nominal half-wing and transition functions (A3, A7). The coloured strip starts at 70% chord. The opposite wing is mirrored.])

Figure 1 locates the deformation relative to the planform break. The model fixes the inner 26 inches and all stations beyond 98 inches. The outer chord tapers from station 100.5 to 208 inches. The leading-edge shift follows 30% of chord loss. The −3° change in incidence from root to tip preserves the adopted washout independently of elastic twist. The geometric and coefficient areas differ slightly because the nominal station reconstruction and the reference dimensions serve different purposes (Appendix A2).

#plot(2,[Normalised displacement modes and dimensional spine offsets. The right panel shows upward motion as positive for the nominal stroke chord. The displacement derivative weights pressure in M9 (A6, P2).])

The quartic in Figure 2 starts with zero curvature change and ends with zero bending moment in the simple spine model. The cubic alternatives each relax one condition. At η = −0.020 the signed displacement measured downwards is −32.512 mm using the nominal projected stroke chord of 1.6256 m at full spanwise weighting. The edge moves 32.512 mm upwards. This reference for drive sizing differs slightly from the inclined section chord in M3 (Appendix A, subsection A2). Drive travel depends on the linkage. A tip displacement alone leaves the interior curvature undetermined.

== 3.3 Equilibrium and longitudinal response
An aircraft can translate along three axes and rotate in roll, pitch and yaw. Symmetric steady cruise allows the calculation to concentrate on forward and vertical forces and pitching moment. It gives no assessment of lateral or directional stability.

#pagebreak(weak:true)
Moments were transferred from a reference point $O$ to the current CG using $upright(bold(M))_(upright(C G)) = upright(bold(M))_O + \( upright(bold(r))_O - upright(bold(r))_(upright(C G)) \) times upright(bold(F))$. All vectors in this operation use the same axes. Positive pitch is nose up. For horizontal thrust through the CG the solution for incidence $alpha$, elevator deflection $delta_e$ and thrust $T_p$ satisfies

#formula([$ upright(bold(r))_(upright(t r)) = (frac(T_p - D, m g) \, frac(L - m g, m g) \, frac(M_(y \, upright(C G)), m g c_r)) = upright(bold(0)) \, #h(2em) P = T_p V = D V . $
], "M5")
Axial balance can be imposed after solving the lift and pitch equations. The corrected rigid interface requires a maximum absolute normalised residual below $10^(- 6)$. A different camber changes pitching moment even at matched lift. The elevator changes the tail load to cancel that moment. The wing must then adjust its lift to keep the total equal to weight. The extra drag can erase part of a section saving.

At locked controls, moving the reference aft by $Delta x$ adds approximately $C_L Delta x \/ c_r$ to the pitching-moment coefficient. Setting its incidence derivative to zero defines the local neutral point $x_n$ \[4\],

#formula([$ x_n = x - c_r C_(m alpha) / C_(L alpha) \, #h(2em) S M = frac(x_n - x, macron(c)) . $
], "M6")
For positive lift slope, positive margin indicates a restoring static pitch derivative. The distance from the trim setting to the elevator stops measures remaining control travel. Neither test shows whether an oscillation will decay.

With camber held fixed, the local model follows small changes in forward and downward speeds, pitch rate and pitch attitude ($delta u, delta w, q_b, delta theta$ in Appendix A5). The rate correction changes local incidence only. Damping therefore depends on an incomplete representation of motion. The sampled rigid derivatives do not establish stability of a compliant, actuated installation.

#plot(3,[Rigid wing at the first selected operating point (AP1), 4000 ft ISA and 2500 rpm [P3]. Lines join sampled values for readability. Each point solves lift and pitch at the same speed.])

Figure 3 shows why a change in elevator accompanies the power minimum. At AP1 the sampled move from −0.005 to −0.0075 changes static margin from 0.32967 to 0.33102 and nearest elevator travel reserve from 18.48° to 18.61°. The two-sided moment probes test a different question from geometric clearance. A small angle increment must still produce the required sign of pitching moment.

== 3.4 From prescribed motion to actuator demand
Each chordwise spine was idealised as a slender elastic beam of flexible length $ell = \( 1 - xi_m \) c$. Let $eta_0$ denote its stress-free setting. In a downward displacement convention, $w = c W \( eta - eta_0 \) phi.alt \( X \/ ell \)$ for distance $X$ aft of the support. Euler–Bernoulli kinematics give axial strain $- z_b w''$ at signed fibre distance $z_b$. Integrating half the product of stress and strain over the section and length gives \[5\]

#formula([$ U_b = 1 / 2 integral_0^ell E I \( w'' \)^2 thin d X = frac(E I c^2 W^2, 2 ell^3) \( eta - eta_0 \)^2 integral_0^1 \[ phi.alt'' \( s \) \]^2 thin d s . $
], "M7")
Here $E$ is Young\'s modulus and $I$ the second area moment. The quartic has $phi.alt''_C = 12 s \( 1 - s \)$, whose squared integral is $24 \/ 5$. Summing both wings yields the stored energy and restoring demand

#formula([$ U = 1 / 2 K_eta \( eta - eta_0 \)^2 \, quad K_eta = 2 sum_(i in upright(h a l f med w i n g)) frac(24 E_i I_i c_i^2 W_i^2, 5 ell_i^3) \, quad Q_(upright(e l)) = partial_eta U = K_eta \( eta - eta_0 \) . $
], "M8")
The reference calculation uses six spines per side, $E = 18.6$ GPa, width 25 mm, thickness 2 mm and $ell = 0.48768$ m \[P4\]. The factor of two applies to a half-wing sum only. The stiffness represents spine bending. Skin stretching and support reactions can materially alter the demand.

#block(breakable:false)[
*Verification with a single beam.* A prescribed end displacement leaves the interior shape undetermined. The numerical check used a deliberately simple test case with a beam clamped at its root, with constant bending stiffness $E I = 1$ N m², length $L = 0.48768$ m and small end displacement $d = 0.016256$ m downwards. Here $d$ denotes length. For $w=d phi.alt(s)$, differentiation twice introduces $1/L^2$ and integration along the beam contributes $L$. Thus

$ K=integral_0^1 (phi.alt''(s))^2 thin d s quad J=integral_0^1 phi.alt(s) thin d s quad U=(E I K d^2)/(2 L^3) quad F=(partial U)/(partial d)=(E I K d)/(L^3). $

The second derivatives are $6s$, $3(1-s)$ and $12s(1-s)$. Squaring and integrating gives the stiffness factors below. Integrating the shapes themselves gives the weights for a uniform opposing load of 100 N/m, whose generalised force is $-100 L J$.

#table(columns:(1.7fr,auto,auto,auto,auto,auto),[Mode],[K],[J],[Energy (J)],[F (N)],[Load (N)],
[A  $s^3$],[12],[0.25],[0.01367017],[1.681861],[−12.192],
[B  $(3s^2-s^3)/2$],[3],[0.375],[0.00341754],[0.420465],[−18.288],
[C  $2s^3-s^4$],[4.8],[0.30],[0.00546807],[0.672744],[−14.630])

The archived tests [P4, verification.csv] covered both displacement signs with a fixed load direction. At positive displacement, B returned $F L^3/(3 E I)=$ 0.016256000000010623 m against 0.016256 m for the tip force alone. For C the numerical energy gradient was 0.67274440104445 N against 0.67274440104436 N. The pressure integral gave −14.6304 N. The recorded checks of K, J, gradient, load and stored energy against $F d/2$ passed the normalised tolerance of 0.001. These historical diagnostics test the arithmetic independently of aircraft sizing.
]

B stores the least energy and represents a cantilever under a single end force. Its curvature changes abruptly at the clamp. A requires an end moment. C joins smoothly to the rigid portion and allows a moment-free end, but requires additional distributed reactions. Agreement at the endpoint cannot establish control of the entire shape.

On the aircraft a pressure distribution replaces the uniform test load. Virtual work asks how much work the current forces would do through a hypothetical compatible movement at equilibrium. The effort conjugate to metres in the beam test is in newtons. M9 uses the dimensionless shape coordinate and already covers both wings.

For an admissible virtual displacement $delta upright(bold(r)) = upright(bold(r))_(\, eta) delta eta$ at fixed material coordinates, pressure work on both wings gives the generalised aerodynamic force

#formula([$ delta W_(upright(a i r)) = Q_(upright(a i r)) delta eta \, #h(2em) Q_(upright(a i r)) = integral_(cal(A)) \( - q_ell C_p upright(bold(n)) \) dot.op upright(bold(r))_(\, eta) thin d A . $
], "M9")
The outward normal $upright(bold(n))$ fixes the pressure sign. Absolute gauge loading at the current shape enters this integral. A pressure difference between two shapes would discard the work of the baseline load. Traction is held fixed during the virtual variation and updated between equilibria. Since $eta$ is dimensionless, the generalised effort has units of joules per unit amplitude.

Equating external and internal virtual work, with command $eta_c$ and finite drive stiffness $K_d = 10^5$ J per squared amplitude, gives

#formula([$ Q_(upright(a c t)) = K_d \( eta_c - eta \) \, #h(2em) K_eta \( eta - eta_0 \) - Q_(upright(a i r)) - Q_(upright(a c t)) = 0 . $
], "M10")
#block(breakable:false)[Finite drive stiffness allows an error between command and achieved shape. Elastic twist changes local incidence. The changed lift and moment require retrimming about the loaded CG, which in turn changes the pressure forces in M9. Pre-shaping the unloaded spine towards the operating range reduces the bending required near that setting and shifts the equilibrium. The inverse problem prescribes an achieved target and solves for command. An unsupported pressure field or unclosed equilibrium cannot establish a realisable target.]

For $n_a$ equally loaded drives with motion ratio $r_d$ and stroke chord $c_s = 1.6256$ m, virtual work gives $n_a F_a thin d x_a = Q_(upright(a c t)) thin d eta$. The ideal kinematic and energetic relations are

#formula([$ d x_a = r_d c_s thin d eta \, quad F_a = frac(Q_(upright(a c t)), n_a r_d c_s) \, quad W_a = integral Q_(upright(a c t)) thin d eta \, quad W_a^(+) = integral max \( Q_(upright(a c t)) dot(eta) \, 0 \) thin d t . $
], "M11")
Stored energy depends on the current deformation. Actuator input depends on the actual path and losses. Energy per adjustment in joules contributes to average power through the number of adjustments per second. A continuous holding demand persists throughout cruise.

Greater motion ratio reduces ideal force while increasing travel. During a quasistatic lossless movement, $W_a + W_(upright(a i r)) = Delta U$. Negative work need not be recovered electrically. The system bus energy per movement includes conversion losses when specified. Neither stored energy nor signed actuator work alone determines that input. Mechanical retention can eliminate motor holding power only if it actually maintains equilibrium.

The reference skin calculation illustrates the cost of imposing this motion. At −0.020 a 0.5 mm membrane gives about 0.430 J, equivalent to a secant stiffness of 2150 J per unit amplitude squared. The spine value is about 305 J on the same basis [P4, P6]. Chordwise strains range from −1.63% to +1.445% and spanwise strain reaches 1.909% at the 12-inch blend. Compression may cause wrinkling. The secant describes stored energy at one displacement and cannot replace the derivative in M10. The coupled balances retain the spine model alone.

= 4  Experimental design and credibility
== 4.1  Comparisons and admissibility
The first experiment changes mass while holding CG, fuel and the handbook reference fixed. The second moves the CG at middle mass. The third holds loading constant across 14 cruise references. The fourth varies loading and cruise conditions together at five primary operating points. AP denotes a selected aircraft operating point. A sixth, high-mass, low-altitude point tests coverage outside the primary design set. The centre of the CG study and the common CG of the mass study differ slightly.

#tab((auto,auto,auto,auto,auto,auto),[Rigid scheduling gains relative to the fixed setting optimised for the mixed series [P5, opportunity.csv]. Altitudes follow ISA handbook labels. AP6 is supplementary.],
[Point],[Altitude (ft)],[Speed (rpm)],[Mass (kg)],[CG (m)],[Gain (W)],
[AP1],[4000],[2500],[824.982],[1.05880],[14.3212],
[AP2],[2000],[2400],[956.802],[1.09675],[6.1092],
[AP3],[6000],[2400],[956.802],[1.09675],[2.5096],
[AP4],[8000],[2400],[1022.712],[1.18468],[0.0338],
[AP5],[10000],[2300],[1088.622],[1.13775],[14.3212],
[AP6],[2000],[2500],[1088.622],[1.13775],[4.1439])

Table 1 cannot isolate a mass effect. Even the two states sharing a mass and CG fly at different speeds and densities. The common wing must accommodate that variation. Group-specific optimisation prevents a poorly chosen fixed wing in one experiment inflating the apparent value of scheduling in another.

#block(breakable:false)[
*From flight condition to power at AP1.* The following sequence follows the earlier sampled comparison [P3, P4, installed901.csv]. Table 1 uses refined settings. The two gains have different comparators.

#table(columns:(1fr,1.35fr,1.25fr),[Input],[Calculation],[Result and next use],
[824.982 kg, CG 1.05880 m, 58.6467 m/s at 4000 ft ISA],[Set weight, dynamic pressure and section flow on the reconstructed wing.],[Required lift and moment reference for trim.],
[Fixed −0.005 and scheduled −0.0075],[Solve lift and pitch balance for each imposed shape.],[Rigid difference 14.1582 W. These settings enter the elastic comparison.],
[Same twist law on both wings of the comparison, 2.65 kg at 2 m on the adjustable aircraft only],[Update CG and trim. Feed twist and deformation back into incidence and air loads until the static balances close.],[Loaded mass 827.632 kg, CG 1.06181 m. Achieved setting −0.007710. Check pressure at that geometry.],
[Matched elastic fixed and loaded adjustable aircraft],[Compare 48 396.824 W with 48 417.136 W using unrounded records.],[20.31 W more required before electricity and extra surface drag.])
]

The beam checks in §3.4 test the mechanics used in this sequence. The membrane estimate is a separate calculation and supplies no feedback. The later design comparisons reuse stored aerodynamic results and transfer a mass sensitivity. They do not repeat this coupled calculation for every optimum. Mechanical work during adjustment and any holding demand enter separately through the electrical supply.

== 4.2  Choice of the fixed wing and resolution of gains
At each condition, the extra power required by a restricted choice of settings is called regret. The design criterion minimises the largest such penalty across the series. For each state $s$ let $P_s^star.op$ be the least trimmed power among supported tested settings. For a common set $cal(D)$ of $k_d$ available positions, define

#formula([$ P_s^star.op = min_(eta in cal(E)_s) P_s \( eta \) \, quad g_s \( cal(D) \) = min_(eta in cal(D) ∩ cal(E)_s) P_s \( eta \) - P_s^star.op \, quad cal(D)^star.op = arg min_(\| cal(D) \| = k_d) max_s g_s \( cal(D) \) . $
], "M12")
A set must serve every included state. One position defines the fixed comparator. Two and three positions measure what coarse adjustment recovers. Choosing separately at each state gives the best result found within the search. A better setting could lie between samples. Equal-weight mean regret and maximum fractional regret $g_s \/ P_s^star.op$ test sensitivity to the objective. Neither represents mission frequency. Direct solves at refined candidates compare the settings on a common basis. Selection from noisy responses can inflate the apparent advantage of statewise adjustment \[P5\].

== 4.3  Verification and remaining discrepancy
The corrected C70 calculation samples the analytic shape at physical subdivisions. Sixty prescribed rigid cases cover six operating points and ten settings at 37.5 mm spacing. Repeating the paired comparison at 75 mm with the choices held fixed tests discretisation without allowing the optimiser to compensate for a changed mesh. Earlier piecewise representations cannot be substituted for this comparison [P1–P4].

At AP1 the absolute lifting-line drag coefficient changed by 0.00013163, failing the absolute screen. Paired differences may cancel a common offset. Cancellation is less reliable when the section fit changes with deformation. The viscous section model uses a transition amplification parameter of 9 in the section routine [P1]. Prescribed transition and smooth profiles cannot establish the roughness of a loaded seam. Section fitting, interpolation and vortex-lattice span sensitivity remain sources of discrepancy.

The pressure check tests whether the work calculated from sectional pressures is consistent [P4, M03]. P10 compares generalised loads at 160 and 240 contour panels. P11 compares spanwise integration at 1.5 and 3 inch intervals. P12 compares local section lift with the corresponding wing strip. For the original resting shape at AP1 the three relative discrepancies P10, P11 and P12 were 0.00641, 0.00816 and 0.00966 against 0.01. The normalised equilibrium residual was about 2.61 × 10⁻⁷. For the corrected AP2–4 sequence the 49-station, 160-panel fields were checked at 240 panels at the achieved geometry. Agreement at selected states cannot certify pressure elsewhere. In particular AP5 inverse discrepancies of 1.073% and 1.040% for P10 and P12 both exceed 1%. The loads needed to hold the intended AP5 shape therefore lack numerical support. Its rigid gain cannot be credited to a pre-shaped installation.

For the pre-shaped comparison the calculation instead imposed the refined target at zero net added mass. It iterated twist and trim, recomputed section pressures at that geometry and solved M10 for the command. At AP1 a resting setting of −0.0050695711 and a command of −0.00661643 give the target −0.00694488 [P5, inverse.csv]. Relative to the refined elastic fixed wing, the reduction is 12.7138 W. The installation estimates in Chapter 6 apply a mass penalty to this conditional result. They transfer a power slope, without assuming the pressure field was recomputed for each equipment mass. Numerical agreement at the target leaves the loads during motion and physical pressure accuracy unresolved.

Fifteen rigid state–shape combinations have modal evidence. The two rate treatments and six inertia and thrust-law combinations explore the sensitivity of the linear model. The local rotation correction changes incidence alone. Uncertain rate derivatives can change damping even when the static restoring slope is positive. No installed dynamic or gust clearance follows.

Removing one primary anchor at a time retained the sampled fixed setting in all five fits. The maximum withheld linear error was 1.05438 W [P5]. This tests interpolation within a shared numerical model. Its scale warrants caution near equality, but the value cannot serve as an error bar on an installed balance.

= 5  Opportunity before installation
When only aircraft mass varied, adjustment saved at most about 2 W. Even the lightweight concept (C1) fell about 1.5 W short of covering extra surface drag and electricity before allowing for equipment mass. The aircraft’s electrical bus supplies the drives and control electronics. C2 represents the reference installation and C3 an adverse combination of assumptions.

When speed and atmospheric conditions also vary, one permanent shape has to serve a wider range of aerodynamic loads. The comparison therefore begins again with a fixed shape chosen for those conditions.

== 5.1  Fixed reshaping and scheduling

The fixed-wing optimisation is repeated within each experimental group. Controlled mass, CG, environmental and mixed-anchor gains therefore describe different design questions. On a single matched basis the stock-to-adaptive difference equals the stock-to-fixed difference plus $G$. Only $G$ is available to offset the demands of adjustment. The controlled mass series yields at most 1.9724 W. The 14 environmental references reach 5.981 W, while the mixed primary anchors reach 14.321 W. These maxima cannot be combined. The loaded comparison with the original resting shape uses the sampled fixed setting $- 0.005$ and the refined anchor comparison uses $- 0.0050695711$ \[P4–P6\].

At AP1 the stock-to-fixed improvement is 182.27 W. Moving from that sampled common setting to the local choice saves only another 14.16 W. At AP3 the sampled incremental saving is zero. The first change removes a penalty shared by many cruise states. The second exploits the distance between an already favourable setting and a nearby minimum.

#tab((auto,auto,auto,auto),[Extra useful power above each state’s best tested setting across AP1–5 (W). The mean gives each point equal weight [P5].],
[Strategy],[Sets],[Worst],[Mean],
[One sampled setting],[10],[14.158],[5.945],
[Two settings],[45],[13.508],[2.702],
[Three settings],[120],[0],[0],
[Refined common fixed],[Best tested],[14.321],[7.459])

Table 2 shows how a second setting can help typical points while barely moving the worst case. The best pair adds −0.0075 to −0.005. Adding −0.0025 covers the remaining sampled minima. Refining the search also lowers the minimum found at each state where a better shape is identified. A larger refined regret therefore does not imply that the fixed design deteriorated.

== 5.2  Controlled effects
#plot(4,[Separately refitted rigid gains at 6000 ft ISA and 2400 rpm [P5, P6]. The CG panel peaks at 0.00751 W.])

The mass series in Figure 4 uses −0.0058738364 as its common setting. The light endpoint gives 1.9724 W (0.00498%), with a five-point mean of 1.0006 W. The heavy endpoint gives 1.9708 W. Changing the spacing of the aerodynamic strips changes the predicted difference enough to obscure which endpoint benefits more. Transferring the sampled mixed choice −0.005 instead raises worst regret to 8.6244 W. That increase reflects a fixed setting chosen for a different experiment.

The CG study fixes mass at 956.801932 kg and uses −0.0059551289. The aft endpoint at 1.20142 m gives about 0.00751 W. Three paired mesh sign reversals leave the scheduling effect unresolved. The result says little about the absolute trim cost of moving the CG. Both competing wings have to trim at the new position.

== 5.3  Modelled installation with the original resting shape
#plot(5,[Elastic and achieved C5 comparisons against the sampled elastic fixed shape [P4, mass.csv]. Positive costs in the right panel reduce the gain on the left.])

In C5 the unforced structure retains the original contour. Its comparator is the sampled fixed wing with the same elastic twist model (§4.1). At AP1 the 14.16 W rigid advantage falls to 12.01 W with twist at zero added mass. The 2.65 kg installation at 2 m costs 31.00 W at command. The achieved amplitude of −0.007710 costs another 1.32 W relative to that command. The resulting −20.31 W in Figure 5 already includes the effects of CG, retrim and tracking. Applying a second mass charge to this endpoint would count part of the same loss twice.

The other admissible partial balances are −40.17, −42.21 and −54.56 W at AP2–4. AP5 and AP6 cannot carry the additional mass with their original manifests. None of these comparisons includes a credit for hypothetical removed parts. The missing surface and electrical penalties are unknown. Treating them as zero would overstate the case for adjustment.
#pagebreak()
== 5.4  Installation estimates and energy boundaries
The following scenarios express electricity use in equivalent useful watts. The conversion assumes an incremental propulsive efficiency of 0.75, varied from 0.60 to 0.90. No matched propeller map identifies a tighter local value. The assumed belt, alternator and wiring factors give 0.96 × 0.58 × 0.99 ≈ 0.55 for generation. The 0.40–0.70 range reflects uncertainty in speed, electrical loading and transmission losses [P6]. Road alternator data [10] provide a scale comparison only. One additional bus watt therefore costs about 1.364 useful W at the reference slopes.

The assumed 1 W continuous auxiliary demand comprises 0.35 W of control, 0.20 W of sensing, 0.20 W of idle conversion and 0.25 W of monitoring. Using the nominal 12 V rating [9], two motors drawing an assumed 0.2 A for two seconds require 9.6 J. Allowing 90% direct-current conversion efficiency gives 10.67 J, the basis for a rounded 10 J paired event. Four such events per hour average just 0.0111 W. A small continuous current can therefore matter more than an occasional movement.

An alternative estimate starts at positive mechanical work. The assumed motor, screw, linkage and converter efficiencies multiply to 0.50 × 0.40 × 0.80 × 0.90 = 0.144. Dividing positive path work by this product estimates the variable bus energy. Applying the same divisor to an event already measured at the bus would duplicate the losses. Neither estimate substitutes for a current trace or a retention test.

One drag count is an increase of 0.0001 in aircraft drag coefficient. The assumed increments of 0.02, 0.10 and 1.00 counts represent progressively more intrusive construction. They bracket possibilities for gaps, steps, waviness and exposed interfaces. No measured surface tolerance identifies any one of them. At AP1 one count costs 177.37 W, so even the smallest increment consumes 3.55 W. The surface specification matters well before a complete drag count is lost.

The target fraction is zero for physical equality. Requiring a net benefit of 1%, 2%, 3% or 5% raises the required gross fraction by the corresponding amount. The 2% criterion is provisional. Even the rigid AP1 opportunity is only about 0.030% of its matched fixed power. None of the stronger targets can be justified there by the predicted gain.

= 6  Generalised aerodynamic–structural break-even
At AP1 the lightweight concept crosses break-even at about 0.724 kg, below its estimated 0.80 kg. At the crossing the predicted reduction in drag power just covers the additional demand.

#plot(6,[AP1 with a pre-shaped resting contour [P6, E7]. Points show the assumed installations. The green area permits a saving for C1. Grey denotes extrapolation beyond 2.65 kg.])

Figure 6 shows net added mass horizontally and useful power vertically. Where the dashed available gain lies above the required power line, the difference is a saving. Each line holds surface and electrical demands constant. A different transmission could change both.

#tab((auto,auto,auto,auto,auto,auto),[Net added mass, moment about the datum, extra drag counts and continuous bus power [P6]. Events give joules per paired adjustment × adjustments per hour. A dash denotes unknown cost.],
[Design],[kg],[kg m],[Counts],[Steady W],[Events],
[C1 lightweight],[0.80],[1.357],[0.02],[0.5],[15 × 2],
[C2 reference],[1.60],[2.718],[0.10],[1],[10 × 4],
[C3 adverse],[3.00],[5.159],[1.00],[8],[50 × 12],
[C4 limiting],[0],[0],[0],[0],[0],
[C5 stock rest],[2.65],[5.300],[—],[—],[—])

The totals in Table 3 follow the differential component budgets in Appendix D. C4 is an idealised active system. It retains finite drive stiffness at the refined rest setting. It sets differential costs to zero to expose the available elastic gain. C5 is the separate achieved comparison of §5.3.

== 6.1 How sensitive is cruise power to added mass?
Mass sensitivity describes the extra useful watts required per kilogram. At a different speed or density the aircraft must produce the same lift at a different lift coefficient, so the sensitivity changes. At fixed speed, density and geometry the centred model $C_D = C_(D 0) + k C_L^2$ gives a quadratic dependence on supported weight \[6, 7\]. Camber can place minimum drag at a nonzero lift coefficient $C_(L \, d)$. Expanding $C_(D \, min) + k \( C_L - C_(L \, d) \)^2$ gives $a = C_(D \, min) + k C_(L \, d)^2$ and signed $j_1 = - 2 k C_(L \, d)$. The linear term retains the effect of a displaced drag minimum and can reduce the slope. Inserting $C_L = u g \/ \( q S \)$ for trial mass $u$ gives

#formula([$ C_D & = a + j_1 C_L + k C_L^2 \,\
P \( u \) & = q V S a + j_1 u g V + underbrace(frac(2 k u^2 g^2, rho V S), P_i \( u \)) . $
], "E2")
The $u^2$ term is pure induced power for lifting-line curvature $k = 1 \/ \( pi e thin A R \)$ with span efficiency $e$ and $A R = b^2 \/ S$. With fitted total curvature it also represents lift-dependent viscous effects. The ideal elliptical benchmark uses $e = 1$. No fitted Cessna curvature or lift offset is assumed.

Additional net mass acts on the adaptive aircraft. Subtracting its matched power cancels the intercept. With $mu = d \/ m$ and $P_(i \, A)$ evaluated at $m$,

#formula([$ M_d & = P_A \( m + d \) - P_A \( m \) = P_(i \, A) \( 2 mu + mu^2 \) + j_(1 \, A) d g V \,\
K_m & = partial_m P_A = 2 P_(i \, A) \/ m + j_(1 \, A) g V \, #h(2em) M_d - K_m d = P_(i \, A) mu^2 . $
], "E3")
This difference is exact for frozen coefficients and shape. Matched power already includes differences between the two configurations\' polars. A second curvature-difference charge would count the same effect twice.

#formula([$ lambda = P_(i \, A) / P_F \, quad kappa = frac(j_(1 \, A) m g V, P_F) \, quad K^(*) = frac(m K_m, P_F) = 2 lambda + kappa \, quad cal(E)_A = frac(partial ln P_A, partial ln m) = frac(K^(*), 1 - epsilon) . $
], "E4")
$K^(*)$ expresses the local cost of a fractional mass increase relative to fixed power. The aircraft\'s own elasticity $cal(E)_A$ uses positive adaptive power. Only in the centred model does $K^(*) = 2 lambda$ independently of the linear term.

A finite numerical increment with the original resting contour measures the effect of a particular loading path. Its analytical counterpart is a secant,

#formula([$ N = frac(P_(upright(n u m))^L - P_(upright(n u m))^0, d_b) \, #h(2em) K_(upright(s e c)) = K_m + frac(P_(i \, A) d_b, m^2) \, #h(2em) d_b = 2.65 med upright(k g) . $
], "E5")
The archived increment places mass at 2 m aft of datum and includes CG shift and retrim, with tracking accounted separately. At anchor AP1 the ideal tangent and secant are 13.1500 and 13.1712 W/kg. The numerical secant is 11.6975 W/kg. In the installation estimates this average slope replaces the analytical mass sensitivity. Adding them would charge twice for carrying the equipment \[P6\]. This comparison cannot isolate CG, compliance or polar effects. Fitting $k$ to the same secant would remove its independence.

#plot(7,[Ideal finite slope and transferred numerical slope N over 2.65 kg. The residual is numerical minus ideal [P6]. Grey marks diagnostic AP5–6.])

At AP1 the ideal model charges 34.904 W over the interval. The numerical calculation charges 30.998 W as CG moves from 1.05880 to 1.06181 m. Figure 7 therefore compares two paths through the trim problem. The normalised ideal tangent is 0.22416 and the numerical secant is 0.19940. Neither measures an isolated CG effect. The pre-shaped installations of §4.3 have different component locations. The digits retained for reproducibility give no measure of transfer accuracy.

#pagebreak(weak:true)
== 6.2 How much aerodynamic improvement is required to justify a morphing system?
At equality the reduction in drag power must cover the cost of carrying the installation and all other demands. Expressing these demands in useful watts allows a direct comparison. Let $p_Delta$ and $y_Delta$ denote the positive incremental useful-to-shaft and bus-to-shaft conversion slopes. One bus watt requires $1 \/ y_Delta$ shaft watts and displaces $p_Delta \/ y_Delta$ useful watts. For $n_D$ aircraft drag counts, system holding and auxiliary powers, and $f_h$ paired movements per hour of bus energy $E_b$ each,

#formula([$ P_(upright(s u r f)) & = 10^(- 4) n_D q V S \, #h(2em) P_(upright(b u s)) = P_(upright(h o l d)) + P_(upright(a u x)) + E_b f_h \/ 3600 \,\
Phi & = frac(P_(upright(s u r f)) + \( p_Delta \/ y_Delta \) P_(upright(b u s)) + P_(upright(t r)) + P_u + p_Delta P_(upright(s h)), P_F) . $
], "E6")
$P_(upright(t r))$ is the signed increase in aerodynamic power from a loaded reference to the loaded achieved shape. $P_u$ and $P_(upright(s h))$ are additional useful and shaft costs. Each term is differential and enters once. If the available difference already uses loaded achieved power, the embedded mass and tracking terms are omitted. Nominal $p_Delta = 0.75$ and $y_Delta = 0.55$ are scenario assumptions \[P6\].

The fraction $Phi$ collects the remaining penalties after separating the mass effect. Dividing E3 by fixed power and adding this fraction gives the required gain,

#formula([$ #box(stroke: black, inset: 3pt, [$ epsilon_(upright(r e q)) = lambda mu^2 + K^(*) mu + Phi $]) quad arrow.r quad epsilon_(upright(r e q) \, l i n) = K^(*) mu + Phi . $
], "E7")
The tangent omits $lambda mu^2$. For nonnegative curvature it understates the cost of a finite increment. With the transferred numerical slope, the entire mass term is replaced by $N d \/ P_F$. Adding the analytical curvature correction to that term would mix two models. The complete signed balance is

#formula([$ C = P_F epsilon_(upright(r e q)) \, #h(2em) B = G - C = P_F \( epsilon - epsilon_(upright(r e q)) \) . $
], "E8")
#plot(8,[The left panel shows the mass term of E7 with $Phi$ removed for illustrative curvatures and signed linear terms. The right panel restores the AP1 C1 non-mass fraction. These are analytical examples.])

Figure 8 separates a vertical shift from a change of slope. Doubling continuous demand raises the intercept by its incremental useful-power equivalent. Changing the cambered polar can alter the initial slope even with unchanged curvature. The curve through the origin represents the mass term alone.

The same watt budget determines alternative limits. Let $A_0 = G - M_d - P_(upright(t r)) - P_u - p_Delta P_(upright(s h))$ and $P_c = P_(upright(h o l d)) + P_(upright(a u x))$. Holding the other charges fixed gives

#formula([$ n_(D \, max) & = frac(A_0 - \( p_Delta \/ y_Delta \) P_(upright(b u s)), 10^(- 4) q V S) \,\
P_(upright(b u s) \, max) & = y_Delta / p_Delta \( A_0 - P_(upright(s u r f)) \) \,\
t_(upright(d w e l l) \, min) & = frac(E_b, P_(upright(b u s) \, max) - P_c) . $
], "M13")
The dwell expression applies to one positive-energy event per interval with constant loads and positive residual bus allowance. If no residual remains, no finite interval can accommodate the event. Negative allowances record deficits. Each maximum assumes the other demands remain fixed.

Waiting longer between movements reduces only the average power for adjustment. A negative numerator in the surface limit means the design already falls short even with a perfect surface. An unknown penalty cannot be treated as zero.

== 6.3 How much additional system mass can the available aerodynamic improvement accommodate?
Only the gain left after the other demands and the desired saving can accommodate extra mass. A required net saving fraction $t$ gives $H = epsilon - Phi - t$. For fixed charges and coefficients, admissible mass satisfies $lambda mu^2 + K^(*) mu lt.eq H$. On the increasing branch with $lambda > 0$, $K^(*) gt.eq 0$ and $H > 0$, completing the square gives

#formula([$ mu_max = frac(- K^(*) + sqrt(\( K^(*) \)^2 + 4 lambda H), 2 lambda) = frac(2 H, K^(*) + sqrt(\( K^(*) \)^2 + 4 lambda H)) \, #h(2em) d_max = m mu_max . $
], "E9")
The rationalised form avoids subtraction of nearly equal numbers. For $kappa = 0$ it reduces to $sqrt(1 + H \/ lambda) - 1$ in mass fraction. Zero headroom permits zero added mass only on this strictly increasing branch. Negative headroom permits none. Other branches and feasibility intersections are given in Appendix A, subsection A9. At $t = 0$ equality is break-even. Strict saving requires a positive balance.

#plot(9,[Maximum net added mass for C1 with other penalties held constant [P6, linear form of E7]. Red shading marks insufficient gain even with no added equipment mass. Vertical dotted lines locate available gain. Dashed lines mark 0.8 kg.])

Figure 9 uses each state’s own fixed power to convert percentage to watts. Each line uses the numerical slope for that condition. At its starting point the gain just covers the non-mass demands, leaving room for zero added mass. Farther left no non-negative mass is feasible. If costs vary with mass, an engineer must return to E8 and retain all feasible intervals. A numerical slope borrowed from another arm cannot close that coupled problem.
#pagebreak()

== 6.4 Aircraft example and transfer
The lightweight design falls short by about 0.88 W at AP1. The estimated reduction of 12.71 W covers about 93.5% of the 13.60 W required. AP1 represents 4000 ft ISA, 2500 rpm, 824.9822 kg and 58.6467 m/s. For C1 with a pre-shaped resting contour and refined settings, $P_F = 48395.799$ W and $G = 12.713811$ W. This is the conditional finite-stiffness opportunity, below the rigid 14.321 W. At $q = 1870.888$ Pa, 0.02 count costs 3.547319 W. A 0.5 W continuous demand and two 15 J events per hour require 0.508333 bus W, equivalent to 0.693182 useful W. With no further tracking or shaft charge, the remaining mass budget is 8.473311 W \[P6\].

#formula([$ d_(max \, upright(n u m)) & = 8.473311 / 11.697471 = 0.7244 med upright(k g) \,\
C_(upright(C) 1) & = 3.547319 + 0.693182 + 0.8000 \( 11.697471 \) tilde.eq 13.5985 med upright(W) \,\
B_(upright(C) 1) & = - 0.8847 med upright(W) \, #h(2em) R_(upright(C) 1) = 0.9349 . $
], "M14")
The mass limit uses the average watts per kilogram from a different installation (E5). Transferring this linear slope to C1 assumes it still applies with a different resting shape and mass moment. Reducing the estimated mass by 75.6 g would reach equality if the other penalties stayed fixed. A net saving requires a larger reduction. The mechanism would still need to transmit the load through the required travel.

The numerical cap is more restrictive than the 237.78 kg loading-only bound along the assumed 1.69625 m arm. For scale, the ideal reference in the inverse table gives 0.6441 kg with curvature and 0.6444 kg with its tangent. These values describe a different mass model. Their closeness indicates the small size of the ideal quadratic correction over this interval. The much larger difference from 0.7244 kg comes from changing the slope [P6, inverse_limits.csv].

With the 9.3580 W mass penalty unchanged, equality would require a surface increment of about 0.01501 count. Alternatively, retaining the original surface would require a slope of 10.592 W/kg. Even a zero bus load leaves a 0.191 W deficit. These are alternatives with all other inputs held constant.

#pagebreak()
#block(fill:pale,inset:15pt,width:100%,breakable:false)[
#text(16pt,weight:"bold",fill:teal)[Engineering design summary]
 
*1  How sensitive is cruise power to added mass?*
$ K^* = m/P_F (partial P_A)/(partial m) = 2 lambda + kappa $
A small fractional mass change costs this multiple of fixed power per unit mass fraction. Use the adaptive slope at matched shape and flight condition (E4).

*2  What improvement justifies the system?*
$ epsilon_"req" = lambda mu^2 + K^* mu + Phi $
Enter net added mass divided by initial mass. Add each differential cost once on the same useful-power basis (E7).

*3  How much mass can the improvement carry?*
$ mu_max = (-K^* + sqrt((K^*)^2 + 4 lambda (epsilon - Phi)))/(2 lambda) $
Multiply by initial mass. This zero-target upper root applies for positive curvature, non-negative initial slope and non-negative headroom with fixed charges. See E9 and Appendix A9 for other branches.

*4  Does the gain cover the cost?*
$ R = epsilon / epsilon_"req" $
Use positive fixed power. Evaluate the ratio only if all costs are included and their sum is positive by more than its uncertainty. Equality occurs at unity. A saving requires a larger ratio (E10). Check loading, trim, travel, strength and uncertainty separately.
]



#block(stroke:.5pt,inset:10pt,width:100%)[
*Applying the method to another aircraft*

First establish the supported cruise states and choose a common fixed design over those states. Obtain matched trimmed powers, then determine the adaptive polar from independent evidence over the loaded lift range or use a declared finite loading path. Normalise the differential mass and losses using that aircraft\'s own mass and fixed power. Compare E7 with the matched gain, apply E9 or the corresponding numerical inverse, and intersect with the physical constraints. Evaluate the ratio only after checking the denominator. Repeat at each state. Determine local efficiency, mass sensitivity and surface drag for that aircraft. Do not transfer the Cessna slope.
]

= 7  Envelope and evidential limits
== 7.1  Where the gain exceeds surface and electrical demand
At four of fourteen cruise conditions the C1 estimate leaves some power to carry the equipment and cover any loss from imperfect shape control. The largest remaining allowance is 3.41 W.
#plot(10,[Fourteen matched ISA references [P6, stages.csv]. Each point represents a handbook state. Blue indicates power remaining after extra surface drag and electricity. No intervening flights were evaluated.])

At 956.802 kg and 1.095628 m CG, the common environmental setting is −0.0052500072. The 10,000 ft and 2300 rpm state gives 5.98091 W. At 4000 ft and 2500 rpm the gain is nearly identical at 5.98039 W. The difference is too small to rank reliably. Figure 10 shows how the faster condition loses more of its gain to the same surface increment.

#tab((auto,auto,auto),[Positive C1 residuals before mass and tracking [P6].],
[ISA ft],[rpm],[Useful W],
[2000],[2400],[+0.5410],
[4000],[2500],[+1.7399],
[6000],[2500],[+0.5106],
[10000],[2300],[+3.4138])

Table 4 gives the four remaining allowances. These points do not inherit the mass slope of a mixed anchor sharing their handbook label. Their loading or reference wing differs.

== 7.2  Conditional installed comparisons
#plot(11,[C1–C3 estimates for pre-shaped structures at four supported primary operating points [P6, ratios.csv]. The horizontal lines mark equality. AP5 lacks pressure support and AP6 is supplementary.])

In the mixed comparison the predicted savings with finite drive stiffness at AP1 through AP4 respectively are 12.71, 4.90, 1.79 and 0.11 W. At AP1 the C2 surface term alone consumes 17.737 W. Adding its converted bus demand of 1.379 W leaves −6.402 W even at zero differential mass. At AP1, including mass, the balances for C1, C2 and C3 are −0.88, −25.12 and −210.88 W. Each panel in Figure 11 represents the same twelve eligible estimates, three installations at four primary operating points. All show a deficit. Of 36 anchor and configuration records, seven lack a balance and eight fail loading. These exclusions overlap.

== 7.3  Distance from equality

At fixed coefficients the quadratic power term varies as $m^2 \/ \( rho V \)$, while a fixed surface increment costs power proportional to $rho V^3$. Altitude and speed also change lift coefficient, Reynolds number, trim and possibly the coefficients themselves. Four environmental references retain a positive C1 allowance after surface and bus demand, at most 3.4138 W. The corresponding controlled mass screen reaches only $- 1.4815$ W. Neither screen includes the full installed response.

For a complete, positive and adequately resolved cost within a specified scenario,

#formula([$ R = epsilon / epsilon_(upright(r e q)) = G / C \, #h(2em) B = C \( R - 1 \) . $
], "E10")
#plot(12,[Break-even combinations of added mass and electrical demand at fixed C1 gain and 0.02 drag count [E10, P6]. Green permits a saving. Red dots locate the nominal installation.])

In Figure 12 the intercept on the bus axis gives the most electrical power affordable at zero additional mass. At AP1 even the mass-axis intercept falls short of 0.8 kg. The nominal ratio 0.9349 expresses the share of estimated additional power covered by the gain. Neither C4’s zero denominator nor C5’s unknown penalties supports this calculation.

A ratio above one predicts a saving. Zero and negative gross gains give zero and negative ratios. Incomplete, nonpositive or poorly resolved costs require a signed balance instead. All twelve loading-admissible primary C1–C3 estimates are nominally negative. AP5 lacks a resolved biased inverse and AP6 is supplementary. Neither has positive mass headroom at the unchanged manifest \[P6\].

For a nonempty set $cal(U)$ of jointly admissible variations, retain paired costs and benefits,

#formula([$ B_(-) = inf_(theta in cal(U)) \[ G \( theta \) - C \( theta \) \] \, #h(2em) B_(+) = sup_(theta in cal(U)) \[ G \( theta \) - C \( theta \) \] . $
], "E11")
A positive lower bound guarantees saving throughout the set. A negative upper bound guarantees loss. These conditions are necessary as well when the respective extrema are attained. At AP1 C1 an increase of only 0.8847 W in the predicted net gain would bring the balance to equality. The archived variation studies do not bound all physical errors. The evidence favours the optimised fixed geometry within the tested conditions without excluding gains from other designs.
= 8  Engineering discussion
== 8.1  Why the common wing performs well
As weight changes, the aircraft can restore lift by changing incidence. The common camber need only keep the remaining profile and trim penalty small across this incidence range. Near a smooth interior power minimum the first variation with respect to camber vanishes. A small error in the selected setting then costs power chiefly through the curvature of the response. The light and heavy endpoints can prefer different camber while both incur only a small penalty at the compromise setting.

#plot(13,[Sampled stock-to-fixed gain and subsequent scheduling gain on two meshes [P3, paired901.csv]. The vertical scales differ.])

At AP1 the permanent change saves 182.27 W relative to the production wing and scheduling adds 14.16 W on the finer mesh. Figure 13 shows how the relative contributions can reverse. At AP5 the stock-to-fixed change saves only 1.42 W and the sampled schedule adds 13.51 W. This case helps set the minimax choice even though it cannot carry added hardware. At AP1 the same selected pair yields 13.56 W on the coarser mesh and 14.16 W on the finer one. The difference concerns rigid commands. It is not a measured error in loaded performance.

The five-point loading response supports this interpretation. The middle condition lies close to the common optimum, while the penalties at the two endpoints nearly coincide. Minimax selection tends to balance the largest penalties. The near tie is therefore a consequence of the design objective as well as of the aerodynamic response. A schedule selected against a different fixed reference would answer a different design question.

A change in mass imposes a cost even when camber is perfectly reproduced. At fixed speed the extra lift strengthens the trailing vortex system. An aft equipment arm can also redistribute lift between wing and tail, changing both drag and trim. The difference between the ideal and numerical slopes combines these effects with model differences. Allocating the entire difference to a favourable CG shift would exaggerate the evidence for relocating equipment aft.

== 8.2  Why the opportunity changes across the envelope
At fixed loading the faster 4000 ft case and slower 10,000 ft case each save about 6 W. The same surface defect costs more power where dynamic pressure times speed is greater. The largest gross gain may therefore leave little after installation. In the mixed series AP5 lacks both spare mass and a supported solution for the pre-shaped structure despite its large rigid gain.

Speed, density, lift coefficient and Reynolds number vary together. The comparison cannot isolate Reynolds number or distinguish a change in boundary-layer transition from redistribution of lift along the span.

#pagebreak()
== 8.3  What the mechanism must deliver
Travel limits the lightweight concept. Its two-to-one motion ratio requires about 65 mm of drive travel for a 32.512 mm edge displacement. The available 50 mm accommodates the smaller adjustments around the pre-shaped resting position but cannot provide that full excursion.

The P16-50-256-12-P reference uses one 95 g drive per wing. The 300 N lift, 500 N static and above-500 N backdrive entries [9, P6] refer to different loading regimes. The side-load limit is 20 N. For two drives at unit ratio, the inverse effort range of 32.84–65.82 J per unit amplitude corresponds to about 10.1–20.3 N per drive under ideal sharing. At 0.8 linkage efficiency this becomes 12.6–25.3 N before additional resistance. The range includes the AP5 diagnostic. It is a scale comparison only.

Even a drive with sufficient force must distribute the load through the ribs and skin to reproduce the specified curvature. Reducing the ratio raises force and increases the trailing-edge effect of a given backlash. The 0.3 mm catalogue clearance and repeatability scale should not automatically be added as independent errors.

The C2 mass estimate allows 0.19 kg for the pair and 1.41 kg for everything else. Both wings in the comparison are assumed to carry the same 2.47495 kg of principal spines and skin [P6]. A fixed assembly that could dispense with these components would make the adaptive comparison less favourable. Conversely, a verified replacement credit could lower the differential mass. Such a credit depends on the measured mass and signed moment of the removed part. The 75.6 g shortfall gives no reason to assume such an item exists.

C1 assumes internal packaging, reduced supports and low auxiliary demand. C3 assigns four drives, more reinforcement, synchronisation and 5 W total powered correction in addition to 3 W of auxiliaries. Combining C1 mass with the C3 support system would discard the mass of the extra load paths. Similarly, tightening the transmission to remove clearance can increase the motor work needed to overcome preload.

#pagebreak()
== 8.4  Could uncertainty change the conclusion?
#plot(14,[Lightweight C1 at AP1 [P6]. The left panel varies the conversion efficiencies around the reference assumptions. The right panel widens that range by the assumed error in the power difference.])

Figure 14 separates a change in power conversion from a discrepancy in the paired prediction. The 25 paired conversion cases per design give AP1 C1 balances between −1.335 and −0.627 W. Changing the incremental efficiencies alone leaves the sign negative. Eighty separate sensitivity cases vary individual inputs. They provide no probability distribution for complete designs. An illustrative change of ±1 W in the nominal power difference gives a range from −1.8847 to +0.1153 W. A favourable change of that size could reverse the conclusion. The 1 W value is neither a measurement nor an error bound. A bound on the difference does not determine separate bounds on its numerator and denominator.

#tab((1.1fr,1.1fr,1.8fr),[Consequential assumptions and potential reversals [P4–P6].],
[Quantity],[Reference],[Decision consequence],
[Extra mass],[0.80 kg, C1],[0.7244 kg gives equality at AP1 on the transferred slope.],
[Surface drag],[0.02 count],[0.01501 count alone reaches equality there.],
[Mass slope],[11.6975 W/kg],[10.592 W/kg is the corresponding slope limit.],
[Bus demand],[0.5083 W],[Eliminating it alone still leaves a deficit.],
[Loaded skin],[Spines only],[Membrane work could change tracking and erase the remaining gain.],
[Paired error],[Unknown],[A 1 W adverse or favourable change matters to the decision.])

Table 5 separates single-variable requirements from physically coupled changes. The most useful measurement would compare complete surfaces at the same lift, speed and trim while recording loaded shape. A sensitive balance on a different profile would not resolve the uncertainty of the actual pair. Checking the algebra alone cannot establish how accurately either wing is represented. The computational extension and symbolic derivations still require independent verification.

== 8.5  Contribution and transfer
The generalised aerodynamic–structural break-even relation links a predicted or measured power difference to limits on mass, surface drag and electrical demand. Another aircraft may have a different polar offset, trim response and generator. A single upper mass limit presumes a branch on which demand increases with mass. If load, surface quality and actuator size must change together, the useful result is the feasible set of complete designs. A single mass cap may then mislead.

= 9  Conclusions and recommendations
== 9.1  What did adjusting camber add?

For the Cessna 172P cruise conditions examined here, the calculations favour a wing with one optimised, fixed camber. When aircraft mass alone varied, adjusting the curvature of the trailing edge reduced the power needed to overcome drag by at most 1.97 W. Even the lightweight design required more than this to offset the extra surface drag and electrical demand. It fell short by at least 1.48 W before accounting for the weight of the mechanism or differences between the intended and predicted wing shapes.

Changing the cruise conditions gave the adjustable wing more scope to reduce drag. At four of the fourteen conditions tested, some of the predicted saving remained after allowing for extra surface drag and electricity. The largest remaining margin was 3.41 W at 10,000 ft under standard atmospheric conditions and a handbook setting of 2300 rpm. That margin would still have to cover the added mass and any loss of performance when the wing deforms under load.

A separate comparison varied loading and cruise conditions together. Each series used a fixed wing optimised for its own set of conditions. All twelve installation estimates that met the primary loading constraints in this comparison showed a deficit. The closest case was the lightweight C1 design at AP1. The model predicted a saving of 12.71 W against an estimated requirement of 13.60 W. The saving covered about 93.5% of the additional power demand.

In the separate comparison with the original resting shape (C5, §5.3), even the best modelled installation required 20.31 W more useful power before any allowance for electricity or surface drag.

For C1 at AP1, the estimated break-even mass was 0.7244 kg, about 76 g below the proposed 0.80 kg. This estimate assumes that all other penalties stay the same and that the mass sensitivity calculated for a different installation applies here. A further reduction would be needed for a net saving. A shift of just 1 W in the predicted power difference could reverse the result. The calculations therefore favour fixed camber, but they cannot establish which wing would require less power in a physical test of this closest case.

== 9.2  Which measurements would reduce the uncertainty?

The most useful next step would be a direct comparison of the two wings under matched conditions. The estimated difference at AP1 is less than one watt, so the uncertainty in the measured difference would need to be smaller than the margin being assessed. Simultaneous measurements of surface pressure and wing shape under load would help establish how closely the mechanism reproduces the intended curvature. Testing the actual surface finish and transition regions would also show how much extra drag the installation creates.

Measurements of assembly mass and position would improve estimates of how the installation changes the aircraft’s balance and trim. Tests of actuator travel, load distribution and retention under vibration would show whether the mechanism can reach and hold each setting. Recording electrical demand during movement and holding would distinguish the energy needed for an adjustment from the power needed between adjustments.

Estimating changes in engine demand would also require measurements of how efficiently the installed propeller and electrical system convert additional shaft power into thrust power and electrical output. Structural limits and the stability of the aircraft with the flexible mechanism installed remain unresolved. The conclusions apply to the active concepts modelled here. A passive wing would require a separate assessment of the shapes it develops under aerodynamic load.

#show link: set text(fill:teal)
= References
Bracketed keys in the chapter, appendix and register refer to this list. External works establish physical principles or method provenance. Project sources specify the numerical treatment. Dates marked n.d. were not established from the accessible material. Web records were consulted on 24 December 2026.

#strong[\[1\] NOAA, NASA and US Air Force (1976).] #link("https://ntrs.nasa.gov/citations/19770009539")[U.S. Standard Atmosphere, 1976], NASA-TM-X-74335, Part 1, basis of the atmosphere tables. Standard reference context for M1 and A1. The project uses an ISA implementation with temperature departure. The NASA record does not establish identical software constants.

#strong[\[2\] Sharpe, P. and Hansman, R. J. (2025).] #link("https://arxiv.org/abs/2503.16323")[NeuralFoil: An Airfoil Aerodynamics Analysis Tool Using Physics-Informed Machine Learning], abstract and method overview. Section surrogate provenance. No independent validation of these deformed shapes follows from aggregate performance.

#strong[\[3\] Drela, M. (1989).] #link("https://doi.org/10.1007/978-3-642-84010-4_1")[XFOIL: An Analysis and Design System for Low Reynolds Number Airfoils], in #emph[Low Reynolds Number Aerodynamics]. Bibliographic identification via the #link("https://mdolab-cmplxfoil.readthedocs-hosted.com/en/latest/citation.html")[CMPLXFOIL citation record]. Solver attribution only. The pressure-work quadrature is traced to P2 and P4, not attributed to this paper.

#strong[\[4\] How, J. P., MIT (2004).] #link("https://ocw.mit.edu/courses/16-333-aircraft-stability-and-control-fall-2004/pages/lecture-notes/")[Aircraft Stability and Control, 16.333], lectures 2 and 6, static stability and aircraft longitudinal dynamics. Course index used to identify topic locators. A11 follows the project matrix with its specific thrust convention.

#strong[\[5\] TU Delft, Computational Modelling (n.d.).] #link("https://teachbooks.tudelft.nl/computational-modelling/structural_linear/euler_bernouilli.html")[Euler–Bernoulli beam elements], §4.1, beam assumptions, bending constitutive relation and weak form. Internal signs in A12 are defined explicitly. The imposed polynomial and its energy coefficient are derived here.

#strong[\[6\] NASA Glenn Research Center (n.d.).] #link("https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/induced-drag-coefficient/")[Induced Drag Coefficient], displayed induced coefficient and aspect-ratio relations. Applies to the ideal reference, not a calibration of total drag.

#strong[\[7\] Marchman, J. F. III (3rd ed., n.d. for consulted copy).] #link("https://vtechworks.lib.vt.edu/bitstream/handle/10919/96525/Aerodynamics_and_Aircraft_Performance_3e.pdf?isAllowed=y&sequence=8#page=143")[Aerodynamics and Aircraft Performance], ch. 4, straight and level flight, displayed drag as a sum of dynamic-pressure and weight-squared terms. E2–E5 extend that argument by retaining the signed offset and using fixed-reference normalisation.

#strong[\[8\] Woods, B. K. S., Bilgen, O. and Friswell, M. I. (2014).] #link("https://doi.org/10.1177/1045389X14521700")[Wind tunnel testing of the fish bone active camber morphing concept]. Journal of Intelligent Material Systems and Structures, 25(7), 772–785.

#strong[\[9\] Actuonix Motion Devices (n.d.).] #link("https://www.actuonix.com/assets/images/datasheets/ActuonixP16Datasheet.pdf")[P16 linear actuator datasheet], p. 1, 256:1 drive and 50 mm stroke. Component data only.

#strong[\[10\] NACFE (n.d.).] #link("https://nacfe.org/research/technology/powertrain/high-efficiency-alternators/")[High efficiency alternators]. Road transport comparison, peak rather than incremental performance.

#strong[Sumi, A., Nishida, H. and Ōtomo, S. (2025).] #link("https://doi.org/10.1299/jsmemecj.2025.J052p-10")[A Fundamental Study on the Deformation Behavior of a Morphing Wing with Passive Leading- and Trailing-Edge Flaps]. JSME, J052p-10, abstract.

#strong[NASA, record 20110023698.] #link("https://ntrs.nasa.gov/citations/20110023698")[NASA Innovation Fund 2010 Project Elastically Shaped Future Air Vehicle Concept], PDF p. 30, active cruise shaping.

#pagebreak(weak:true)
== Supporting computational records
The P keys identify the study records (2026). Selected tables are included in the supplement’s data folder. The full notebooks, internal indices and aircraft source documents are separate project records. The file bibliography.md preserves their original locators. Those links require the project archive. Integrated review NB901 supersedes earlier geometry and trim results for stages 01–04.

*P8 · Aircraft definition.* Cessna Aircraft Company, 1981 Model 172P Pilot’s Operating Handbook, §§1, 2, 5–7 and Fig. 6-5. The internal parameter index identifies the aircraft and propeller in T001-ID04–05, T003-13–14 and A33-R.

*P0 · Operating conditions.* Recovered Notebook 00 through §00.6.9 (e9f6297) and D019, items 3–6 and 10, define atmosphere, speed conversion, loading and fuel histories.

*P1 · Baseline aircraft.* NB007 documents the G3-214 stations, reference chords, geometry checks and solver configuration. Appendix A, subsection A2, gives the reconstruction.

*P2 · Shape and pressure.* NB008 defines the polynomial modes, span weighting, geometry checks and pressure integration. The corrected NB901 representation evaluates the shape analytically at each station.

*P3 · Flight mechanics.* NB009 and the integrated stage 03 records describe trim, elevator authority, static margin and the linearised response. The supplement includes handoff04.csv and paired901.csv.

*P4 · Structural mechanics.* NB010 and integrated stage 04 (M01–M07) cover beam checks, skin strain, twist, pressure and retrim. The historical diagnostic comparisons in verification.csv are distinct from the corrected loaded results in installed901.csv.

*P5 · Setting selection.* NB011 compares common and individual settings. See sets.csv, comparisons.csv, summary.csv, intervals.csv and withheld.csv for the search and omitted-point tests.

*P6 · Power and thresholds.* Stage 06 and its extension (NB012, D030) document conversion, component assumptions and sensitivity. See components.csv, drive.csv, transmission.csv, signed.csv, mass.csv, inverse\_limits.csv and ratios.csv. The AP1 example uses conversion slopes 0.75 and 0.55.

*P7 · Method index.* Internal records EQ-ATM-001–005, EQ-WING-005 and EQ-STR-001–005 identify methodological sources. They provide no independent experimental verification.

= Appendix A · Supplementary mathematical derivations
Parentheses identify equations. For example, equation (A9) gives pressure work, while subsection A9 treats mass limits. Source keys follow the references.

== A1. State reconstruction and load histories
The atmosphere sets the density and viscosity for each aerodynamic comparison. Writing hydrostatic balance as $d p \/ d h = - p g \/ \( R_a T_s \)$ and taking the standard lapse rate $L_T$ constant gives the tropospheric reference law. A temperature departure at prescribed pressure altitude changes density at the same standard pressure. A Sutherland representation expresses the temperature dependence of viscosity \[1, P0\],

#formula([$ T_s = T_0 - L_T h \, quad p = p_0 \( T_s \/ T_0 \)^(g \/ \( R_a L_T \)) \, quad T = T_s + Delta T \, #h(2em) mu_a = mu_0 \( T \/ T_0 \)^(3 \/ 2) frac(T_0 + S_mu, T + S_mu) . $
], "A1")
Here $h$ is in metres, $T_0 = 288.15$ K, $p_0 = 101325$ Pa, $L_T = 0.0065$ K/m, and $mu_0 \, S_mu$ are the reference viscosity and Sutherland temperature. The numerical path calls the ISA atmosphere and viscosity routines through the project\'s cruise wrapper. The frozen state values govern calculations. Handbook feet and knots convert by 0.3048 m/ft and $1852 \/ 3600$ m/s per knot. Equivalent speed is $V sqrt(rho \/ rho_0)$ for reference density $rho_0$. True speed enters power.

For initial mass $m_0$, initial moment $J_0$, and positive cumulative fuel mass removed $m_f$, the fuel station is $x_f = 48 \( 0.0254 \)$ m. With fuel mass flow $dot(m)_b$,

#formula([$ m_f \( t_f \) = integral_0^(t_f) dot(m)_b thin d t \, quad m_L = m_0 + d - m_f \, quad x_L = frac(J_0 + Delta J_m - x_f m_f, m_L) \, quad x_min \( m_L \) lt.eq x_L lt.eq x_max \( m_L \) . $
], "A2")
The loading calculation uses the applicable ramp or airborne limit, station restrictions and baggage limits separately. The reference histories deduct 1.1 US gal ground and 2.2 US gal climb once, followed by 1, 2 or 3 h at 7 US gal/h with 5.25 US gal reserve. Volume is converted using the loading ledger before forming moments. These are feasibility reconstructions. No change in fuel burn is inferred from the predicted watts.

== A2. Frames and reference geometry
The station reconstruction fixes the position of each section and the length used to express static margin. Geometry axes point aft, right and up. Body axes point forward, right and down. For a common physical origin the rotation is $"diag" \( - 1 \, 1 \, - 1 \)$, applied after subtracting the origin in geometry coordinates. Wing station $w_s = \| y \| \/ 0.0254$ is expressed numerically in inches. For the nominal half-wing $0 lt.eq w_s lt.eq 214$ define $v = "clip" \[ \( w_s - 100.5 \) \/ 107.5 \, 0 \, 1 \]$. The projected chord $c_p$, incidence $i$ and leading edge are \[P1\]

#formula([$ c_p & = 0.0254 \( 64 - 19.5 v \) \, & i & = \( 1.5 - 3 v \)^compose \, quad c = c_p \/ cos i \,\
x_(upright(L E)) & = 26 \( 0.0254 \) + 0.30 \( 1.6256 - c_p \) \, & z_(upright(L E)) & = 0.85 + \| y \| tan \( 1^compose 44' \) . $
], "A3")
A positive incidence lowers the trailing edge. In the section plane a local aft and up vector $\( X \, Z \)$ becomes $\( X cos i + Z sin i \, - X sin i + Z cos i \)$ before leading-edge translation. The geometric tip cap and reference span have different functions. For a panel of projected semispan width $h_i$ and end chords $a_i \, b_i$, integration of $a_i + \( b_i - a_i \) y \/ h_i$ and its square gives

#formula([$ S_g = sum_i h_i \( a_i + b_i \) \, #h(2em) macron(c) = frac(2, 3 S_g) sum_i h_i \( a_i^2 + a_i b_i + b_i^2 \) . $
], "A4")
The mirrored G3-214 planform gives approximately 16.16884 m². Replacing the prescribed $S$ by $S_g$ would alter the coefficient convention. Similarly, $macron(c)$ enters the physical static margin while $c_r$ normalises the moment.

== A3. Deformation and material coordinates
Material coordinates identify the same point on the skin before and after a camber change. The NACA 2412 generator samples $xi = \( 1 - cos theta.alt \) \/ 2$ from nose to trailing edge. Set $D_xi = 0.16$ forward of 0.4 chord and 0.36 aft. For the dimensionless mean line $f$ and half-thickness $h_t$ \[P2\],

#formula([$ f_0 & = 0.02 \[ 1 - \( xi - 0.4 \)^2 \/ D_xi \] \, #h(2em) f = f_0 - eta W phi.alt \( s \) \,\
h_t & = 0.6 \( 0.2969 sqrt(xi) - 0.126 xi - 0.3516 xi^2 + 0.2843 xi^3 - 0.1015 xi^4 \) \,\
\( xi_plus.minus \, z_plus.minus \/ c \) & = \( xi minus.plus h_t sin psi \, med f plus.minus h_t cos psi \) \, #h(2em) psi = arctan f' . $
], "A5")
The finite trailing-edge thickness belongs to the analytic generator. Solver normalisation translates, rotates and scales the coordinates to a unit chord. Incidence and coordinates must refer to the same physical chord, with inverse transformations applied before checking geometry.

All modes satisfy $phi.alt \( 0 \) = phi.alt' \( 0 \) = 0$ and $phi.alt \( 1 \) = 1$. For a cubic $A s^2 + B s^3$, zero onset curvature forces $A = 0$ and $B = 1$. A tip-loaded cantilever instead has zero end moment, giving $2 A + 6 B = 0$ and $A + B = 1$. A quartic with zero onset curvature has form $A s^3 + B s^4$. Requiring zero end curvature gives $6 A + 12 B = 0$. Hence

#formula([$ phi.alt_A = s^3 \, quad phi.alt_B = \( 3 s^2 - s^3 \) \/ 2 \, quad phi.alt_C = 2 s^3 - s^4 \, #h(2em) integral_0^1 \( phi.alt''_(A \, B \, C) \)^2 d s = \( 12 \, 3 \, 24 \/ 5 \) $
], "A6")
where the integral is componentwise. For a uniform line load the corresponding integrals of the modes are $1/4$, $(1-1/4)/2=3/8$ and $2/4-1/5=3/10$, giving the weights used in §3.4. B has a curvature jump at onset. A requires end moment. C joins the undeformed region with continuous added curvature but requires distributed loading or constraints. The forward curvature of the baseline mean line is a separate issue. The preliminary family included A70, B70, C67.5, C70 and C75 at amplitudes from $- 0.020$ to $0.020$ in 0.0025 increments before baseline deduplication. Only C70 defines the corrected downstream family.

With blend width $h_w$ in inches, zero first and second derivatives at both ends of a unit ramp determine the unique quintic,

#formula([$ u_w = "clip" #h(-1em) (frac(min \( w_s - 26 \, 98 - w_s \), h_w) \, 0 \, 1) \, quad W = 10 u_w^3 - 15 u_w^4 + 6 u_w^5 \, quad k_g = frac(f'', c \( 1 + f' ""^2 \)^(3 \/ 2)) . $
], "A7")
Aft of onset the slope and second derivative increments are $- eta W phi.alt' \/ \( 1 - xi_m \)$ and $- eta W phi.alt'' \/ \( 1 - xi_m \)^2$. The nominal blend is 12 in, with 18 in as a sensitivity. Geometry checks reject nonfinite points, crossings, reversed aft ordering, nonpositive interior thickness or cell area, and $1 - \| k_g \| c h_t lt.eq 0$. The generator also checks symmetry, unchanged regions, baseline recovery and tip displacement. A geometrically admissible offset can still overstrain its skin.

== A4. Aerodynamic closure and pressure quadrature
The force per unit span links the wing solution to the pressure acting on each deforming strip. In lifting-line notation, local relative velocity $upright(bold(V))_ell$ contains free-stream and induced velocities. The bound circulation $Gamma$ and section lift law must be consistent. For a locally perpendicular flow the underlying strip relations are \[2, 3, 6\]

#formula([$ L' = rho V_ell Gamma = q_ell c thin c_l \( alpha_(upright(e f f)) \, R e_ell \, M a_ell \) \, quad D'_p = q_ell c thin c_d \, quad R e_ell = rho V_ell c \/ mu_a . $
], "A8")
Primes on loads indicate force per unit span. The circulation force projected along the free stream contributes induced drag. The viscous section law supplies profile drag. These relations explain the solver closure rather than specifying an independent viscous solver. Aircraft assembly also includes tail loads and lumped drag areas whose forces $q A_D$ oppose the flight direction and contribute moments about the current CG. Section comparisons interpolate supported branches at the same $c_l$. A pressure solution at that lift must still reproduce strip loading. The XFOIL pressure evidence and the NeuralFoil estimates share modelling ancestry and do not constitute independent physical validation.

For contour segment $j$ let $upright(bold(n))_j Delta l_j$ denote its outward normal times length. Interpolate pressure to its midpoint and differentiate the material coordinates while freezing pressure. The two-wing strip approximation is

#formula([$ Q' \( y \) = - q_ell sum_j overline(C)_(p \, j) Delta l_j thin upright(bold(n))_j dot.op frac(upright(bold(r))_j \( eta + h \) - upright(bold(r))_j \( eta - h \), 2 h) \, #h(2em) Q_(upright(a i r)) = 2 integral_(y_1)^(y_2) Q' \( y \) thin d y . $
], "A9")
Equation (A9) integrates from wing station 26 to 98 inches on one side, in metres. The factor of two includes the opposite wing. The pressure implementation compares amplitude steps $10^(- 5)$ and $10^(- 4)$ and uses Simpson span quadrature. Skin friction is diagnosed separately. The integrated pressure screen limits P10, P11 and P12 to 0.01 each, section lift error to 0.002, moment error to 0.001 and virtual-work discrepancy to 0.001 \[P4\]. Passing a quadrature screen does not close the physical pressure uncertainty.

== A5. Trim, authority and modes
The trim calculation finds a steady setting. A separate linearisation estimates how disturbances evolve with the controls fixed. The loaded solver starts from nearby trim and updates the lift and pitch residual $upright(bold(f)) = \( C_L - C_(L \, upright(r e q)) \, C_m \)^T$. With $upright(bold(a)) = \( alpha \, delta_e \)^T$, $Delta upright(bold(a))$ the latest step, and $Delta upright(bold(f))$ its residual change, the secant update satisfies the observed directional change exactly,

#formula([$ J_(+) = J + frac(\( Delta upright(bold(f)) - J Delta upright(bold(a)) \) Delta upright(bold(a))^T, Delta upright(bold(a))^T Delta upright(bold(a))) \, #h(2em) upright(bold(a))_(+) = upright(bold(a)) - J_(+)^(- 1) upright(bold(f)) . $
], "A10")
The expression assumes a nonzero step and nonsingular updated Jacobian. The loaded solution is required inside $- 6^compose < alpha < 10^compose$ and $- 28^compose < delta_e < 23^compose$. Positive elevator is trailing edge down. Travel reserve in degrees is $min \( 23 - delta_e \, 28 + delta_e \)$ with the input in degrees. Moment response is probed at fixed incidence over $plus.minus 2^compose$ around trim. A central derivative uses $\[ C \( alpha + h \) - C \( alpha - h \) \] \/ \( 2 h \)$ with $h$ in radians. Available angle alone cannot establish moment authority.

For perturbations $upright(bold(x)) = \( delta u \, delta w \, q_b \, delta theta \)^T$ about pitch attitude equal to incidence, write $c_alpha = cos alpha$, $s_alpha = sin alpha$. Speed and incidence variations are $delta V = c_alpha delta u + s_alpha delta w$ and $delta alpha = \( c_alpha delta w - s_alpha delta u \) \/ V$. The aerodynamic gradient acts on $\( delta alpha \, delta delta_e \, delta V \/ V \, q_b c_r \/ \( 2 V \) \)$. Its speed column includes dynamic pressure. With thrust-law exponent $a_T$, define $X_p = delta T_p - a_T T_p delta V \/ V - delta D$ and $Z_p = - delta L + m g delta alpha$. The implemented first variation is \[4, P3\]

#formula([$ delta dot(u) & = \( c_alpha X_p - s_alpha Z_p \) \/ m - g c_alpha delta theta - V s_alpha q_b \,\
delta dot(w) & = \( s_alpha X_p + c_alpha Z_p \) \/ m - g s_alpha delta theta + V c_alpha q_b \,\
dot(q)_b & = delta M_y \/ I_y \, #h(2em) delta dot(theta) = q_b . $
], "A11")
Collecting state coefficients yields $A_L$. For a complex pair, $det \( z I - A_L \) = 0$, $omega_n = \| z \|$ and $zeta = - Re \( z \) \/ \| z \|$ for nonzero $z$. A positive real part gives growth. Damping ratios of 0.30 for the short period and 0.04 for the phugoid are comparison screens only. The corrected rate treatment includes rotational velocity at vortex centres in the incidence calculation only. Native incidence remains a sensitivity. Fifteen rigid state–shape combinations, two rate treatments and six inertia/power-law combinations do not cover installed dynamics \[P3\].

== A6. Structural loads, skin and coupled balance
The derivatives of the imposed shape determine the reactions a linkage would have to supply along the spine. Choose positive downward $w$ and internal resultants $M_b = E I w''$, $V_b = - M'_b$. With distributed forcing $p_b$ positive down, $V'_b = - p_b$. For constant stiffness and signed amplitude $d_s = c W \( eta - eta_0 \)$,

#formula([$ M_b = frac(E I d_s, ell^2) phi.alt'' \, quad V_b = - frac(E I d_s, ell^3) phi.alt''' \, quad p_b = frac(E I d_s, ell^4) phi.alt'''' \, quad \| sigma \|_max = E t_b / 2 max \| Delta k_g \| . $
], "A12")
For small slopes $Delta k_g$ reduces to incremental curvature up to the chosen deflection sign. The rectangular section has $I = b_s t_b^3 \/ 12$. Mode C has $phi.alt'''' = - 24$ and $phi.alt''' \( 1 \) = - 12$. Thus distributed load and end force have opposite signs for positive amplitude. Matching the integrated effort does not prove that the linkage can supply this distribution.

Surface edges of lengths $l_x \, l_y$ are compared with the rest mesh. Let $epsilon.alt_x = l_x \/ l_(x 0) - 1$, $epsilon.alt_y = l_y \/ l_(y 0) - 1$ and $gamma_s$ be the change in departure from orthogonality. The implemented uncoupled membrane energy per unit rest area assigns separate chord, span and shear weights \[P4\],

#formula([$ u_s = 1 / 2 E_s t_s \( epsilon.alt_x^2 + r_s epsilon.alt_y^2 + gamma_s^2 \/ 3 \) \, quad E_s = 4.56 med upright(M P a) \, quad r_s in { 1 \, 5 } \, quad t_s in { 0.5 \, 1 \, 1.5 } med upright(m m) . $
], "A13")
Summing $u_s$ times cell area gives a strain-energy screen. A secant $2 U_s \/ \( eta - eta_0 \)^2$ is not a general tangent stiffness. Compression, wrinkles, buckling, pretension and material nonlinearity remain open. This estimate is kept outside the spine-only equilibrium.

The span response uses strip lifts $L_i$ at $y_i$ and a support at $a_s = 0.6 b \/ 2$. For constant rigidity, zero displacement at the support requires $integral M \( y \) \( a_s - y \)_(+) d y = 0$. With $\( v \)_(+) = max \( v \, 0 \)$,

#formula([$ M_0 \( y \) = sum_i L_i \( y_i - y \)_(+) \, quad R_s = frac(integral M_0 \( y \) \( a_s - y \)_(+) d y, a_s^3 \/ 3) \, quad theta_(upright(t i p)) = frac(integral_0^(b \/ 2) 0.10 thin upright(m) sum_(y_i > y) L_i thin d y, G_s J_t) . $
], "A14")
The denominator is the integral of the squared support arm. Double integration of $\[ M_0 - R_s \( a_s - y \)_(+) \] \/ E I$ gives the bending displacement for a fixed root. The torsion proxy uses $G_s J_t = 10^6$ N m² and a linear twist distribution from root to tip. It supplies a response scale, not measured wing stiffness. The coupled check limits tip mismatch to $10^(- 5)$ degrees and normalised trim and effort errors to $10^(- 6)$. Effort error divides the absolute M10 residual by $max \( 1 thin upright(J) \, \| Q_(upright(a i r)) \| \, \| Q_(upright(a c t)) \| \)$.

For a prescribed target, M10 gives $eta_c = eta + \( Q_(upright(e l)) - Q_(upright(a i r)) \) \/ K_d$. Integrating its force balance over the path yields the quasistatic energy residual $Delta U - W_(upright(a i r)) - W_a$, zero for a conservative spine without other losses. For equal sharing the motoring demand is approximately $\| F_a \| \/ eta_l + F_(upright(e x t r a))$ at linkage efficiency $eta_l$. At motion ratio two a full 0.02 amplitude change requires 65.024 mm travel versus 50 mm nominal availability. A smaller movement about the pre-shaped resting position imposes a different travel requirement.

== A7. Fixed-pitch conversion and incremental losses
A small change in shaft demand depends on the local slope of the propeller characteristic. Here $J$ denotes advance ratio, distinct from the beam load integral in §3.4. For propeller speed $n_p$ in revolutions per second, diameter $D_p$, and advance ratio $J = V \/ \( n_p D_p \)$, define $T_p = rho n_p^2 D_p^4 C_T \( J \)$ and $P_p = rho n_p^3 D_p^5 C_P \( J \)$. At fixed speed and density, $d J \/ d n_p = - J \/ n_p$. Differentiating both expressions yields \[P6\]

#formula([$ frac(T_p V, P_p) = J C_T / C_P \, quad p_Delta = V frac(d T_p \/ d n_p, d P_p \/ d n_p) = J frac(2 C_T - J C'_T, 3 C_P - J C'_P) \, quad y_Delta = frac(d P_(upright(b u s)), d P_(upright(g e n) \, i n)) . $
], "A15")
This local propeller expression requires differentiable one-parameter coefficients and a nonzero denominator. It is not a measurement of the installed propulsion map. Multiplying the shaft saving $\( G - M_d - P_(upright(s u r f)) - P_(upright(t r)) - P_u \) \/ p_Delta - P_(upright(b u s)) \/ y_Delta - P_(upright(s h))$ by $p_Delta$ gives E8. The assumed propulsive and generation ranges [P6] are 0.60–0.90 and 0.40–0.70 respectively. Differential slipstream and engine-map effects remain unresolved.

== A8. Fixed power, achieved power and transfer
Following one installation from target to loaded shape shows which differences cancel. At matched conditions the shifted model gives $G = q V S \( a_F - a_A \) + \( j_(1 \, F) - j_(1 \, A) \) m g V + \( k_F - k_A \) m^2 g^2 V \/ \( q S \)$. If $P_A^0 \, P_A^L \, P_A^a$ denote matched, loaded reference and loaded achieved powers on the same path, then

#formula([$ \( P_F - P_A^0 \) - \( P_A^L - P_A^0 \) - \( P_A^a - P_A^L \) = P_F - P_A^a . $
], "A16")
The middle term can include retrim and CG shift.

#block(breakable:false)[After eliminating trim and deformation by equilibrium, the derivative of reduced power $hat(P) \( m \, x \)$ along a constant-arm path at zero added mass is $hat(P)_m + hat(P)_x \( r - x \) \/ m$ by M2. Adding another trim derivative to these reduced partials would duplicate it. AP1 sampled C5 gives $12.0091 - 30.9983 - 1.3223 tilde.eq - 20.3115$ W before unknown electricity and surface effects. The sampled C5 fixed power and original resting shape differ from the refined comparator and pre-shaped C1 installation in equation (M14).]

At fixed mass in the centred polar, $D = A_v V^2 + B_v \/ V^2$ for positive constants. Differentiating with respect to $V$ gives equal drag terms at maximum lift-to-drag ratio, hence own mass elasticity one at that speed. Differentiating $D V$ instead gives $3 P_0 = P_i$ at minimum power. Neither identifies the adaptive-to-fixed normalisation in E4. For $d > 0$ the centred model\'s relative tangent omission is $mu \/ \( 2 + mu \)$ when $P_(i \, A) > 0$.

== A9. Complete inverse and resolution conditions
A power constraint can admit a range of masses even when zero added mass fails. This subsection extends equation (E9) to those cases. Set $beta = K^(*)$, $cal(D)_q = beta^2 + 4 lambda H$. Completing the square gives $\( 2 lambda mu + beta \)^2 lt.eq cal(D)_q$ for $lambda > 0$. The solution set, including negative initial slopes, is

#formula([$ cal(M) = \[ 0 \, oo \) ∩ [frac(- beta - sqrt(cal(D)_q), 2 lambda) \, frac(- beta + sqrt(cal(D)_q), 2 lambda)] quad \( cal(D)_q gt.eq 0 \) . $
], "A17")
Negative discriminant gives no admissible mass. A double root permits only that root if nonnegative. When $beta < 0$, even negative headroom can admit an interval away from zero. For $lambda = 0$, intersect $beta mu lt.eq H$ with nonnegative fractions. Positive slope gives an upper cap, negative slope gives a lower bound, and zero slope permits every fraction if $H gt.eq 0$ and none otherwise. Zero curvature here allows a linear power model. Negative curvature is outside the adopted convex model.

For $beta > 0 \, H gt.eq 0$ the tangent cap is $m H \/ beta$, optimistic for positive curvature and positive headroom. The transferred numerical linear limit is $P_F H \/ N$ for $N > 0$. When costs depend on mass, use the supported set satisfying $B \( d \) gt.eq t P_F$ and intersect it with the loading bounds in equation (A2), trim, pressure, actuator and structural support. The intersection need not be connected. The 1%, 2%, 3% and 5% target fractions tighten the requirement by $t$.

For paired random variables with finite variance the covariance identity clarifies why independent error addition can be inappropriate,

#formula([$ "var" \( P_F - P_A \) = sigma_F^2 + sigma_A^2 - 2 "cov" \( P_F \, P_A \) \, #h(2em) U_B < \| hat(B) \| med arrow.r.double med "sign" B = "sign" hat(B) quad upright("if ") \| B - hat(B) \| lt.eq U_B . $
], "A18")
The calculation used deterministic paired variations, not a probability distribution. A bound on the mass difference gives $U_N = U_(M_d) \/ d_b$ for exact $d_b$. A mesh comparison at common settings measures the change in the paired result, not error from selecting a minimum or a total physical bound. A watt discrepancy $U$ corresponds to $U \/ \( 10^(- 4) q V S \)$ aircraft counts. At AP1 the nominal 0.8847 W deficit is only about 0.005 count. An error of the opposite sign could reverse the preference.

For a check value $a$ and reference $b_0$, absolute error is $\| a - b_0 \|$ and relative error is $\| a - b_0 \| \/ \| b_0 \|$ only for nonzero reference. Near zero a declared dimensional scale or absolute tolerance is required. A normalised error at most one meets its specified tolerance. Unknown evidence is not a passing check. For ratio bounds use the same parameter realisation in numerator and denominator and require cost bounded away from zero. If a set is open, a positive function can approach zero without attaining it, as $B \( u \) = u$ on $\( 0 \, 1 \]$ illustrates.
= Appendix B  Engineering assumptions
POH denotes the Pilot’s Operating Handbook. The unit 1 indicates a dimensionless quantity. A dash in the bounds means no separate variation is claimed. Bounds include design alternatives and exploratory ranges. They do not describe probability intervals. P0–P8 identify the reference records. H denotes the Notebook 06 handover, sections 4–6. The component ledger gives the individual mass arms.


== Inputs S01–S08

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S01],[Basic empty mass (m₀)],[665.420 kg],[— / —],[POH sample],[S02],[Empty moment (J₀)],[660.167 kg m],[— / —],[POH sample],[S03],[Fuel station (x_f)],[1.2192 m],[— / —],[Handbook],[S04],[Fuel volume (V_f)],[0.07571 m³],[0 / 0.15142],[Design case],[S05],[Airborne mass (m)],[956.802 kg],[824.982 / 1088.622],[Reconstruction],[S06],[Shared CG (x)],[1.095628 m],[— / —],[Reconstruction],[S07],[CG series (x)],[1.096745 m],[0.99207 / 1.20142],[Reconstruction],[S08],[Gravity (g)],[9.80665 m/s²],[— / —],[Convention],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S01],[P8 Fig 6-5 · Loading],[Handbook example],[Payload depends on empty mass. Individual mass is unknown],[S02],[P8 Fig 6-5 · Loading],[Paired sample moment],[Equipment position sets trim arm. Specific to sample],[S03],[P0 D019 · Loading],[Fuel leaves at tank station],[CG moves during depletion. Tank location assumed],[S04],[P0 D019 · Loading],[Common 20 US gal load],[Restricts attainable CG. Bounds denote endpoints],[S05],[P0 D019 · Mass series],[Feasible payloads],[Lift varies with weight. Upper case has no reserve mass],[S06],[P0 D019 · Mass series],[Constant CG],[Isolates mass effect. Changed arms alter feasibility],[S07],[P5 · CG series],[Constant mass],[Isolates trim response. Mesh changes reverse the sign],[S08],[P0 M1 · Trim],[Constant acceleration],[Converts mass to required lift. No gravity variation],)


#pagebreak(weak:true)
== Inputs S09–S16

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S09],[Area (S)],[16.165129 m²],[— / —],[Reference],[S10],[Physical MAC (c̄)],[1.506695 m],[— / —],[Derived],[S11],[Root incidence (i)],[0.02618 rad],[— / —],[Reconstruction],[S12],[Washout (Δi)],[−0.05236 rad],[— / —],[Adopted],[S13],[Dihedral (Γ)],[0.03025 rad],[— / —],[Reconstruction],[S14],[Onset (ξₘ)],[0.70 1],[— / —],[Design],[S15],[Blend (h_w)],[0.3048 m],[0.3048 / 0.4572],[Design],[S16],[Reference chord (c_r)],[1.4732 m],[— / —],[Derived],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S09],[P1 A4 · Forces],[Common force reference],[Determines watts per count. Uses reference area],[S10],[P1 A4 · Stability],[Integrated panel chords],[Normalises static margin. Nominal planform only],[S11],[P1 A3 · Wing],[Root section orientation],[Sets local incidence. No aircraft survey],[S12],[P1 A3 · Wing],[Lower tip incidence],[Redistributes lift. Unloaded geometry],[S13],[P1 A3 · Wing],[Spanwise height],[Changes load arms. Nominal geometry],[S14],[P2 M3 · C70],[Fixed forward contour],[Limits leverage. Shape control unproven],[S15],[P2 A7 · C70],[Smooth span transition],[Changes skin strain. Wrinkling unresolved],[S16],[P1 M1 · Aero],[Area divided by span],[Sets reference Reynolds number. Differs from physical mean aerodynamic chord],)


#pagebreak(weak:true)
== Inputs S17–S24

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S17],[Span spacing (Δy)],[0.0375 m],[0.0375 / 0.075],[Numerical],[S18],[Pressure limit (P10–12)],[0.01 1],[— / —],[Numerical],[S19],[Elevator travel (δₑ)],[Trimmed rad],[−0.4887 / 0.4014],[Model limit],[S20],[Spine modulus (E)],[18.6e9 Pa],[15.2e9 / 20.46e9],[Material proxy],[S21],[Spine thickness (t_b)],[0.002 m],[0.0018 / 0.0022],[Design],[S22],[Spine width (b_s)],[0.025 m],[— / —],[Design],[S23],[Spines per side (n)],[6 1],[— / —],[Design],[S24],[Spine density (ρ_b)],[1820 kg/m³],[— / —],[Proxy],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S17],[P3 paired901 · Trim],[Same settings on both meshes],[Tests sign sensitivity. No total error bound],[S18],[P4 A9 · Pressure],[Pressure consistency],[AP5 inverse fails. Physical accuracy unknown],[S19],[P3 A5 · Trim],[Stops excluded],[Restricts trim range. Moment response also matters],[S20],[H G10 · Beam],[Longitudinal material proxy],[Controls reaction force. Fibre orientation unverified],[S21],[H M7 · Beam],[Thin laminate],[Stiffness scales with thickness cubed. Actual thickness unknown],[S22],[P4 M7 · Beam],[Rectangular strip],[Stiffness scales with width. Attachment flexibility unknown],[S23],[P4 M8 · Beam],[Six bending members per side],[Reactions sum across ribs. Load distribution unverified],[S24],[H G10 · Structure],[Material density estimate],[Common mass cancels only for identical parts. Assembly inventory unknown],)


#pagebreak(weak:true)
== Inputs S25–S32

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S25],[Flexural reference (σ)],[379e6 Pa],[— / —],[Provisional],[S26],[Skin thickness (t_s)],[0.0005 m],[0.0005 / 0.0015],[Assumed],[S27],[Skin modulus (E_s)],[4.56e6 Pa],[2.28e6 / 9.12e6],[Analogy],[S28],[Skin density (ρ_s)],[1080 kg/m³],[— / —],[Proxy],[S29],[Bending rigidity (EI)],[1e7 N m²],[5e6 / 2e7],[Exploratory],[S30],[Torsion rigidity (GJ)],[1e6 N m²],[5e5 / 2e6],[Exploratory],[S31],[Support fraction (a_s/(b/2))],[0.60 1],[— / —],[Proxy],[S32],[Drive stiffness (K_d)],[1e5 J],[1e4 / 1e6],[Assumed],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S25],[H G10 · Beam],[Provisional strength comparison],[Sets a stress reference. No design allowable],[S26],[H A13 · Skin],[Membrane approximation],[Adds mass and deformation work. Could reverse the gain],[S27],[H A13 · Skin],[Prototype analogy],[Increases required effort. Excluded from M10],[S28],[H Dragon Skin · Skin],[Mass estimate only],[Changes differential mass. Modulus specified separately],[S29],[H A14 · Elastic],[Unknown wing-box stiffness],[Controls deflection. No ground measurement],[S30],[H A14 · Elastic],[Range of twist responses],[Changes trim. May reverse the balance],[S31],[P4 A14 · Elastic],[Idealised strut],[Redistributes bending moment. Joint behaviour unknown],[S32],[H M10 · Biased],[Compliance in series],[Allows tracking error. Assembly stiffness unmeasured],)


#pagebreak(weak:true)
== Inputs S33–S40

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S33],[Drive count (n_a)],[2 1],[2 / 4],[Design],[S34],[Motion ratio (r_d)],[1 1],[0.5 / 4],[Exploratory],[S35],[Rated stroke (x_a)],[0.05 m],[— / —],[Catalogue],[S36],[Backlash (Δx)],[0.0003 m],[— / —],[Catalogue],[S37],[Link efficiency (η_l)],[0.80 1],[0.60 / 0.95],[Assumed],[S38],[Motor efficiency (η_m)],[0.50 1],[0.30 / 0.70],[Assumed],[S39],[Screw efficiency (η_t)],[0.40 1],[0.20 / 0.60],[Assumed],[S40],[DC efficiency (η_DC)],[0.90 1],[0.80 / 0.95],[Assumed],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S33],[H P16 · C2],[One drive per wing],[Load sharing assumed. Synchronisation under load untested],[S34],[H M11 · Drive],[Mechanical advantage],[More travel reduces force. C1 full excursion exceeds stroke],[S35],[9 P16 · Drive],[Catalogue travel],[Excludes full C1 movement. Usable stop clearance unknown],[S36],[9 H · Drive],[Position uncertainty],[Backlash changes shape. Independence from repeatability error unproven],[S37],[H M11 · Force],[Joint friction],[Raises motor force. Preload unknown],[S38],[H · Motion],[Assumed motor losses],[Raises input energy. No measured current history],[S39],[H · Motion],[Screw friction],[Affects retention. Reversal under load untested],[S40],[H · Motion],[Electrical conversion],[Raises demand. Bus event energy already includes this loss],)


#pagebreak(weak:true)
== Inputs S41–S48

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S41],[Propulsive slope (pΔ)],[0.75 1],[0.60 / 0.90],[Assumed],[S42],[Generation slope (yΔ)],[0.55 1],[0.40 / 0.70],[Analogy],[S43],[Net equipment (d)],[1.60 kg],[0.80 / 3.00],[Budget],[S44],[Benchmark arm (r)],[2 m],[— / —],[Assumed],[S45],[Surface counts (n_D)],[0.10 10⁻⁴],[0.02 / 1.00],[Exploratory],[S46],[Auxiliary power (P_aux)],[1 W],[0.5 / 3],[Budget],[S47],[Hold power (P_hold)],[0 W],[0 / 5],[Conditional],[S48],[Paired event (E_b)],[10 J],[10 / 50],[Budget],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S41],[H A15 · E6],[No propeller map],[Scales electrical penalty. Variation alone leaves AP1 C1 negative],[S42],[H 10 · E6],[Belt, machine and wiring losses],[Scales electrical penalty. Cruise efficiency unknown],[S43],[P6 App D · C1–3],[Additional components],[Can reverse the result. Neither assembly weighed],[S44],[P4 M2 · C5],[C5 mass at assumed station],[Sets loading path for N. C1 has a different arm],[S45],[H E6 · C1–3],[Unmeasured seam drag],[May reverse the result. Matched surface data absent],[S46],[H E6 · C1–3],[Control and monitoring],[Continuous demand. Bus current unknown],[S47],[H E6 · C1–3],[Mechanical retention assumed],[Powered holding raises demand. Vibration response unknown],[S48],[H E6 · C1–3],[Assumed adjustment energy],[Average depends on interval. No integrated bus record],)


#pagebreak(weak:true)
== Inputs S49–S56

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S49],[Event rate (f)],[0.001111 1/s],[0.000556 / 0.003333],[Scenario],[S50],[Removal credit (d_rem)],[0 kg],[— / —],[Accounting],[S51],[Further tracking (P_tr)],[0 W],[— / —],[Optimistic],[S52],[Mass slope AP1 (N)],[11.6975 W/kg],[— / —],[Secant],[S53],[Net target (t)],[0 1],[0 / 0.05],[Decision],[S54],[Assumed error (U_B)],[1 W],[— / —],[Exploratory],[S55],[State weights (w)],[1 per state],[— / —],[Assumed],[S56],[Extra losses (P_u)],[0 W],[— / —],[Optimistic],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S49],[H E6 · C1–3],[Cruise adjustments],[Sets average demand. No duty history],[S50],[P6 M2 · C1–3],[No removal inventory],[A credit could reverse the result. Removed mass and arm both unknown],[S51],[P6 E6 · C1–3],[Pre-shaped equilibrium],[Further tracking loss reduces gain. Loaded path untested],[S52],[P6 E5 · Transfer],[No C1-specific slope],[Controls equality mass. C3 requires extrapolation],[S53],[P6 E9 · Threshold],[Equality as reference],[Stronger targets fail. 2% provisional],[S54],[P6 E11 · AP1],[Illustrative error],[Can reverse AP1 C1. No confidence level],[S55],[P5 M12 · Mean],[No flight frequencies],[Weights affect the mean. Worst case unaffected],[S56],[P6 E6 · C1–3],[Other interface losses],[Positive losses reduce margin. Combined effect unmeasured],)


#pagebreak(weak:true)
== Inputs S57–S64
S61 reproduces the assumption register. The controlled comparison in opportunity.csv uses 55.04556 m/s (107 kt), shown as 55.046 m/s in Appendix C. The origin of the slightly different S61 entry is unresolved.

#table(columns:(9%,25%,25%,19%,22%),table.header([ID],[Quantity],[Reference],[Low / high],[Evidence],),
[S57],[Shared structure (m_s)],[2.47495 kg],[— / —],[Assumed],[S58],[Fuel density (ρ_f)],[719 kg/m³],[— / —],[POH],[S59],[Drive mass (m_a)],[0.095 kg],[— / —],[Catalogue],[S60],[Propeller diameter (D_p)],[1.905 m],[1.8796 / 1.905],[Handbook],[S61],[Power reference (V)],[55.0478 m/s],[— / —],[POH],[S62],[Transition factor (Ncrit)],[9 1],[— / —],[Numerical],[S63],[Amplitude limit (η)],[0 1],[−0.020 / 0.020],[Design],[S64],[Motion energy factor (η_path)],[0.144 1],[— / —],[Derived],)

#table(columns:(9%,26%,31%,34%),table.header([ID],[Source and model],[Reason],[Effect and limit],),
[S57],[H · C1–3],[Identical spines and skin],[Common mass cancels. Fixed assembly mass unverified],[S58],[P0 H · Depletion],[6 lb per US gallon],[Determines fuel mass history. Actual density unknown],[S59],[9 P16 · C1–3],[Catalogue unit mass],[Sets drive contribution. Mounts counted separately],[S60],[H A15 · Propeller],[Nominal and repair limit],[Sets advance ratio. Performance map unavailable],[S61],[P0 · Mass series],[107 kt true airspeed],[Sets dynamic pressure and drag. No mission weighting],[S62],[P1 sections · Section],[Transition model],[Affects section drag. No seam measurements],[S63],[P2 M3 · Rigid],[Prescribed command range],[Bounds search. Travel remains a separate constraint],[S64],[H M11 · Motion],[Product of four efficiencies],[Converts positive work to bus energy. Excluded for events already expressed at the bus],)


= Appendix C  Matched state records
The rigid gain is the reduction in useful power from the fixed setting fitted to each series [P5–P6]. Best η denotes the lowest-power setting found. Pressure altitude is in metres, so the handbook label 10,000 ft corresponds to 3048 m at 0.3048 m per foot.

== Mixed operating points
Rows follow AP1 to AP6. The refined fixed setting is −0.0050695711. AP6 is supplementary.

#table(columns:(auto,auto,auto,auto,auto,auto,auto),table.header([Altitude (m)],[Engine (rpm)],[Mass (kg)],[CG (m)],[TAS (m/s)],[Best η],[Gain (W)],),
[1219.2],[2500],[824.982],[1.05880],[58.647],[-0.00694],[14.32123],[609.6],[2400],[956.802],[1.09675],[56.074],[-0.00636],[6.10916],[1828.8],[2400],[956.802],[1.09675],[55.046],[-0.00596],[2.50958],[2438.4],[2400],[1022.712],[1.18468],[54.531],[-0.00497],[0.03380],[3048.0],[2300],[1088.622],[1.13775],[50.416],[-0.00258],[14.32123],[609.6],[2500],[1088.622],[1.13775],[58.647],[-0.00606],[4.14387],)


== Mass at constant CG
With the CG held at 1.09563 m, all five masses share the fixed setting −0.0058738364.

#table(columns:(auto,auto,auto,auto,auto,auto,auto),table.header([Altitude (m)],[Engine (rpm)],[Mass (kg)],[CG (m)],[TAS (m/s)],[Best η],[Gain (W)],),
[1828.8],[2400],[824.982],[1.09563],[55.046],[-0.00668],[1.97240],[1828.8],[2400],[890.892],[1.09563],[55.046],[-0.00634],[0.67814],[1828.8],[2400],[956.802],[1.09563],[55.046],[-0.00596],[0.02400],[1828.8],[2400],[1022.712],[1.09563],[55.046],[-0.00554],[0.35746],[1828.8],[2400],[1088.622],[1.09563],[55.046],[-0.00511],[1.97078],)


== CG at constant mass
The common setting is −0.0059551289. The small differences are sensitive to mesh spacing (§5.2).

#table(columns:(auto,auto,auto,auto,auto,auto,auto),table.header([Altitude (m)],[Engine (rpm)],[Mass (kg)],[CG (m)],[TAS (m/s)],[Best η],[Gain (W)],),
[1828.8],[2400],[956.802],[0.99207],[55.046],[-0.00600],[0.00751],[1828.8],[2400],[956.802],[1.01301],[55.046],[-0.00600],[0.00531],[1828.8],[2400],[956.802],[1.09675],[55.046],[-0.00596],[0.00008],[1828.8],[2400],[956.802],[1.18049],[55.046],[-0.00591],[0.00433],[1828.8],[2400],[956.802],[1.20142],[55.046],[-0.00590],[0.00751],)


#pagebreak()

== Cruise conditions at constant loading
The common setting is −0.0052500072. These gains precede the surface and electrical penalties deducted in Table 4.

#table(columns:(auto,auto,auto,auto,auto,auto,auto),table.header([Altitude (m)],[Engine (rpm)],[Mass (kg)],[CG (m)],[TAS (m/s)],[Best η],[Gain (W)],),
[609.6],[2300],[956.802],[1.09563],[52.988],[-0.00605],[2.00737],[609.6],[2400],[956.802],[1.09563],[56.074],[-0.00636],[4.52589],[1219.2],[2300],[956.802],[1.09563],[52.473],[-0.00574],[0.71152],[1219.2],[2400],[956.802],[1.09563],[55.56],[-0.00622],[3.15814],[1219.2],[2500],[956.802],[1.09563],[58.647],[-0.00648],[5.98039],[1828.8],[2300],[956.802],[1.09563],[51.959],[-0.00523],[0.00069],[1828.8],[2400],[956.802],[1.09563],[55.046],[-0.00596],[1.59980],[1828.8],[2500],[956.802],[1.09563],[58.132],[-0.00636],[4.45543],[2438.4],[2300],[956.802],[1.09563],[51.444],[-0.00457],[1.23217],[2438.4],[2400],[956.802],[1.09563],[54.531],[-0.00550],[0.20711],[2438.4],[2500],[956.802],[1.09563],[57.618],[-0.00614],[2.69313],[3048.0],[2300],[956.802],[1.09563],[50.416],[-0.00366],[5.98091],[3048.0],[2400],[956.802],[1.09563],[54.017],[-0.00488],[0.40134],[3048.0],[2500],[956.802],[1.09563],[57.103],[-0.00573],[0.78400],)


= Appendix D  Differential hardware
The entries estimate the additional equipment on the adjustable aircraft relative to the fixed alternative [P6]. They exclude 2.47495 kg of skin and spines assumed common to both designs. The arm gives the distance aft of datum. The totals of 0.80, 1.60 and 3.00 kg are estimates for both sides together. Unrounded products and all scenario keys accompany the report in data/components.csv.

== Equipment mass and location

#table(columns:(2fr,1fr,1fr,1fr,1fr),table.header([Part],[Arm (m)],[C1 kg],[C2 kg],[C3 kg],),
[P16],[1.8],[0.19],[0.19],[0.38],[Mounts],[1.8],[0.1],[0.2],[0.4],[Linkages],[2.0],[0.12],[0.3],[0.55],[Local reinforcement],[1.8],[0.1],[0.25],[0.45],[Differential compliant support],[2.0],[0.06],[0.15],[0.3],[Wiring and protection],[1.4],[0.08],[0.15],[0.25],[Controller and conversion],[0.6],[0.08],[0.18],[0.3],[Extra sensors],[2.0],[0.02],[0.06],[0.12],[Fasteners and allowance],[1.9],[0.05],[0.12],[0.25],)


== Eligible primary estimates at reference conversion
Each row compares a pre-shaped active design with the refined fixed alternative at the same operating point. The mass penalty forms part of the total cost. Net power equals gain less cost. Ratios use unrounded inputs with propulsive and generation slopes of 0.75 and 0.55.

#table(columns:(auto,auto,auto,auto,auto,auto,auto),table.header([AP],[Case],[Gain (W)],[Mass penalty (W)],[Total cost (W)],[Net (W)],[Ratio],),
[1],[C1],[12.71381],[9.35798],[13.59848],[-0.88467],[0.93494],[1],[C2],[12.71381],[18.71595],[37.83133],[-25.11752],[0.33607],[1],[C3],[12.71381],[35.09241],[223.59470],[-210.88089],[0.05686],[2],[C1],[4.89605],[11.29533],[15.28019],[-10.38414],[0.32042],[2],[C2],[4.89605],[22.59066],[40.42784],[-35.53178],[0.12111],[2],[C3],[4.89605],[42.35749],[218.07770],[-213.18165],[0.02245],[3],[C1],[1.79372],[13.27849],[16.73235],[-14.93862],[0.10720],[3],[C2],[1.79372],[26.55698],[41.73914],[-39.94542],[0.04297],[3],[C3],[1.79372],[49.79434],[198.96446],[-197.17074],[0.00902],[4],[C1],[0.11208],[16.08505],[19.30218],[-19.19010],[0.00581],[4],[C2],[0.11208],[32.17011],[46.16861],[-46.05653],[0.00243],[4],[C3],[0.11208],[60.31895],[197.65250],[-197.54042],[0.00057],)


= Appendix E  Evidence and exclusions
The source supplement contains the data folder, assumptions.csv, traceability.csv and the full equation register in sources/equation-register.md. P0–P8 refer to the records following the bibliography. Bare numbers denote external references. E identifies the design equations, M the model and worked example, and A the supplementary derivations. P10–P12 in the pressure discussion are numerical checks (§4.3).

The files sets.csv and withheld.csv document selection and interpolation. The files opportunity.csv, inverse.csv, installed901.csv, stages.csv and ratios.csv distinguish rigid gains, loaded cases, partial balances and installation estimates. Blank numerical results indicate missing support or inapplicability. They carry no implied zero. The complete notebooks are outside this supplement.


== Equation cross-reference

#table(columns:(12%,39%,49%),table.header([ID],[Quantity],[Source or domain],),
[E1],[Power available for adjustment],[P5 · Matched comparator and trim],[M1],[Flight regime],[1 P0 · Dry air, level flight],[M2],[Mass and CG update],[P0 · Consistent datum and manifest],[M3],[Imposed displacement],[P2 · Symmetric C70],[M4],[Pressure and loads],[2 3 P1 P2 · Local versus reference q],[M5],[Trim closure],[P3 P4 · Horizontal thrust at CG],[M6],[Restoring slope],[4 P3 · Locked controls, nonzero lift slope],[M7],[Spine energy],[5 P4 · Small slopes, slender beam],[M8],[Two-wing stiffness],[P4 · Prescribed shape, uncoupled skin],[M9],[Pressure virtual work],[5 P2 P4 · Frozen pressure variation],[M10],[Finite-drive equilibrium],[P4 · Supported pressure and twist],[M11],[Travel and movement work],[P4 P6 · Equal sharing, ideal transmission],[M12],[Common-position design],[P5 · Complete compatible state set],[E2],[Lift-dependent power],[6 7 P6 · Frozen quadratic polar],[E3],[Finite mass cost],[E2 P6 · Adaptive coefficients],[E4],[Fixed normalisation and own elasticity],[E3 P6 · Positive matched powers],[E5],[Matched finite sensitivities],[P5 P6 · 2.65 kg at 2 m, sampled basis],[E6],[Common useful-power basis],[P6 · Incremental efficiencies, unique costs],[E7],[Forward threshold],[E3 E4 E6 · Frozen shape and costs],[E8],[Signed benefit],[P6 · Consistent endpoints],[M13],[Residual resource budgets],[E6 E8 P6 · One variable at a time],[E9],[Allowable net mass],[E7 E8 P6 · Increasing branch, see A17],[M14],[AP1 C1 crossing],[P6 · Borrowed slope, conditional],[E10],[Ratio of gain to required power],[E8 P6 · Complete positive denominator],[E11],[Paired sign bounds],[P6 · Joint scenarios only],)

#pagebreak(weak:true)
*Supplementary equations in Appendix A*

These identifiers refer to individual equations. The subsection number and equation number can differ. For example, subsection A8 gives the cancellation identity in equation (A16).

#table(columns:(12%,39%,49%),table.header([ID],[Quantity],[Source or domain],),
[A1],[State reconstruction],[1 P0 P7 · Troposphere],[A2],[Loading limits],[P0 · Known fuel station],[A3],[G3-214 model],[P1 · Nominal geometry],[A4],[Physical MAC],[P1 · Projected linear panels],[A5],[NACA section generator],[P1 P2 · Finite trailing edge],[A6],[Candidate shape family],[P2 P4 · Prescribed boundary conditions],[A7],[Blend and regularity],[P2 · Local material coordinates],[A8],[Strip closure],[2 P1 · Solver foundation],[A9],[Pressure work quadrature],[P2 P4 · Symmetric strips],[A10],[Loaded retrim],[P4 · Independent residual checks],[A11],[Rigid modes],[4 P3 · Frozen trim, linear perturbations],[A12],[Beam resultants and stress],[5 P4 · Small strain],[A13],[Skin energy screen],[P4 · No preload or coupling],[A14],[Whole-wing proxy],[P4 P7 · Assumed arm and rigidity],[A15],[Shaft conversion],[P6 · Analytical origin, scenario slopes only],[A16],[Charge partition],[P5 P6 · Same endpoints],[A17],[Nonmonotone inverse],[P6 · Convex quadratic],[A18],[Resolution requirement],[P6 · Statistical identity explanatory only],)





