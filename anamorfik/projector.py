import numpy as np

from .geometry import homogen


class AnamorphicProjector:
    """Mata penonton E + satu bidang proyeksi.  to_pixels butuh Wall, project cukup Plane."""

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
        """
        pi, e = self.wall.pi, self.e
        return (pi @ e) * np.eye(4) - np.outer(e, pi)

    def project(self, P):
        """Titik objek (N, 3) -> (X (N, 3) di dinding, valid (N,) boolean).
        homogen -> kalikan M -> w = komponen ke-4 -> valid = w > 0 -> bagi dengan w.
        Contoh: P = (2, 1, 3) -> X = (0, 2, 6), valid = True
        """
        X = homogen(P) @ self.M.T
        W = X[:, 3]
        with np.errstate(divide="ignore", invalid="ignore"):
            return X[:, :3] / W[:, None], W > 0

    def to_pixels(self, P):
        """Titik objek (N, 3) -> piksel tekstur (N, 2)."""
        return self.wall.to_pixels(self.project(P)[0])
