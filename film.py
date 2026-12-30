from run import Bench, trial, json, Path, sys
import subprocess as sp
from world import mj, model


def capture(w, seed, case, policy, az=136, elev=-24, *, name):
    ref = json.loads(Path(f"results/{seed}.json").read_text())
    cam = mj.MjvCamera()
    mj.mjv_defaultCamera(cam)
    cam.lookat[:] = [0.29, 0, 0.37]
    cam.distance = 1.62
    cam.azimuth = az
    cam.elevation = elev
    scene = model(viewer=True) if name.startswith("panda-") else w.m
    frames = 0
    with mj.Renderer(scene, height=540, width=960) as render:
        with sp.Popen(
            [
                "ffmpeg",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "rawvideo",
                "-pix_fmt",
                "rgb24",
                "-s",
                "960x540",
                "-r",
                "25",
                "-i",
                "-",
                "-threads",
                "2",
                "-preset",
                "veryfast",
                "-crf",
                "17",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                f"media/{name}.mp4",
            ],
            stdin=sp.PIPE,
        ) as ff:

            def stream(data):
                nonlocal frames
                frames += 1
                if frames % 2:
                    render.update_scene(data, camera=cam, scene_option=w.opt)
                    ff.stdin.write(render.render().tobytes())

            log = trial(w, seed, case, policy, stream)
        assert ff.returncode == 0 and log in ref
    print(name, (frames + 1) // 2, flush=True)


if __name__ == "__main__":
    w = Bench()
    try:
        for name in sys.argv[1:]:
            capture(w, *json.loads(Path("shots.json").read_text())[name], name=name)
    finally:
        w.cam.close()
