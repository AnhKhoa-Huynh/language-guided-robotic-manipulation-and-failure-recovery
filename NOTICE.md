The Panda model, meshes and accompanying upstream documentation are from [Google DeepMind MuJoCo Menagerie](https://github.com/google-deepmind/mujoco_menagerie/tree/main/franka_emika_panda), via the [pinned model snapshot](https://github.com/AnhKhoa-Huynh/robot-arm-system-identification-control/tree/0c17a4c3f8650d1e95e668928ce01f23bebfc0a8/panda). The setup script checks every file against MODEL.sha256. The included Apache 2.0 model license remains in panda/LICENSE. The simulation changes the scene and controller in memory. No controller source was copied from the earlier project.

The optional local classifier uses [Qwen2.5-0.5B-Instruct-GGUF](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF). Weights are distributed separately by the model provider.

Project code, experimental runs and documentation were produced with Codex. Videos were rendered from MuJoCo states. The accompanying license applies to original project material.
