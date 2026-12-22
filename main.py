"""Scene contoh: bola di depan layar L, dua tekstur, dua foto (dari samping dan dari sweet spot)."""
from pathlib import Path

import numpy as np

from anamorfik import (Wall, Mesh, AnamorphicProjector, PinholeCamera, render_texture, photograph,
                       draw_outline, reprojection_error)

OUT = Path("output")
Z0 = 6.0                     # layar mulai 6 m dari tanah
E = [22.0, 22.0, 1.7]        # mata penonton (sweet spot)
LIGHT = [1, 0.4, 2]


def main():
    OUT.mkdir(exist_ok=True)

    # Scene: gedung di x <= 0, y <= 0; layar 16 m x 10 m
    left = Wall("kiri", O=[0, -16, Z0], a=[0, 1, 0], b=[0, 0, 1], width=16, height=10)
    right = Wall("kanan", O=[0, 0, Z0], a=[-1, 0, 0], b=[0, 0, 1], width=16, height=10)
    building = Mesh.box([-20, -20, 0], [0, 0, Z0 + 14], (120, 118, 112))
    ball = Mesh.sphere(center=[2.4, 2.4, Z0 + 4.0], r=3.0, color=(255, 140, 40))
    # ball = Mesh.from_obj("kucing.obj", (255, 140, 40)).fit_to([2.4, 2.4, Z0 + 4.6], 6.0)

    projectors = [AnamorphicProjector(E, w) for w in (left, right)]
    textures = []
    for pr in projectors:
        tex = render_texture(pr, ball, LIGHT)
        tex.save(OUT / f"tekstur_{pr.wall.name}.png")
        textures.append((pr.wall, tex))

    # Buat gambar
    target = [-2, -2, Z0 + 5]
    cameras = {"penonton": PinholeCamera(E, target),
               "samping": PinholeCamera([30, 4, 1.7], target)}
    for name, cam in cameras.items():
        photograph(cam, textures, LIGHT, building, bezel=(0,0,0)).save(OUT / f"dari_{name}.png")

    # Ilusi hanya kelihatan dari E: geser kamera ke samping, bandingkan kontur bola asli (cyan) dengan gambar di dinding
    side = np.array([1.0, -1.0, 0]) / np.sqrt(2)
    print("geser (m) | reprojection error (px): rata-rata  maks")
    for shift in (0, 1, 3, 6):
        cam = PinholeCamera(np.asarray(E) + shift * side, target)
        err = reprojection_error(cam, projectors, ball)
        print(f"{shift:10} | {np.nanmean(err):10.2f}  {np.nanmax(err):10.2f}")
        if shift == 0:
            assert np.nanmax(err) < 1e-6, "dari sweet spot error harus 0"
        img = photograph(cam, textures, LIGHT, building, bezel=None)
        draw_outline(img, cam, ball).save(OUT / f"geser_{shift}m.png")


if __name__ == "__main__":
    main()
