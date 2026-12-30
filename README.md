# Language-Guided Robotic Manipulation with Autonomous Failure Recovery

Brooklyn Huynh · Franka Panda · MuJoCo simulation

A seven-axis arm sorted two cubes onto colored pads. After each transfer, the adaptive controller parked the arm, measured the scene again and planned the remaining placements. A single failed closure or displaced cube tested whether that feedback changed the outcome.

[MuJoCo demonstration](media/panda-sort.mp4) · [Matched comparison](media/comparison.mp4) · [Technical report](REPORT.md) · [Learning guide](LEARN.md) · [Trial records](results/trials.csv)

[![Panda sorting in MuJoCo](media/panda-sort.png)](media/panda-sort.mp4)

### Direct simulator recordings

[Sorting](media/panda-sort.mp4) · [Object displacement](media/panda-shift.mp4) · [Grasp retry](media/panda-retry.mp4) · [Reversed layout](media/panda-reverse.mp4) · [Side camera](media/panda-side.mp4)

These five silent clips came directly from MuJoCo's offscreen Renderer (EGL) during physics execution. The simulation loop passed the live MjData to the renderer after stepping. The free camera used a display-only model with MuJoCo's built-in checker texture at the table surface, a gradient sky and a hidden tabletop box. The original tabletop remained active for contacts and the controller's RGB camera. No desktop controls, captions, charts or synthetic motion were added. The thumbnail is a decoded frame.

At 500 physics steps per simulated second, recording one frame every 40 steps and encoding at 25 fps gives 2x playback. These are direct offscreen captures, without a desktop window recording. Each run had to match the full corresponding seed 100 log, including observations, commands and final poses.

## Measured results

Across 12 matched seeds, the adaptive controller completed 45/48 actionable trials. Fixed execution and verification with early stopping each completed 24/48. Recovery succeeded on 12/12 interrupted grasps and 9/12 displacements. Three displaced poses failed the IK check. All policies requested clarification on all 12 ambiguous trials per policy. The benchmark used a fixed rule parser to isolate execution effects. The local language model was evaluated separately.

A follow-up with 24 additional runs retried the original coordinates. It recovered every jam and no displacement. The local Qwen classifier scored 1/12 on the initial prompt and 7/12 in an exploratory revision. See the report for the agreement check and limits.

![Trial outcomes](media/outcomes.png)

## Run from the project root

Tested with Python 3.12 on Linux, Git and Mesa EGL. Install the system EGL and OpenGL libraries if unavailable. Use FFmpeg with libx264 and drawtext for video work.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python setup_model.py
export MUJOCO_GL=egl OPENBLAS_NUM_THREADS=1 LP_NUM_THREADS=1
python run.py command "Put red north and blue south."
python run.py 100 shift adaptive
python -m unittest
python verify.py
```

The ZIP includes the model. The Git checkout downloads a pinned snapshot on first setup. Run the commands from a writable directory. The trial CLI takes a seed, a condition and a policy from [config.json](config.json). A command may use two explicit color-direction pairs. A means red north and blue south, B reverses them and C requests clarification. Only use affirmative allocation commands in this closed vocabulary. Negation, sequencing and arbitrary conversation are unsupported.

```mermaid
flowchart TD
    T[Instruction] --> G[Rule parser or local Qwen plus agreement check]
    G -->|Incomplete or conflicting| C[Ask for allocation and stop]
    G -->|A or B| P[Reserve pads and plan unsatisfied transfers]
    R[Overhead RGB] --> O[Mask size and centroid checks]
    O --> P
    P --> I[Workspace and joint checks]
    I --> M[Servo motion and contact grasp]
    M --> V{At goal after return?}
    V -->|No, budget remains| R
    V -->|Yes| D[Check remaining goals]
    D -->|Unfinished| R
    D -->|Complete| S[Stop]
```

## Optional local inference

Use a C++ toolchain for llama-cpp-python. The [model provider](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF) distributes the weights separately.

```bash
CC=gcc CXX=g++ CMAKE_ARGS="-DGGML_NATIVE=OFF -DGGML_AVX2=ON" pip install llama-cpp-python==0.3.16
curl -fL https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/main/qwen2.5-0.5b-instruct-q4_k_m.gguf -o model.gguf
echo '74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db  model.gguf' | sha256sum -c -
python goals.py model.gguf
python prompt_check.py model.gguf  # exploratory second prompt
python run.py command "Put red north and blue south." model.gguf
```

The build flags assume an AVX2 CPU. The model proposes a constrained letter. The command entry point stops for clarification on disagreement with the parser. Omitting the model selects rules explicitly. A missing requested model stops execution.

## Reproduce the study

Use a disposable checkout to preserve the original records. Completed seeds are checkpoints. Move the previous results aside before changing the protocol.

```bash
mv results reference
mkdir results
python run.py batch
python ablation.py
python analysis.py
python goals.py model.gguf  # optional
python film.py panda-sort panda-shift panda-retry panda-reverse panda-side
python film.py clean normal replan retry stale reversed
sh compare.sh
python verify.py
```

The raw JSON includes measured positions, commands, final simulated centers and errors. CSV contains one summary row per episode. The original plain-table clips below used sampled state replay in MuJoCo. The current capture command streams directly from each simulation and checks the record after completion. Use a matching environment for exact floating-point comparisons. The comparison holds the shorter final frame until recovery ends.

| Clip | Seed 100 |
|---|---|
| [Clean](media/clean.mp4) and [normal](media/normal.mp4) | Same two transfers from two cameras |
| [Fixed plan](media/stale.mp4) and [adaptive](media/replan.mp4) | Same displacement after the initial image |
| [Retry](media/retry.mp4) | First closure held open |
| [Reversed](media/reversed.mp4) | Exchanged starting sides |

See [attribution and scope](NOTICE.md) and [license](LICENSE). No hardware was operated.
