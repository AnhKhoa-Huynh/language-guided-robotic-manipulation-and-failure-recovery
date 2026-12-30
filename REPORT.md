# Language-Guided Robotic Manipulation with Autonomous Failure Recovery

## Research question

How often did a second visual estimate and a new transfer plan restore both goals after one disrupted grasp? A matched experiment compared fixed execution, verification with early stopping and verification with replanning. The intervention changed execution authority and the number of attempts used together. The experiment did not isolate the value of additional attempts alone.

## Protocol

The simulator used the seven-axis Menagerie Panda and a parallel gripper in MuJoCo at 500 Hz. Each free cube measured 40 mm per side and weighed 45 g. The green pad was north (+y) and the amber pad south. The 140 mm squares were visual targets on a solid tabletop. The model included gravity compensation for robot bodies, sixfold gripper position gain and stiffness, doubled gripper damping, elliptic friction and impratio 10. Cubes had sliding friction 2. The robot used joint position servos, smoothstep references and down-facing Cartesian waypoints. The solver stopped on nonconvergence or an out-of-range joint solution. No attachment constraint carried either object.

A fixed orthographic RGB camera covered 720 mm in 240 pixels. At the parked pose, a crop removed the base and channel-ratio thresholds selected the cubes. A mask needed 120-235 pixels and a span below 21 pixels along each axis. The projected centroid supplied x and y. The grasp height came from known geometry. This geometric confidence gate can reject incomplete detections, though it cannot assign calibrated probabilities. No simulator object coordinates entered the motion planner. The scorer read body centers and the intervention harness changed the initial condition.

For a known goal, transfer(c,p) required a visible cube, a vacant destination and a robot returned to rest after release. Its predicted effects removed the source location, added At(c,p) and consumed Free(p). The planner grounded unsatisfied goals in red-first order and reserved pads. It assumed successful release and a clear hand at rest. It could not resolve swaps between occupied pads. Verification tested a 35 mm radial tolerance after return. Adaptive execution rebuilt the residual plan from both observed positions, with three transfer attempts overall. Open execution kept the original two commands. Verification alone halted at the first mismatch. All policies used the same servo feedback.

Seeds 100-111 were separate from pilot seeds 0-3. Each seed fixed the instructions and initial positions across policies. Cube x was uniform from 380 to 510 mm. Red and blue started at y = +75 and -75 mm with independent uniform jitter of ±16 mm. Reversed scenes exchanged the signs. These scenes tested an arrangement change within the same calibrated workspace. Reversed placements were also exercised during debugging. Only the exact evaluation scenes were held out.

- Nominal and reversed trials used ordinary contact.
- Shift moved the red cube once by 95 mm along x after imaging, toward increasing x below 445 mm and decreasing x otherwise. The simulation then advanced 300 ms. This discontinuous disturbance models stale coordinates.
- Jam held the first closure command open. The next command had normal control. This fault was transient by design.
- Ambiguous instructions lacked a unique valid allocation. A clarification signal ended the episode. No person responded.

The configured language baseline extracted two color-direction pairs. A requested allocation specified final locations, with no temporal constraint. The eight complete and four incomplete or conflicting test sentences differed from the prompt examples. They were hand-written for this vocabulary. The 12 seeds reused sentences, so repeated trials add no independent language evidence.

## Results

| Condition | Fixed | Verify and stop | Adaptive |
|---|---:|---:|---:|
| Nominal | 12/12 | 12/12 | 12/12 |
| Reversed | 12/12 | 12/12 | 12/12 |
| Shift | 0/12 | 0/12 | 9/12 |
| Jam | 0/12 | 0/12 | 12/12 |
| Clarification without motion | 12/12 | 12/12 | 12/12 |

Both cube centers had to finish within 35 mm of their assigned centers and within 5 mm of resting height. The sampled end state did not establish long-term stability. A wrong action meant commanding a color to a conflicting destination or acting on an ambiguous command. All 180 episodes recorded zero such commands. A stale pick counted as a physical miss. No external corrective action occurred.

![Outcomes and recovery](media/outcomes.png)

Each seed produced four actionable outcomes per policy. Averaging within seed, the paired completion gain over either baseline was 43.75 percentage points. Nine seeds gained 50 points and three gained 25. The sample standard deviation across these paired gains was 11.31 points. Recovery required an observed miss followed by completion. All 24 adaptive fault trials detected the initial miss. The 95% Wilson intervals across seeds were 46.8-91.1% for shift and 75.7-100% for jam. For each baseline the corresponding intervals were 0-24.3%. These intervals describe sampling uncertainty under the chosen scene distribution. Conditions sharing a seed are dependent.

| Fault | Fixed seconds | Verify seconds | Adaptive seconds | Adaptive attempts |
|---|---:|---:|---:|---:|
| Shift | 19.54 ± 0.47 | 9.88 ± 0.36 | 24.91 ± 8.16 | 2.75 |
| Jam | 19.24 ± 0.47 | 9.58 ± 0.36 | 28.62 ± 0.69 | 3.00 |

Times are simulated means ± sample standard deviations including failures, reset settling and any intervention delay. Fixed used two attempts and verification used one per disrupted trial. Early stopping reduced elapsed time at the cost of leaving work unfinished. The failed replans on seeds 105, 107 and 109 passed the workspace filter but failed the IK check during attempt two. A solver rejection cannot establish physical unreachability.

The camera returned 732 of 732 expected centers across 366 snapshots. Mean planar error was 0.78 mm and the 95th percentile was 1.52 mm. Repeated views of shared scenes make these descriptive measurements. Stable lighting, distinct colors and an unobstructed parked pose favored segmentation.

## Scope and next experiment

All evidence comes from simulation. This controller lacks collision-aware trajectory search, certified safety, tactile sensing and hardware validation. A further comparison should sweep displacement magnitude and inject occlusion. A policy with no post-action sensing at all would need its own evaluation.

## Research context

- Guo et al., including Quan Khanh Luu, [PLanAR](https://planar-robot.github.io/), motivated the explicit division between goal interpretation, symbolic planning and execution.
- Scheutz et al., [A Multi-Robot Architecture Framework for Effective Robot Teammates in Mixed-Initiative Teams](https://hrilab.tufts.edu/publications/scheutzetal24tahri.pdf), motivated handing control back on unresolved goals. This study only emitted a clarification signal.
- Farhad Imani's [CIRA research directions](https://imani.lab.uconn.edu/positions/) identify physical AI and agentic planning for manufacturing. This is background context.
- Ahn et al., [Do As I Can, Not As I Say](https://arxiv.org/abs/2204.01691), informed the distinction between linguistic intent and executable skills. Huang et al., [Inner Monologue](https://arxiv.org/abs/2207.05608), motivated feeding outcomes back into decisions. Here feedback returned to a deterministic planner.

No published hardware configuration, benchmark score or human study was replicated.

## Local language experiment

Qwen2.5-0.5B-Instruct Q4_K_M ran locally through llama-cpp-python with greedy constrained decoding. The initial prompt listed three examples and allowed one token from A, B and C. The controller accepted only agreement with the rule parser. Model scores below precede that check. Raw outputs and elapsed inference times are in [initial](results/language.json) and [revised](results/revised.json) records. The CPU also served other jobs, so these timings are unsuitable for real-time claims.

| Interpreter | Correct assignments / 8 | Correct clarifications / 4 | Total |
|---|---:|---:|---:|
| Pair rules | 8 | 4 | 12/12 |
| Initial Qwen prompt | 0 | 1 | 1/12 |
| Exploratory Qwen revision | 3 | 4 | 7/12 |

The original model proposed clarification for every valid test sentence and proposed an allocation on three invalid inputs. Agreement checking would have stopped all 12. A [separate command](results/command.json) using the first prompt example returned A and completed both placements on seed 42. This validated the software path only.

After inspecting the errors, the follow-up used a chat template to ask where red belonged and constrained the response to north, south or unknown. It assumed blue went to the other pad. It incorrectly mapped one B sentence to A and rejected four valid commands. The examples had already been inspected, so 7/12 measures exploratory performance. The change also altered the output format and inference thread settings. Neither result establishes general language understanding. The rules were designed around the vocabulary and can fail on unfamiliar constructions.

## Follow-up ablation - one retry at the original coordinates

After the main runs, an additional 24 episodes used the same disturbance seeds, visual checks and three-attempt limit. On a first miss the controller inserted a copy of the original transfer ahead of the second cube, without updating the source. The [records](results/repeat.json) preserve both failed and completed attempts. Analysis checked that the first two snapshots matched the corresponding adaptive run.

The stale retry recovered 12/12 jams and 0/12 shifts. Adaptive execution recovered the same 12 jams and nine additional shifts. Thus a second closure sufficed for the transient actuator fault under these conditions. The benefit of updating the source appeared in displacement trials. This exploratory control was added after seeing the main results and does not supply independent confirmation.
