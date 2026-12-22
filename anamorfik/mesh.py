import numpy as np
import trimesh


class Mesh:
    """Mesh segitiga: vertex V (N, 3), face F (M, 3) indeks ke V, warna per face (M, 3)."""

    def __init__(self, V, F, colors):
        self.V, self.F = np.asarray(V, float), np.asarray(F, int)
        self.colors = np.asarray(colors, float)

    @classmethod
    def sphere(cls, center, r, color, n_lat=32, n_lon=64):
        th = np.linspace(0, np.pi, n_lat + 1)
        ph = np.linspace(0, 2 * np.pi, n_lon + 1)[:-1]
        V = [np.asarray(center) + r * np.array([np.sin(t) * np.cos(p),
                                                np.sin(t) * np.sin(p), np.cos(t)])
             for t in th for p in ph]
        idx = lambda i, j: i * n_lon + j % n_lon
        F = []
        for i in range(n_lat):
            for j in range(n_lon):
                a, b, c, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
                F += [[a, b, c], [a, c, d]]
        return cls(V, F, np.tile(color, (len(F), 1)))

    @classmethod
    def box(cls, lo, hi, color):
        """Balok sejajar sumbu [lo, hi], normal menghadap keluar."""
        corners = np.array([lo, hi], float)
        # vertex ke-(4x + 2y + z): tiap bit memilih lo/hi pada sumbu itu
        V = [[corners[x, 0], corners[y, 1], corners[z, 2]] for x in (0, 1) for y in (0, 1) for z in (0, 1)]
        quads = [[0, 1, 3, 2], [4, 6, 7, 5],   # -x, +x
                 [0, 4, 5, 1], [2, 3, 7, 6],   # -y, +y
                 [0, 2, 6, 4], [1, 5, 7, 3]]   # -z, +z
        F = [t for a, b, c, d in quads for t in ([a, b, c], [a, c, d])]
        return cls(V, F, np.tile(color, (len(F), 1)))

    @classmethod
    def from_obj(cls, path, color):
        tm = trimesh.load(path, force="mesh")
        return cls(tm.vertices, tm.faces, np.tile(color, (len(tm.faces), 1)))

    def fit_to(self, center, size):
        """Geser dan skalakan: pusat bounding box ke center, ukuran terbesar = size meter.
        Kembalikan self supaya bisa ditulis berantai.
        """
        lo, hi = self.V.min(0), self.V.max(0)
        self.V = (self.V - (lo + hi) / 2) * (size / (hi - lo).max()) + np.asarray(center, float)
        return self

    def triangles(self):
        """Koordinat vertex tiap segitiga (M, 3, 3)."""
        return self.V[self.F]

    def normals(self):
        """Normal satuan (M, 3): (v1 - v0) x (v2 - v0).  Segitiga luas nol -> 0."""
        t = self.triangles()
        n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        length = np.linalg.norm(n, axis=1, keepdims=True)
        return np.divide(n, length, out=np.zeros_like(n), where=length > 0)

    def centers(self):
        """Titik pusat tiap segitiga (M, 3)."""
        return self.triangles().mean(axis=1)
