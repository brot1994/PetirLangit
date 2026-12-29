# Serbuan Zombie: kode sumber

Folder ini berisi kode sumber asli game **Serbuan Zombie** (lane shooter zombie, three.js r159).
Folder ini tidak ikut masuk ke APK. Yang dipakai APK adalah `app/src/main/assets/zombie/index.html`, hasil olahan dari sumber di sini.

## Isi
- `game/index.html`: sumber utama game (versi browser; three.js dimuat dari jsdelivr, GLTFLoader + SkeletonUtils sudah disematkan inline).
- `game/img/*.webp`: sprite (zombie, bos, tong, super soldier, dll; gambar Dreamina yang sudah dipotong latarnya).
- `game/model/tentara.glb`: tentara 3D dari Meshy (10.000 segitiga, rig Mixamo, animasi Running, Walking, Run_and_Shoot). Teksturnya sudah diperkecil ke 1024 JPEG. Lisensi: Meshy Pro.
- `tools/make_offline.py`: membuat versi APK (font lokal, three.min.js lokal, semua gambar dan GLB disematkan sebagai data URI, karena WebView file:// menolak tekstur WebGL dari file).
- `tools/model3d/opt.py`: meringankan GLB dari Meshy (`python3 opt.py masuk.glb keluar.glb 1024`).
- `tools/gltf-addon/`: cara membuat ulang bundel GLTFLoader untuk global `THREE` (esbuild).

## Membuat versi APK
```
python3 sumber/serbuan-zombie/tools/make_offline.py \
  sumber/serbuan-zombie/game/index.html \
  app/src/main/assets/zombie/index.html app
```
(`assets/zombie/` harus sudah berisi `three.min.js` dan `fonts/`.) Lalu naikkan `versionCode` di `app/build.gradle`, commit, push; GitHub Actions membuat APK di branch `apk`.

## Catatan teknis
- Tentara 3D: `prepSoldier()` membuang gerak maju (root motion) di track `Hips.position`; `make3D()` meng-clone dengan SkeletonUtils, `pose3D()` menaruh senapan di antara tangan kanan dan kiri, dan peluru keluar dari `m.muzzle`.
- Kalau GLB gagal dimuat, game kembali memakai sprite `tentara*.webp`.
- Simpanan pemain: localStorage `serbuanZombie.v1`.
