import trimesh
import numpy as np

class Mesh:
    def __init__(self, V, F, colors):
        self.V, self.F = np.asarray(V, float), np.asarray(F, int)
        self.colors = np.asarray(colors, float)
        self._tm = trimesh.Trimesh(self.V, self.F, process=False)  # process=False: urutan vertex tidak diubah
    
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
    def from_obj(cls, path, color):
        tm = trimesh.load(path, force="mesh")
        return cls(tm.vertices, tm.faces, np.tile(color, (len(tm.faces), 1)))
    def fit_to(self, center, size):
        """Geser dan skalakan: pusat bounding box ke center, ukuran terbesar = size meter.
        Kembalikan self supaya bisa ditulis berantai.
        """
        # TODO
        raise NotImplementedError
    
    def triangles(self):
        return self._tm.triangles          # (M, 3, 3)
    def normals(self):
        return self._tm.face_normals       # normal satuan
    def centers(self):
        return self._tm.triangles_center   # titik pusat