"""Objek 3D: vertex + face + warna.  Dokumen: bagian 7 dan 10."""
import numpy as np


class Mesh:
    """V: vertex (N, 3)   F: face (M, 3) indeks vertex mulai 0   colors: warna per face (M, 3)."""

    def __init__(self, V, F, colors):
        self.V = np.asarray(V, float)
        self.F = np.asarray(F, int)
        self.colors = np.asarray(colors, float)

    @classmethod
    def sphere(cls, center, r, color, n_lat=32, n_lon=64):
        """Bola dari rumus koordinat bola (sudah jadi, bukan inti makalah)."""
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
    def from_obj(cls, path, color):
        """Baca file .obj (dokumen bagian 10).
        - baris 'v x y z'  -> vertex
        - baris 'f i j k ...' -> face; ambil angka sebelum '/', indeks mulai 1,
          indeks negatif = dari akhir, poligon > 3 dipecah pola kipas.
        """
        # TODO
        raise NotImplementedError

    def fit_to(self, center, size):
        """Geser dan skalakan: pusat bounding box ke center, ukuran terbesar = size meter.
        Kembalikan self supaya bisa ditulis berantai.
        """
        # TODO
        raise NotImplementedError

    def triangles(self):
        """Koordinat 3 titik sudut setiap face: array (M, 3, 3).  Petunjuk: self.V[self.F]"""
        # TODO
        raise NotImplementedError

    def normals(self):
        """Normal satuan setiap face: cross product (v1 - v0) x (v2 - v0), lalu dinormalisasi.
        Hati-hati: segitiga berluas nol (di kutub bola) -> beri normal (0, 0, 0), jangan bagi nol.
        """
        # TODO
        raise NotImplementedError

    def centers(self):
        """Titik pusat setiap face (rata-rata 3 titik sudut): array (M, 3)."""
        # TODO
        raise NotImplementedError
