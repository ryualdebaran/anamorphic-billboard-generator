import numpy as np
from PIL import Image, ImageDraw

from .geometry import *


class AnamorphicProjector:
    """Mata penonton E + satu Wall."""

    def __init__(self, eye, wall):
        self.E = np.asarray(eye, float)
        self.wall = wall

    @property
    def e(self):
        """Mata dalam koordinat homogen (E, 1)."""
        return homogen(self.E)[0]

    @property
    def M(self):
        """M = (pi^T e) I - e pi^T   (4 x 4).
        Contoh: E = (4, 0, 0), dinding x = 0 ->
            [[ 0, 0, 0, 0],
             [ 0, 4, 0, 0],
             [ 0, 0, 4, 0],
             [-1, 0, 0, 4]]
        Petunjuk: np.eye(4), np.outer(e, pi)
        """
        pi, e = self.wall.pi, self.e
        return (pi @ e) * np.eye(4) - np.outer(e, pi)

    def project(self, P):
        """Titik objek (N, 3) -> (X (N, 3) di dinding, valid (N,) boolean).
        Langkah: homogen -> kalikan M -> w = komponen ke-4 -> valid = w > 0 -> bagi dengan w.
        Contoh: P = (2, 1, 3) -> X = (0, 2, 6), valid = True
        """
        X = homogen(P) @ self.M.T
        W = X[:, 3]
        valid = W > 0
        with np.errstate(divide="ignore", invalid="ignore"):
            X = X[:, :3] / W[:, None]
        return X, valid

    def to_pixels(self, P):
        """Titik objek (N, 3) -> piksel (N, 2):
        piksel = wall_to_pixel @ world_to_wall @ M @ p  (M dulu, lalu world_to_wall, lalu wall_to_pixel).
        Jangan lupa: hasilnya (kolom, baris, w) -> bagi dua komponen pertama dengan w.
        """
        # TODO
        px = homogen(P) @ (self.wall.wall_to_pixel @ self.wall.world_to_wall @ self.M).T
        W = px[:, 2]
        with np.errstate(divide="ignore", invalid="ignore"):
            return px[:, :2] / W[:, None]

    def render_texture(self, mesh, light_dir, background=(8, 10, 18)):
        """Gambar konten layar untuk dinding ini.  Kembalikan PIL.Image."""
        img = Image.new("RGB", self.wall.canvas_size, background)
        draw = ImageDraw.Draw(img)

        # TODO 1: normalisasi light_dir jadi vektor satuan L.
        # TODO 2: ambil normals, centers, triangles dari mesh.
        # TODO 3: culling -> facing[i] = normal_i . (E - center_i) > 0
        # TODO 4: shading -> k[i] = 0.3 + 0.7 * max(0, normal_i . L)
        # TODO 5: painter  -> urutan indeks face dari jarak ke E TERBESAR ke terkecil
        # TODO 6: untuk setiap face sesuai urutan:
        #           - lewati kalau tidak facing
        #           - lewati kalau ada titik sudut yang tidak valid (pakai self.project)
        #           - px = self.to_pixels(segitiga)
        #           - warna = mesh.colors[i] * k[i]  (jadikan tuple int)
        #           - draw.polygon([tuple(p) for p in px], fill=warna, outline=warna)
        raise NotImplementedError
        return img
