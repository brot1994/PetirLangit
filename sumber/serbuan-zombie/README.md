# Serbuan Zombie: kode sumber

Folder ini berisi kode sumber asli game **Serbuan Zombie** (lane shooter zombie, three.js r159).
Folder ini tidak ikut masuk ke APK. Yang dipakai APK adalah `app/src/main/assets/zombie/index.html`, hasil olahan dari sumber di sini.

## Isi
- `game/index.html`: sumber utama game (versi browser; three.js dimuat dari jsdelivr, GLTFLoader + SkeletonUtils sudah disematkan inline).
- `game/img/*.webp`: sprite (zombie, bos, tong, super soldier, dll; gambar Dreamina yang sudah dipotong latarnya).
- `game/model/tentara.glb`: tentara 3D dari Meshy (10.000 segitiga, rig Mixamo, animasi Running, Walking, Run_and_Shoot). Teksturnya sudah diperkecil ke 1024 JPEG. Lisensi: Meshy Pro.
- `game/model/bos4.glb`: Bos 2 (Si Ikat Merah) 3D dari Meshy, 3.000 segitiga, animasi Limping_Walk_1. Pipanya dibuat di kode (`mkPipe`).
- `game/model/bos1.glb`: Bos 1 (Si Pipa Karat) 3D dari Meshy, animasi Walking; pipa di tangan kiri dibuat di kode.
- `game/model/bosakhir.glb`: Bos Akhir (Raja Kadal Kristal) 3D dari Meshy, animasi Walking.
- `game/model/brute.glb` (Si Otot Busuk) dan `game/model/bulky.glb` (Panglima Bangkai): bos tambahan dari Meshy. Urutan bos stage biasa ada di `BOSS_ROT` / `bossFor()`.
- Zombie biasa 3D (`game/model/z*.glb`): zrev, zhollow, zapose, zkantor (normal), zmakhluk (pelari), zgendut (tank), zgas (peledak). Disederhanakan ke 4–12 ribu segitiga (`gltf-transform weld/simplify`), lalu semua model di-`quantize`. Pilihan per jenis ada di `ZT3D`; maksimal `MAX3DZ` (36) zombie 3D sekaligus, sisanya sprite.
- `tools/model3d/strip_anim.py`: membuang animasi yang tidak dipakai (`python3 strip_anim.py masuk.glb keluar.glb Walking,Running`).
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
- Musuh 3D: tambahkan nama gambar ke `ZMODEL` (mis. `bos1:{clip:'...'}`) dan taruh `game/model/<nama>.glb`. Kalau modelnya ada, `spawnZombie` memakai `makeEnemy3D`; kalau tidak ada, tetap memakai sprite. `make_offline.py` menyematkan semua `model/*.glb` ke `window.MODELDATA`.
- Tentara 3D: `prepSoldier()` membuang gerak maju (root motion) di track `Hips.position`; `make3D()` meng-clone dengan SkeletonUtils, `pose3D()` menaruh senapan di antara tangan kanan dan kiri, dan peluru keluar dari `m.muzzle`.
- Kalau GLB gagal dimuat, game kembali memakai sprite `tentara*.webp`.
- Simpanan pemain: localStorage `serbuanZombie.v1`.
