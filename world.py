from pathlib import Path
import numpy as np
import mujoco as mj

pads = {"north": np.array([0.44, 0.235]), "south": np.array([0.44, -0.235])}
colors = {"red": ".94 .09 .045", "blue": ".035 .16 .96"}
home = np.array([0, -0.94, 0, -2.15, 0, 1.21, 0.7854])


def model(viewer=False):
    xml = (
        Path("panda/panda.xml")
        .read_text()
        .replace('meshdir="assets"', 'meshdir="panda/assets"')
    )
    xml = xml[: xml.index("<keyframe>")] + xml[xml.index("<contact>") :]
    xml = xml.replace(
        "<option",
        '<visual><global offwidth="960" offheight="540"/><quality offsamples="2" shadowsize="1024"/></visual><option cone="elliptic" impratio="10"',
    )
    scene = """
 <camera name="eye" pos=".45 0 1.2" orthographic="true" fovy=".72"/>
 <geom type="plane" size="3 3 .1" pos="0 0 -.052" rgba=".12 .18 .24 1"/>
 <geom type="box" pos=".29 0 -.025" size=".55 .47 .025" rgba=".72 .75 .73 1"/>
 <light pos=".4 -.6 1.6" dir="0 .35 -1" diffuse=".6 .6 .6"/>
 """
    for (x, y), shade in zip(pads.values(), [".14 .46 .42", ".78 .48 .12"]):
        scene += f'<geom type="box" size=".07 .07 .0005" pos="{x} {y} 0" rgba="{shade} 1" contype="0" conaffinity="0"/>'
    for c, rgb in colors.items():
        scene += f'<body name="{c}"><freejoint/><geom type="box" size=".02 .02 .02" mass=".045" friction="2 .01 .001" solref=".005 1" rgba="{rgb} 1"/></body>'
    if viewer:
        # Display-only model. Render the tabletop as a continuous checker plane.
        xml = xml.replace(
            "<asset>",
            """<asset>
        <texture type="skybox" builtin="gradient" rgb1=".3 .5 .7" rgb2="0 0 0" width="512" height="3072"/>
        <texture type="2d" name="grid" builtin="checker" mark="edge" rgb1=".2 .3 .4" rgb2=".1 .2 .3" markrgb=".8 .8 .8" width="512" height="512"/>
        <material name="floor" texture="grid" texuniform="true" texrepeat="5 5" reflectance=".15"/>""",
        )
        scene = scene.replace(
            'size="3 3 .1" pos="0 0 -.052" rgba=".12 .18 .24 1"',
            'size="0 0 .1" material="floor"',
        ).replace('rgba=".72 .75 .73 1"', 'rgba="0 0 0 0"')
    m = mj.MjModel.from_xml_string(xml.replace("</worldbody>", scene + "</worldbody>"))
    m.body_gravcomp[1 : m.body("red").id] = 1
    m.actuator_gainprm[7, 0] *= 6
    m.actuator_biasprm[7, 1:3] *= [6, 2]
    return m


class Bench:
    def __init__(self):
        self.m = model()
        self.cam = mj.Renderer(self.m, height=240, width=240)
        self.opt = mj.MjvOption()
        self.opt.geomgroup[3] = 0
        self.k = mj.MjData(self.m)

    def reset(self, seed, novel=False, record=False):
        self.frames = record if callable(record) else ([] if record else None)
        self.d = d = mj.MjData(self.m)
        d.qpos[:7] = d.ctrl[:7] = home
        d.qpos[7:9] = 0.04
        d.ctrl[7] = 255
        rng = np.random.default_rng(seed)
        for i, y in enumerate([0.075, -0.075]):
            d.qpos[9 + 7 * i : 12 + 7 * i] = [
                rng.uniform(0.38, 0.51),
                (-y if novel else y) + rng.uniform(-0.016, 0.016),
                0.021,
            ]
        self.step(100)

    def step(self, n):
        if self.frames is None:
            mj.mj_step(self.m, self.d, nstep=n)
            return
        for _ in range(n):
            mj.mj_step(self.m, self.d)
            if round(self.d.time * 500) % 20 == 0:
                if callable(self.frames):
                    self.frames(self.d)
                else:
                    self.frames.append(self.d.qpos.copy())

    def observe(self):
        self.cam.update_scene(self.d, camera="eye", scene_option=self.opt)
        r, g, b = self.cam.render().astype(float).transpose(2, 0, 1)
        out = {}
        for c, mask in zip(
            colors,
            [
                (r > 2 * g) & (r > 2 * b) & (r > 65),
                (b > 1.5 * r) & (b > 1.22 * g) & (b > 65),
            ],
        ):
            mask[:, :52] = False
            y, x = np.where(mask)
            if 120 <= len(x) <= 235 and max(np.ptp(x), np.ptp(y)) < 21:
                out[c] = np.array(
                    [0.45 + (x.mean() - 119.5) * 0.003, (119.5 - y.mean()) * 0.003]
                )
        return out

    def ik(self, target):
        k = self.k
        k.qpos[:7] = self.d.ctrl[:7]
        J = np.zeros((6, self.m.nv))
        h = k.body("hand")
        for _ in range(50):
            mj.mj_forward(self.m, k)
            e = np.empty(6)
            e[:3] = target - h.xpos
            mj.mju_subQuat(e[3:], np.array([0.0, 1, 0, 0]), h.xquat)
            e[3:] = h.xmat.reshape(3, 3) @ e[3:]
            if np.linalg.norm(e) < 0.0001 and np.all(
                (k.qpos[:7] > self.m.jnt_range[:7, 0])
                & (k.qpos[:7] < self.m.jnt_range[:7, 1])
            ):
                return k.qpos[:7].copy()
            mj.mj_jacBody(self.m, k, J[:3], J[3:], h.id)
            A = J[:, :7]
            k.qpos[:7] += np.clip(
                A.T @ np.linalg.solve(A @ A.T + 0.001 * np.eye(6), e), -0.15, 0.15
            )
        raise ValueError(target)

    def move(self, q):
        a = self.d.ctrl[:7].copy()
        n = max(35, int(max(abs(q - a)) * 55))
        for t in np.linspace(0, 1, n):
            self.d.ctrl[:7] = a + (q - a) * t * t * (3 - 2 * t)
            self.step(10)
        self.step(140)

    def transfer(self, src, dst, jam=False):
        for xy, z in [(src, 0.255), (src, 0.124)]:
            self.move(self.ik([*xy, z]))
        self.d.ctrl[7] = 255 if jam else 0
        self.step(200)
        for xy, z in [(src, 0.255), (dst, 0.255), (dst, 0.131)]:
            self.move(self.ik([*xy, z]))
        self.d.ctrl[7] = 255
        self.step(200)
        self.move(self.ik([*dst, 0.255]))
        self.move(home)
