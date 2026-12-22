"""Pengecek implementasi. Jalankan:  python cek.py
Setiap langkah memakai contoh angka dari dokumen rangkuman dan latihan.
Kerjakan dari atas ke bawah; langkah berikutnya biasanya butuh langkah sebelumnya.
"""
import traceback

import numpy as np

from anamorfik import homogen, Plane, Wall, Mesh, AnamorphicProjector, PinholeCamera

E = np.array([4.0, 0, 0])
P = np.array([2.0, 1, 3])
LEFT = dict(name="kiri", O=[0, -16, 6], a=[0, 1, 0], b=[0, 0, 1], width=16, height=10)


def step_1_homogen():
    assert np.allclose(homogen([2, 1, 3]), [[2, 1, 3, 1]])
    assert homogen(np.zeros((5, 3))).shape == (5, 4)


def step_2_plane():
    pl = Plane([2, 0, 0], 2)                                   # n harus jadi satuan
    assert np.allclose(pl.n, [1, 0, 0])
    assert np.allclose(pl.pi, [1, 0, 0, -2])
    assert np.allclose(pl.signed_distance([5, 1, 3]), 3)
    assert np.allclose(pl.signed_distance([-1, 0, 0]), -3)


def step_3_wall_basis():
    w = Wall(**LEFT)
    assert np.allclose(w.n, [1, 0, 0]) and np.isclose(w.d, 0), "normal/d dinding kiri salah"
    r = Wall("kanan", O=[0, 0, 6], a=[-1, 0, 0], b=[0, 0, 1], width=16, height=10)
    assert np.allclose(r.n, [0, 1, 0]), "normal dinding kanan harus (0, 1, 0)"
    assert np.allclose(w.to_local_coordinates([[0, -3.37, 11.69]]), [[12.63, 5.69]])
    assert np.allclose(r.to_local_coordinates([[-3, 0, 10]]), [[3, 4]])
    assert w.canvas_size == (1600, 1000)


def step_4_wall_matrices():
    w = Wall(**LEFT)
    X = np.array([[0, -3.37, 11.69]])
    assert np.allclose((homogen(X) @ w.world_to_wall.T)[:, :2], w.to_local_coordinates(X)), "world_to_wall tidak sama dengan to_local_coordinates"
    assert np.allclose(w.wall_to_pixel @ [12.63, 5.69, 1], [1263, 431, 1])
    assert np.allclose(w.world_to_wall @ w.wall_to_world, np.eye(3)), "world_to_wall @ wall_to_world harus identitas"
    assert np.allclose(w.corners()[3], [0, -16, 6])
    assert list(w.contains_uv(np.array([[1, 1], [17, 1], [1, -1]]))) == [True, False, False]


def step_5_matrix_M():
    pr = AnamorphicProjector(E, Plane([1, 0, 0], 0))
    assert np.allclose(pr.e, [4, 0, 0, 1])
    assert np.allclose(pr.M, [[0, 0, 0, 0], [0, 4, 0, 0], [0, 0, 4, 0], [-1, 0, 0, 4]])
    assert np.allclose(pr.M @ pr.e, 0), "ruang null: M e harus 0"
    assert np.linalg.matrix_rank(pr.M) == 3


def step_6_project():
    pr = AnamorphicProjector(E, Plane([1, 0, 0], 0))
    X, valid = pr.project(np.array([[2, 1, 3], [3, 0.5, 1.5], [6, -1, -3]]))
    assert np.allclose(X[0], [0, 2, 6]), "latihan 4.2"
    assert np.allclose(X[1], [0, 2, 6]), "latihan 4.4: titik di sinar yang sama"
    assert list(valid) == [True, True, False], "latihan 4.5: titik di belakang mata harus tidak valid"


def step_7_to_pixels():
    pr = AnamorphicProjector([22, 22, 1.7], Wall(**LEFT))
    px = pr.to_pixels(np.array([[2.4, -0.6, 10.6]]))
    assert np.allclose(px, [[1263.27, 431.02]], atol=0.05), "latihan 4.6 -> 5.2"


def step_8_mesh():
    m = Mesh([[0, 0, 0], [0, 1, 0], [0, 0, 1], [0, 0, 0]], [[0, 1, 2], [0, 3, 3]], [[1, 1, 1]] * 2)
    assert m.triangles().shape == (2, 3, 3)
    n = m.normals()
    assert np.allclose(n[0], [1, 0, 0]), "normal (v1-v0) x (v2-v0)"
    assert np.allclose(n[1], 0) and not np.isnan(n).any(), "segitiga luas nol -> normal 0"
    assert np.allclose(m.centers()[0], [0, 1 / 3, 1 / 3])
    b = Mesh.sphere([0, 0, 0], 1, (1, 1, 1)).fit_to([5, 5, 5], 4)
    assert np.allclose(b.V.min(0), [3, 3, 3]) and np.allclose(b.V.max(0), [7, 7, 7])


def step_9_render_texture():
    pr = AnamorphicProjector([22, 22, 1.7], Wall(**LEFT))
    ball = Mesh.sphere([2.4, 2.4, 10.6], 3.0, (255, 140, 40))
    img = pr.render_texture(ball, light_dir=[1, 0.4, 2])
    assert img.size == (1600, 1000)
    colored = (np.asarray(img).sum(axis=2) > 100).mean()
    assert 0.05 < colored < 0.6, f"porsi piksel berwarna {colored:.2f} terlihat tidak wajar"


def step_10_camera():
    cam = PinholeCamera([0, -10, 0], [0, 0, 0], fov_deg=90, size=(200, 100))
    assert np.allclose(cam.fwd, [0, 1, 0]) and np.allclose(cam.right, [1, 0, 0])
    assert np.allclose(cam.up, [0, 0, 1]) and np.isclose(cam.f, 50)
    assert np.allclose(cam.project([[0, 0, 0]]), [[100, 50]]), "titik target harus di tengah"
    assert np.allclose(cam.project([[10, 0, 0]]), [[150, 50]])


def step_11_validasi():
    wall = Wall(**LEFT)
    pr = AnamorphicProjector([22, 22, 1.7], wall)
    pts = Mesh.sphere([2.4, 2.4, 10.6], 3.0, (1, 1, 1)).V[::7]
    X, valid = pr.project(pts)
    on = valid & wall.contains_uv((homogen(X) @ wall.world_to_wall.T)[:, :2])
    eye = PinholeCamera([22, 22, 1.7], [-2, -2, 11])
    side = PinholeCamera([30, 4, 1.7], [-2, -2, 11])
    e_eye = np.linalg.norm(eye.project(X[on]) - eye.project(pts[on]), axis=1).mean()
    e_side = np.linalg.norm(side.project(X[on]) - side.project(pts[on]), axis=1).mean()
    assert e_eye < 1e-6, f"dari sweet spot error harus 0, dapat {e_eye}"
    assert e_side > 10, "dari samping error harus besar"


if __name__ == "__main__":
    steps = [(k, v) for k, v in globals().items() if k.startswith("step_")]
    for name, fn in steps:
        label = name.replace("step_", "").replace("_", " ", 1)
        try:
            fn()
            print(f"[OK]    {label}")
        except NotImplementedError:
            print(f"[BELUM] {label}")
        except AssertionError as err:
            print(f"[SALAH] {label}: {err}")
        except Exception as err:
            print(f"[ERROR] {label}: {type(err).__name__}: {err}")
            traceback.print_exc(limit=1)
