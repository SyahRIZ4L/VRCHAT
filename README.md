# VTuber System - Sistem Virtual YouTuber

Sistem VTuber sederhana yang menggunakan face tracking untuk menganimasikan avatar virtual secara real-time.

## Fitur

- **Face Tracking Real-time**: Melacak wajah Anda menggunakan webcam dan OpenCV
- **Ekspresi Wajah**: Mendeteksi dan menganimasikan:
  - Rotasi kepala (kiri/kanan)
  - Kedipan mata (deteksi otomatis)
  - Pembukaan mulut (berbicara/senyum)
- **Avatar Kustom**: Avatar animasi yang dapat disesuaikan
- **Smooth Animation**: Animasi yang halus dan responsif
- **No MediaPipe Required**: Menggunakan OpenCV Haar Cascades (built-in)

## Instalasi

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Pastikan webcam terhubung dan berfungsi

## Cara Menggunakan

Jalankan program:
```bash
python vtuber.py
```

### Kontrol:
- **Q** atau **ESC**: Keluar dari aplikasi
- Program akan otomatis menggunakan webcam default Anda

## Cara Kerja

1. **Face Detection**: Menggunakan OpenCV Haar Cascade untuk mendeteksi wajah
2. **Feature Detection**: Mendeteksi mata dan mulut untuk ekspresi
3. **Parameter Extraction**: Menghitung parameter seperti rotasi kepala, pembukaan mata, dll
4. **Avatar Animation**: Menganimasikan avatar berdasarkan parameter yang diekstrak
5. **Real-time Rendering**: Menampilkan avatar dengan Pygame (30 FPS)

## Kustomisasi

Anda dapat mengubah tampilan avatar di class `VTuberSystem`:

```python
# Warna avatar
self.skin_color = (255, 220, 177)  # Warna kulit
self.eye_color = (50, 50, 50)      # Warna mata
self.mouth_color = (200, 100, 100)  # Warna mulut
self.hair_color = (139, 69, 19)     # Warna rambut
```

## Requirements

- Python 3.8+
- Webcam
- Windows/Linux/MacOS

## Troubleshooting

**Webcam tidak terdeteksi:**
- Pastikan webcam terhubung
- Coba ubah index camera di `cv2.VideoCapture(0)` menjadi `1` atau `2`

**Performance lambat:**
- Kurangi resolusi webcam
- Tutup aplikasi lain yang menggunakan resource tinggi

**Tracking tidak akurat:**
- Pastikan pencahayaan cukup
- Posisikan wajah menghadap kamera
- Jaga jarak yang pas dengan kamera

## Pengembangan Lebih Lanjut

Ide untuk improvement:
- Tambah lebih banyak ekspresi (surprise, angry, sad)
- Live2D integration untuk avatar yang lebih kompleks
- Voice input untuk lip sync yang lebih akurat
- Background virtual
- Recording dan streaming support
- Custom avatar dari file

## Lisensi

Free to use and modify!
