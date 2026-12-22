# Billboard anamorfik

Struktur:

    main.py                 adegan contoh + validasi (jalankan ini)
    anamorfik/
        geometry.py         homogen(), Plane, Wall        (bidang, W, S, B)
        mesh.py             Mesh                          (bola, .obj, normal)
        projector.py        AnamorphicProjector           (matriks M, render tekstur)
        camera.py           PinholeCamera                 (matriks C, foto validasi)

Butuh: numpy, pillow.

    pip install numpy pillow
    python main.py

Hasil di folder output/: tekstur_kiri.png, tekstur_kanan.png, dari_penonton.png, dari_samping.png.
