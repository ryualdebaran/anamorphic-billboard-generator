"""Bidang dan dinding.  Dokumen: bagian 1 (Bidang) dan bagian 6 (Sistem koordinat).
Latihan: 2.1, 5.1-5.3.
"""
import numpy as np


def homogen(P):
    """Ubah titik ke koordinat homogen: tambahkan angka 1 di akhir.

    P bisa satu titik (3,) atau banyak titik (N, 3). Selalu kembalikan (N, 4).
    Contoh: (2, 1, 3) -> [[2, 1, 3, 1]]
    Petunjuk: np.atleast_2d, np.hstack, np.ones
    """
    # TODO
    raise NotImplementedError


class Plane:
    """Bidang n . X = d."""

    def __init__(self, n, d):
        # TODO: simpan n sebagai vektor SATUAN (bagi dengan panjangnya) dan d sebagai float
        raise NotImplementedError

    @property
    def pi(self):
        """Bidang sebagai vektor homogen (n, -d). Dokumen bagian 4.
        Contoh: dinding x = 0 -> (1, 0, 0, 0)
        """
        # TODO
        raise NotImplementedError

    def signed_distance(self, P):
        """Jarak bertanda n . P - d.  Positif = di depan dinding (sisi yang ditunjuk n).
        Contoh: dinding x = 2, P = (5, 1, 3) -> 3
        """
        # TODO
        raise NotImplementedError


class Wall(Plane):
    """Layar LED: bidang + pojok kiri bawah O + arah kanan a + arah atas b (dilihat penonton)."""

    def __init__(self, name, O, a, b, width, height, px_per_m=100):
        # TODO 1: hitung normal n = a x b (cross product) -> menghadap penonton.
        # TODO 2: hitung d supaya O ada di bidang (ingat n . O = d).
        # TODO 3: panggil super().__init__(n, d).
        # TODO 4: simpan name, O, a, b, width, height, px_per_m sebagai atribut.
        raise NotImplementedError

    def to_uv(self, X):
        """Dunia -> dinding:  u = (X - O) . a,  v = (X - O) . b.  Kembalikan array (N, 2).
        Contoh dinding kiri, X = (0, -3.37, 11.69) -> (12.63, 5.69)
        """
        # TODO
        raise NotImplementedError

    @property
    def W(self):
        """Matriks 3 x 4 yang sama dengan to_uv, tapi bentuk homogen: (X, 1) -> (u, v, 1).
        Baris 1: (a, -a.O)   Baris 2: (b, -b.O)   Baris 3: (0, 0, 0, 1)
        """
        # TODO
        raise NotImplementedError

    @property
    def S(self):
        """Matriks 3 x 3: (u, v, 1) meter -> (kolom, baris, 1) piksel.
        kolom = s u,  baris = s (H - v)   (s = px_per_m, H = height)
        """
        # TODO
        raise NotImplementedError

    @property
    def B(self):
        """Matriks 4 x 3 kebalikan W untuk titik di dinding: (u, v, 1) -> (X, 1).
        Kolom: (a, 0), (b, 0), (O, 1).  Dipakai kamera untuk menempel tekstur.
        """
        # TODO
        raise NotImplementedError

    @property
    def canvas_size(self):
        """Ukuran gambar tekstur dalam piksel: (lebar, tinggi)."""
        # TODO
        raise NotImplementedError

    def corners(self):
        """Empat sudut layar (3D): kiri atas, kanan atas, kanan bawah, kiri bawah.
        Petunjuk: O + height*b, O + width*a + height*b, O + width*a, O
        """
        # TODO
        raise NotImplementedError

    def contains_uv(self, uv):
        """Array boolean: True kalau 0 <= u <= width dan 0 <= v <= height."""
        # TODO
        raise NotImplementedError
