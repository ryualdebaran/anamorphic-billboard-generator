import numpy as np


def homogen(P):
    """Ubah titik ke koordinat homogen: tambahkan angka 1 di akhir.

    P bisa satu titik (3,) atau banyak titik (N, 3). Selalu kembalikan (N, 4).
    Contoh: (2, 1, 3) -> [[2, 1, 3, 1]]
    """
    P = np.atleast_2d(P)
    return np.hstack((P, np.ones((len(P),1))))

class Plane:
    """Bidang n . X = d"""

    def __init__(self, n, d):
        n = np.asarray(n, float)
        self.n = n / np.linalg.norm(n)
        self.d = float(d)

    @property
    def pi(self):
        """Bidang sebagai vektor homogen (n, -d)"""
        return np.append(self.n, -self.d)

    def signed_distance(self, P):
        """Jarak bertanda n . P - d.  Positif = di depan dinding (sisi yang ditunjuk n)."""
        return P @ self.n - self.d


class Wall(Plane):
    """Layar LED: bidang + pojok kiri bawah O + arah kanan a + arah atas b
    (dilihat penonton)."""

    def __init__(self, name, O, a, b, width, height, px_per_m=100):
        a, b = np.asarray(a, float), np.asarray(b, float)
        # semua matriks dinding mengandaikan a, b ortonormal
        if not np.allclose([a @ a, b @ b, a @ b], [1, 1, 0]):
            raise ValueError(f"dinding {name}: a dan b harus vektor satuan yang saling tegak lurus")
        # hitung normal n = a x b (cross product) -> menghadap penonton.
        n = np.cross(a, b)
        # hitung d supaya O ada di bidang (ingat n . O = d).
        d = n @ O

        super().__init__(n,d)
        self.name     = name
        self.origin   = np.asarray(O, float)
        self.right    = np.asarray(a, float)
        self.up       = np.asarray(b, float)
        self.width    = width
        self.height   = height
        self.px_per_m = px_per_m

    def to_local_coordinates(self, X):
        """Dunia -> dinding:  u = (X - O) . a,  v = (X - O) . b"""
        D = np.atleast_2d(X) - self.origin
        return np.column_stack((D @ self.right, D @ self.up))

    @property
    def world_to_wall(self):
        """Matriks 3 x 4 yang sama dengan to_local_coordinates, tapi bentuk homogen: (X, 1) -> (u, v, 1).
        Baris 1: (a, -a.O)   Baris 2: (b, -b.O)   Baris 3: (0, 0, 0, 1)
        """
        a, b, O = self.right, self.up, self.origin
        return np.array([[*a, -a @ O],
                         [*b, -b @ O],
                         [0, 0, 0, 1]])

    @property
    def wall_to_pixel(self):
        """(u, v, 1) meter -> (kolom, baris, 1) piksel.
        kolom = s u,  baris = s (H - v)   (s = px_per_m, H = height)
        """
        s, H = self.px_per_m, self.height
        return np.array([[s,  0, 0],
                         [0, -s, s * H],
                         [0,  0, 1]])

    @property
    def wall_to_world(self):
        """Matriks kebalikan world_to_wall untuk titik di dinding: (u, v, 1) -> (X, 1).
        Kolom: (a, 0), (b, 0), (O, 1).
        """
        return np.array([[*self.right,  0],
                         [*self.up,     0],
                         [*self.origin, 1]]).T

    @property
    def canvas_size(self):
        """Ukuran gambar tekstur dalam piksel: (lebar, tinggi)."""
        return round(self.width * self.px_per_m), round(self.height * self.px_per_m)

    def to_pixels(self, X):
        """Titik dunia di dinding (N, 3) -> piksel tekstur (N, 2)."""
        uv1 = homogen(self.to_local_coordinates(X))
        return (uv1 @ self.wall_to_pixel.T)[:, :2]

    def corners(self):
        """Empat sudut layar (3D): kiri atas, kanan atas, kanan bawah, kiri bawah."""
        O, W, H = self.origin, self.width, self.height
        right, up = self.right, self.up
        tl = O + H * up
        tr = O + W * right + H * up
        br = O + W * right
        bl = O
        return tl, tr, br, bl

    def contains_uv(self, uv):
        """Array boolean: True kalau 0 <= u <= width dan 0 <= v <= height."""
        u, v = np.asarray(uv).T
        return (0 <= u) & (u <= self.width) & (0 <= v) & (v <= self.height)