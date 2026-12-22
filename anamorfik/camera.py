"""Kamera pinhole untuk validasi.  Dokumen: bagian 8."""
import numpy as np

from .geometry import homogen


class PinholeCamera:
    """Posisi kamera, titik yang dilihat, sudut pandang vertikal (derajat), ukuran gambar."""

    def __init__(self, position, target, fov_deg=55, size=(1600, 1000)):
        self.pos = np.asarray(position, float)
        self.size = size
        fwd = np.asarray(target, float) - self.pos
        self.fwd = fwd / np.linalg.norm(fwd)
        right = np.cross(self.fwd, (0, 0, 1))
        if np.linalg.norm(right) < 1e-9:
            raise ValueError("kamera tidak boleh menghadap lurus ke atas/bawah")
        self.right = right / np.linalg.norm(right)
        self.up = np.cross(self.right, self.fwd)
        self.f = (size[1] / 2) / np.tan(np.radians(fov_deg) / 2)

        # K: matriks intrinsik 3 x 3: koordinat kamera (x_c, y_c, z_c) -> (kolom, baris, 1) setelah dibagi z_c.
        # Baris dikali -f karena sumbu baris gambar mengarah ke bawah, sedangkan `up` ke atas.
        x_c, y_c, f = size[0] / 2, size[1] / 2, self.f
        self.K = np.array([[f,  0, x_c],
                           [0, -f, y_c],
                           [0,  0,   1]])
        # Rt: matriks ekstrinsik 3 x 4 = [R | -R pos]: (X, 1) dunia -> (x_c, y_c, z_c).
        # Baris R adalah sumbu kamera, jadi x_c = (X - pos).right, y_c = (X - pos).up, z_c = (X - pos).fwd.
        R = np.array([self.right, self.up, self.fwd])
        self.Rt = np.hstack([R, -(R @ self.pos)[:, None]])
        # C: matriks kamera 3 x 4: (X, 1) -> (kolom, baris, 1).  C = K @ [R | -R pos]
        self.C = self.K @ self.Rt

    def project(self, X):
        """Titik dunia (N, 3) -> piksel kamera (N, 2).  Kalikan C, lalu bagi dengan komponen ke-3."""
        p = homogen(np.asarray(X, float)) @ self.C.T
        with np.errstate(divide="ignore", invalid="ignore"):
            return p[:, :2] / p[:, 2:]

    def depth(self, X):
        """Jarak (N,) titik dunia di sepanjang fwd.  <= 0 berarti di belakang kamera."""
        return (np.atleast_2d(X) - self.pos) @ self.fwd

    def horizon_row(self):
        """Baris piksel garis horizon (arah mendatar sejauh tak hingga)."""
        h = self.fwd.copy()
        h[2] = 0
        h /= np.linalg.norm(h)
        return self.size[1] / 2 - self.f * (h @ self.up) / (h @ self.fwd)

    def homography_from(self, wall):
        """Homografi 3 x 3: piksel tekstur wall -> piksel foto."""
        return self.C @ wall.wall_to_world @ np.linalg.inv(wall.wall_to_pixel)
