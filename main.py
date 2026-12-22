"""Adegan contoh: bola di depan layar L, dua tekstur, dua foto validasi, error numerik."""
from pathlib import Path

import numpy as np

from anamorfik import Wall, Mesh, AnamorphicProjector, PinholeCamera, homogen

OUT = Path("output")
OUT.mkdir(exist_ok=True)

# --- Adegan: gedung di x <= 0, y <= 0; layar 16 m x 10 m di sudutnya, mulai 6 m dari tanah
Z0 = 6.0
left = Wall("kiri", O=[0, -16, Z0], a=[0, 1, 0], b=[0, 0, 1], width=16, height=10)
right = Wall("kanan", O=[0, 0, Z0], a=[-1, 0, 0], b=[0, 0, 1], width=16, height=10)
E = [22.0, 22.0, 1.7]                                       # mata penonton (sweet spot)
ball = Mesh.sphere(center=[2.4, 2.4, Z0 + 4.6], r=3.0, color=(255, 140, 40))
# ball = Mesh.from_obj("kucing.obj", (255, 140, 40)).fit_to([2.4, 2.4, Z0 + 4.6], 6.0)

# --- 1. Tekstur: satu projector per dinding, mata yang sama
projectors = [AnamorphicProjector(E, w) for w in (left, right)]
textures = []
for pr in projectors:
    tex = pr.render_texture(ball, light_dir=[1, 0.4, 2])
    tex.save(OUT / f"tekstur_{pr.wall.name}.png")
    textures.append((pr.wall, tex))

# --- 2. Sifat M
M = projectors[0].M
print("rank M =", np.linalg.matrix_rank(M), "| M e =", np.round(M @ projectors[0].e, 9))

# --- 3. Validasi visual
target = [-2, -2, Z0 + 5]
cameras = {"penonton": PinholeCamera(E, target),
           "samping": PinholeCamera([30, 4, 1.7], target)}
for name, cam in cameras.items():
    cam.photograph(textures).save(OUT / f"dari_{name}.png")

# --- 4. Validasi numerik: titik di dinding vs titik asli, dilihat kamera
pts = ball.V[::7]
for name, cam in cameras.items():
    errs = []
    for pr in projectors:
        X, valid = pr.project(pts)
        uv = (homogen(X) @ pr.wall.world_to_wall.T)[:, :2]
        on = valid & pr.wall.contains_uv(uv)
        errs.append(np.linalg.norm(cam.project(X[on]) - cam.project(pts[on]), axis=1))
    print(f"error dari {name:8s}: rata-rata {np.concatenate(errs).mean():.6f} px")
