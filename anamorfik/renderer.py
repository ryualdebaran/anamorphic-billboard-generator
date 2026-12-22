"""Render tekstur dinding dan foto validasi: culling, shading, painter's algorithm."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .mesh import Mesh

BACKGROUND = (8, 10, 18)


def facing_mask(mesh, E):
    """Mask (M,) segitiga yang menghadap E: normal . (E - pusat) > 0."""
    return (mesh.normals() * (E - mesh.centers())).sum(axis=1) > 0


def brightness(mesh, light_dir, ambient=0.3):
    """Kecerahan (M,): ambient + (1 - ambient) * max(0, normal . L), L = light_dir satuan."""
    L = np.asarray(light_dir, float)
    L = L / np.linalg.norm(L)
    return ambient + (1 - ambient) * np.clip(mesh.normals() @ L, 0, None)


def painter_order(mesh, E):
    """Indeks segitiga urut dari yang terjauh ke terdekat terhadap E."""
    return np.argsort(-np.linalg.norm(mesh.centers() - E, axis=1))


def draw_mesh(draw, mesh, E, px, valid, light_dir):
    """Gambar mesh dilihat dari E.  px (N, 2) piksel tiap vertex, valid (N,) vertex yang boleh dipakai."""
    keep = facing_mask(mesh, E) & valid[mesh.F].all(axis=1)
    colors = mesh.colors * brightness(mesh, light_dir)[:, None]
    tri = px[mesh.F]
    for i in painter_order(mesh, E):
        if keep[i]:
            warna = tuple(int(c) for c in colors[i])
            draw.polygon([tuple(p) for p in tri[i]], fill=warna, outline=warna)


def render_texture(projector, mesh, light_dir, background=BACKGROUND):
    """Tekstur dinding projector.wall untuk mesh, dilihat dari projector.E."""
    X, valid = projector.project(mesh.V)
    img = Image.new("RGB", projector.wall.canvas_size, background)
    draw_mesh(ImageDraw.Draw(img), mesh, projector.E, projector.wall.to_pixels(X), valid, light_dir)
    return img


def photograph(camera, walls_with_textures, light_dir, building=None,
               sky=(150, 185, 220), ground=(95, 95, 90), bezel=(220, 220, 225)):
    """Foto kamera: langit/tanah, gedung (Mesh atau None), lalu tiap tekstur ditempel di dindingnya."""
    img = Image.new("RGBA", camera.size, ground + (255,))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, camera.size[0], camera.horizon_row()], fill=sky)

    if building is not None:
        draw_mesh(draw, building, camera.pos, camera.project(building.V),
                  camera.depth(building.V) > 0, light_dir)

    for wall, tex in walls_with_textures:
        # foto -> tekstur (invers homografi)
        Hinv = np.linalg.inv(camera.homography_from(wall))
        Hinv /= Hinv[2, 2]
        warped = tex.convert("RGBA").transform(camera.size, Image.PERSPECTIVE,
                                               Hinv.flatten()[:8], Image.BICUBIC)
        img.alpha_composite(warped)
        # bingkai layar: proyeksikan 4 sudut 3D lalu hubungkan (bezel=None: tanpa bingkai)
        if bezel is not None:
            draw.polygon([tuple(p) for p in camera.project(wall.corners())], outline=bezel)

    return img.convert("RGB")


def draw_outline(img, camera, mesh, color=(0, 255, 255)):
    """Kontur mesh 3D asli dilihat camera, digambar di atas img (misalnya hasil photograph)."""
    white = Mesh(mesh.V, mesh.F, np.full((len(mesh.F), 3), 255))
    silhouette = Image.new("RGB", camera.size)
    draw_mesh(ImageDraw.Draw(silhouette), white, camera.pos, camera.project(mesh.V),
              camera.depth(mesh.V) > 0, light_dir=(0, 0, 1))
    edges = (silhouette.convert("L").point(lambda v: 255 if v else 0)
             .filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3)))
    img.paste(color, mask=edges)
    return img


def reprojection_error(camera, projectors, mesh):
    """Jarak piksel (N,) di foto camera antara vertex mesh asli dan bayangannya di dinding.
    Di sweet spot E harusnya error = 0."""
    hit = np.full(mesh.V.shape, np.nan)
    for pr in projectors:
        X, valid = pr.project(mesh.V)
        take = valid & pr.wall.contains_uv(pr.wall.to_local_coordinates(X)) & np.isnan(hit[:, 0])
        hit[take] = X[take]
    return np.linalg.norm(camera.project(hit) - camera.project(mesh.V), axis=1)
