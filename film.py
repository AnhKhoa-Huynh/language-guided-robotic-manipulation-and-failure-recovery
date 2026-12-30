from run import Bench, trial, json, Path, sys
import subprocess as sp
from world import mj


def capture(w, seed, case, policy, az=136, elev=-24, *, name):
    log = trial(w, seed, case, policy, True)
    ref = json.loads(Path(f"results/{seed}.json").read_text())
    assert log in ref
    cam = mj.MjvCamera()
    mj.mjv_defaultCamera(cam)
    cam.lookat[:] = [0.29, 0, 0.37]
    cam.distance = 1.62
    cam.azimuth = az
    cam.elevation = elev
    with mj.Renderer(w.m, height=540, width=960) as render:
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
            for q in w.frames[::2]:
                w.d.qpos[:] = q
                mj.mj_forward(w.m, w.d)
                render.update_scene(w.d, camera=cam, scene_option=w.opt)
                ff.stdin.write(render.render().tobytes())
        assert ff.returncode == 0
    print(name, len(w.frames[::2]), flush=True)


if __name__ == "__main__":
    w = Bench()
    try:
        for name in sys.argv[1:]:
            capture(w, *json.loads(Path("shots.json").read_text())[name], name=name)
    finally:
        w.cam.close()
