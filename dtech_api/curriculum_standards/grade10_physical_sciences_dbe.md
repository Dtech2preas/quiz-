# Grade 10 Physical Sciences — DBE CAPS Curriculum Standard

**Source Authority:** Department of Basic Education (DBE) South Africa — *Curriculum and Assessment Policy Statement (CAPS): Physical Sciences Grades 10–12*, National Annual Teaching Plans (ATPs), and Grade 10 Examination Guidelines.

---

## 1. Examination Structure & Paper Weightings

The Grade 10 Physical Sciences end-of-year examination consists of **two 2-hour papers**, each out of **100 marks** (total 200 marks).

### Paper 1: Physics (100 Marks | 2 Hours)
| Knowledge Area | Weighting | Approximate Marks |
|---|---|---|
| **Mechanics** | ~45% | 45 marks |
| **Waves, Sound and Light** | ~30% | 30 marks |
| **Electricity and Magnetism** | ~25% | 25 marks |

### Paper 2: Chemistry (100 Marks | 2 Hours)
| Knowledge Area | Weighting | Approximate Marks |
|---|---|---|
| **Matter and Materials** | ~50% | 50 marks |
| **Chemical Change** | ~50% | 50 marks |

---

## 2. Official DBE Physical Sciences Cognitive Levels

Unlike FET Mathematics (20 / 35 / 30 / 15), DBE CAPS Physical Sciences uses the following four cognitive levels:

| Level | Official DBE Label | Paper 1 (Physics) | Paper 2 (Chemistry) |
|---|---|---|---|
| **Level 1** | `Recall` | 15% | 15% |
| **Level 2** | `Comprehension` | 35% | 40% |
| **Level 3** | `Analysis & Application` | 40% | 35% |
| **Level 4** | `Evaluation & Synthesis` | 10% | 10% |

### API Difficulty Mapping
- `easy` -> `("Recall", "Comprehension")`
- `medium` -> `("Comprehension", "Analysis & Application")`
- `hard` -> `("Analysis & Application", "Evaluation & Synthesis")`

---

## 3. 10-Topic Catalog & ATP Term Mapping

### Paper 1: Physics (Batch 1 — 6 Topics)
| Topic ID | Display Label | ATP Term(s) | Core CAPS Content |
|---|---|---|---|
| `waves_sound` | Waves and Sound | Term 1 | Transverse pulses & superposition, transverse waves ($v = f\lambda$, $T = 1/f$), longitudinal waves, sound (pitch, loudness, echoes, ultrasound) |
| `electromagnetic_radiation` | Electromagnetic Radiation | Term 1 | Dual nature (wave/particle), EM spectrum ordering, uses & dangers, $c = f\lambda$, $E = hf = hc/\lambda$ |
| `electrostatics` | Electrostatics | Term 1 | Triboelectric charging (electron transfer), attraction/repulsion & polarisation, conservation of charge ($Q_{\text{new}} = \frac{Q_1 + Q_2}{2}$), quantisation ($Q = nq_e$) |
| `electric_circuits` | Electric Circuits | Term 1–2 | Potential difference ($V = W/Q$), current ($I = Q/\Delta t$), Ohm's law ($R = V/I$), series ($R_s = R_1 + R_2$) & parallel ($\frac{1}{R_p} = \frac{1}{R_1} + \frac{1}{R_2}$) circuits, switch/bulb analysis |
| `mechanics_motion` | Mechanics and Motion | Term 3 | Vectors vs scalars, 1D resultant vectors, distance vs displacement, speed/velocity/acceleration, $x-t$, $v-t$, $a-t$ graphs, 1D kinematics equations |
| `mechanical_energy` | Mechanical Energy | Term 4 | Gravitational potential energy ($E_p = mgh$), kinetic energy ($E_k = \frac{1}{2}mv^2$), total mechanical energy ($E_M = E_p + E_k$), conservation of mechanical energy in isolated systems |

### Paper 2: Chemistry (Batch 2 — 4 Topics)
| Topic ID | Display Label | ATP Term(s) | Core CAPS Content |
|---|---|---|---|
| `matter_materials` | Matter and Materials | Term 2 | Classification of matter (elements, compounds, mixtures), kinetic molecular theory, states of matter, heating & cooling curves |
| `atomic_structure_periodic_table` | Atomic Structure and Periodic Table | Term 2 | Subatomic particles ($Z$, $A$, isotopes, relative atomic mass), Bohr/Aufbau electron configuration ($1s^2 2s^2 \dots$, $Z = 1\text{–}20$), Periodic Table trends (IE, EN, atomic radius) |
| `chemical_bonding` | Chemical Bonding | Term 2 | Ionic, covalent & metallic bonding, Lewis dot diagrams, chemical formulae & Stock-notation naming |
| `chemical_change_stoichiometry` | Chemical Change and Stoichiometry | Term 2–3 | Physical vs chemical change, balancing equations & conservation of mass, aqueous reactions (precipitation/ion-exchange), mole concept ($n = m/M$, $N = nN_A$, $V = nV_m$ at STP, $c = n/V$), percentage composition & empirical formula |

---

## 4. Mandatory Constants & SA DBE SI Notation

- Gravitational acceleration: $g = 9.8\text{ m}\cdot\text{s}^{-2}$
- Speed of light in vacuum: $c = 3.0 \times 10^{8}\text{ m}\cdot\text{s}^{-1}$
- Planck's constant: $h = 6.63 \times 10^{-34}\text{ J}\cdot\text{s}$
- Elementary charge: $q_e = 1.6 \times 10^{-19}\text{ C}$
- Avogadro's constant: $N_A = 6.02 \times 10^{23}\text{ mol}^{-1}$
- Molar gas volume at STP: $V_m = 22.4\text{ dm}^{3}\cdot\text{mol}^{-1}$
- **Notation rules:** Use dot-superscript SI units (`\text{m}\cdot\text{s}^{-1}`, `\text{m}\cdot\text{s}^{-2}`, `\text{J}\cdot\text{s}`, `\text{dm}^{3}\cdot\text{mol}^{-1}`, `\text{mol}\cdot\text{dm}^{-3}`). Never emit raw `1e-5` / `3E8` scientific notation in rendered strings; always format as `$a \times 10^{n}$`.

---

## 5. Strict Grade 11 / 12 Out-of-Scope Guardrails

Questions, answers, memos, and distractors must **never** leak Grade 11 or Grade 12 content:

| Topic | Banned Out-of-Scope Content (Grade 11 / 12) |
|---|---|
| `waves_sound` | Snell's law, refractive index $n = c/v$, diffraction, interference, Doppler effect |
| `electromagnetic_radiation` | Photoelectric effect, work function $W_0$, threshold frequency $f_0$, $E_k(\max)$ |
| `electrostatics` | Coulomb's law $F = kQ_1Q_2/r^2$, electric field strength $E = F/q$ or $E = kQ/r^2$ |
| `electric_circuits` | Internal resistance ($\varepsilon = I(R + r)$), electrical power ($P = VI = I^2R = V^2/R$), kWh electricity cost |
| `mechanics_motion` | 2D vector components ($\sin\theta$, $\cos\theta$), Newton's laws ($F_{\text{net}} = ma$), friction ($\mu_k N$), momentum & impulse, vertical projectile bouncing graphs |
| `mechanical_energy` | Work-Energy Theorem ($W_{\text{net}} = \Delta E_k$), non-conservative work ($W_{nc}$), power ($P = W/\Delta t$) |
| `matter_materials` | Ideal gas law ($pV = nRT$), Boyle's/Charles's laws, intermolecular forces (dipole-dipole, London, hydrogen bonding) |
| `atomic_structure_periodic_table` | Orbital hybridisation, $d$-block/transition metal electron configurations ($Z > 20$) |
| `chemical_bonding` | VSEPR molecular geometry, electronegativity difference bond-polarity calculations ($\Delta\text{EN}$), bond energy $\Delta H$ |
| `chemical_change_stoichiometry` | Gas-law stoichiometry ($pV = nRT$), chemical equilibrium ($K_c$), titration calculations ($c_a V_a / c_b V_b$), pH / acid-base conjugate pairs, redox oxidation numbers, limiting reagent gas-volume equilibrium |
