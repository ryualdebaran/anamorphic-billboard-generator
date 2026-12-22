# Kerangka billboard anamorfik

Bagian yang perlu kamu isi ditandai `TODO` dan `raise NotImplementedError`.
Bagian yang sudah jadi hanya boilerplate (bola, matriks C kamera, fungsi photograph).

## Urutan mengerjakan

| Langkah di cek.py | File / bagian | Dokumen | Latihan |
|---|---|---|---|
| 1 homogen | geometry.py: homogen | 4 | 3.1 |
| 2 plane | geometry.py: Plane | 1 | 2.1 |
| 3 wall basis | geometry.py: Wall.__init__, to_local_coordinates, canvas_size | 6 | 5.1-5.3 |
| 4 wall matrices | geometry.py: W, S, B, corners, contains_uv | 6 | - |
| 5 matrix M | projector.py: e, M | 4-5 | 4.1-4.3 |
| 6 project | projector.py: project | 4-5 | 4.2, 4.4, 4.5 |
| 7 to pixels | projector.py: to_pixels | 6 | 4.6, 5.2 |
| 8 mesh | mesh.py: triangles, normals, centers, fit_to, from_obj | 7, 10 | - |
| 9 render texture | projector.py: render_texture | 7 | 6.4 |
| 10 camera | camera.py: __init__, project | 8 | - |
| 11 validasi | (memakai semua di atas) | 5, 8 | 6.5 |

## Cara cek

    pip install numpy pillow
    python cek.py

Setiap langkah tertulis [OK], [BELUM], [SALAH] (dengan pesan petunjuk), atau [ERROR].
Kalau semua [OK], jalankan `python main.py`: hasilnya di folder output/.
