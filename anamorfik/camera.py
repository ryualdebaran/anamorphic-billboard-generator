"""Kamera pinhole untuk validasi.  Dokumen: bagian 8."""
import numpy as np
from PIL import Image, ImageDraw

from .geometry import homogen


class PinholeCamera:
    """Posisi kamera, titik yang dilihat, sudut pandang vertikal (derajat), ukuran gambar."""

    def __init__(self, position, target, fov_deg=55, size=(1600, 1000)):
        self.pos = np.asarray(position, float)
        self.size = size
        # TODO 1: fwd   = arah dari pos ke target, dinormalisasi
        # TODO 2: right = fwd x (0, 0, 1), dinormalisasi
        # TODO 3: up    = right x fwd
        # TODO 4: f (focal length dalam piksel) = (tinggi_gambar / 2) / tan(fov/2)
        raise NotImplementedError

    @property
    def C(self):
        """Matriks kamera 3 x 4: (X, 1) -> (kolom, baris, 1)   (sudah jadi).
        Isinya sama dengan: d = X - pos;  x_c = d.right, y_c = d.up, z_c = d.fwd;
        kolom = cx + f x_c / z_c,  baris = cy - f y_c / z_c.
        """
        cx, cy, f = self.size[0] / 2, self.size[1] / 2, self.f
        R = np.array([f * self.right + cx * self.fwd,
                      -f * self.up + cy * self.fwd,
                      self.fwd])
        return np.hstack([R, -(R @ self.pos)[:, None]])

    def project(self, X):
        """Titik dunia (N, 3) -> piksel kamera (N, 2).  Kalikan C, lalu bagi dengan komponen ke-3."""
        # TODO
        raise NotImplementedError

    def photograph(self, walls_with_textures, sky=(150, 185, 220), ground=(95, 95, 90)):
        """Foto gedung yang layarnya menampilkan tekstur (sudah jadi: boilerplate Pillow).
        Hanya memakai PNG tekstur, bukan objek asli -> uji yang jujur.
        """
        img = Image.new("RGBA", self.size, ground + (255,))
        draw = ImageDraw.Draw(img)
        h = self.fwd.copy()
        h[2] = 0
        h /= np.linalg.norm(h)
        y_hor = self.size[1] / 2 - self.f * (h @ self.up) / (h @ self.fwd)   # cakrawala
        draw.rectangle([0, 0, self.size[0], y_hor], fill=sky)
        for wall, tex in walls_with_textures:
            # Homografi tekstur -> foto = C wall_to_world wall_to_pixel^-1 ; Pillow butuh arah sebaliknya (foto -> tekstur)
            H = self.C @ wall.wall_to_world @ np.linalg.inv(wall.wall_to_pixel)
            Hinv = np.linalg.inv(H)
            Hinv /= Hinv[2, 2]
            warped = tex.convert("RGBA").transform(self.size, Image.PERSPECTIVE,
                                                   Hinv.flatten()[:8], Image.BICUBIC)
            img.alpha_composite(warped)
            draw.polygon([tuple(p) for p in self.project(wall.corners())],
                         outline=(220, 220, 225))
        return img.convert("RGB")
