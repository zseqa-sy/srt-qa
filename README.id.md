# srt-qa

Pemeriksaan kualitas waktu subtitel untuk video pendek: karakter per detik
(CPS), panjang baris, jumlah baris, durasi cue, jeda, dan tumpang tindih
untuk file `.srt` dan `.vtt`. Hanya pustaka standar Python, tanpa dependensi.

Lahir dari alur kerja animasi video pendek sungguhan: keterangan yang lewat
terlalu cepat adalah bug keterbacaan paling umum, dan mudah ditangkap
sebelum render daripada setelah terbit.

> English: [README.md](README.md)

## Mulai cepat

```bash
pip install .
srt-qa examples/contoh.srt
```

Kode keluar `1` bila ada masalah, `0` bila bersih — enak untuk CI atau
pipeline render. Tambahkan `--json` untuk keluaran yang dibaca mesin.

## Pemeriksaan dan bawaan

| Pemeriksaan | Bawaan | Opsi |
|---|---|---|
| Karakter per detik | ≤ 20 | `--max-cps` |
| Karakter per baris | ≤ 42 | `--max-line-chars` |
| Baris per cue | ≤ 2 | `--max-lines` |
| Durasi cue | 0,8–7 dtk | `--min-duration`, `--max-duration` |
| Jeda ke cue berikutnya | ≥ 0,08 dtk | `--min-gap` |
| Tumpang tindih / cue kosong | selalu | — |

Nilai bawaan mengikuti panduan keterangan umum; ini pemeriksaan, bukan
aturan keras. Sesuaikan dengan platform dan penonton (konten anak biasanya
butuh CPS lebih rendah).

## Pengembangan

```bash
python -m unittest discover -s tests -v
```

## Berkontribusi

Issue dan pull request diterima — lihat [CONTRIBUTING.md](CONTRIBUTING.md).

## Lisensi

MIT — lihat [LICENSE](LICENSE).
