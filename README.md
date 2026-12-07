# Jembatan Kurs Pajak

Mengambil kurs pajak mingguan (KMK Nilai Kurs) dari fiskal.kemenkeu.go.id setiap pekan
dan menyediakannya sebagai `kurs.json` untuk aplikasi Kalkulator Pajak Barang Impor.

## Cara memasang (sekali saja)

1. Buat repository **publik** baru di GitHub bernama `kurs-pajak`.
2. Unggah seluruh isi folder ini (termasuk folder `.github`) ke repository tersebut.
3. Buka **Settings → Actions → General → Workflow permissions**, pilih **Read and write permissions**, lalu **Save**
   (agar bot boleh menyimpan kurs baru).
4. Buka **Settings → Pages**, lalu pilih *Deploy from a branch*, branch `main`, folder `/ (root)`, dan simpan.
5. Buka **Actions → Update kurs pajak → Run workflow** untuk uji coba pertama.
   Jika berhasil, file `kurs.json` akan diperbarui otomatis.
6. Alamat file menjadi: `https://USERNAME.github.io/kurs-pajak/kurs.json`
7. Di aplikasi, ganti `USERNAME` pada `DEFAULT_KURS_URL` dengan akun GitHub Anda
   (atau isi lewat menu **Pengaturan → Sumber kurs**).

## Jadwal

- Setiap Selasa 17:15 UTC (Rabu 00:15 WIB), saat KMK baru mulai berlaku.
- Pengecekan ulang setiap hari pukul 08:15 WIB untuk berjaga-jaga.
- Commit hanya dibuat bila nomor KMK atau nilai kurs berubah.

## Jika gagal

Script akan berhenti tanpa menimpa `kurs.json` lama. Aplikasi tetap memakai kurs terakhir
dan menandainya kedaluwarsa. Bila struktur situs Kemenkeu berubah, cukup perbaiki
`scripts/fetch_kurs.py`, tanpa perlu update APK.

Catatan: GitHub menonaktifkan jadwal otomatis pada repository yang tidak ada aktivitas
selama 60 hari. Commit mingguan dari bot biasanya sudah cukup untuk mencegahnya.

## Format kurs.json

```json
{
 "kmk": "58/MK/EF.2/2026",
 "berlaku_mulai": "2026-12-02",
 "berlaku_sampai": "2026-12-08",
 "kurs": { "USD": {"nama": "Dolar Amerika Serikat", "nilai": 18299.0, "per": 1},
           "JPY": {"nama": "Yen Jepang", "nilai": 11490.59, "per": 100} }
}
```
`per: 100` berarti nilai rupiah untuk 100 unit (berlaku untuk JPY).


## Tarif BM MFN (`mfn.json`)

Aplikasi juga mengunduh `mfn.json` dari alamat yang sama (`.../kurs-pajak/mfn.json`) setiap kali dibuka.
File ini berisi tarif BM MFN per kode HS untuk barang yang paling sering dibeli, diambil dari halaman publik
INSW (insw.go.id/intr) dan berdasar PMK Nomor 50 Tahun 2026.

- `kat`: tarif bawaan per kategori barang aplikasi (0 = alas kaki, 1 = pakaian, 2 = tas, 3 = sepeda,
  4 = kosmetik, 5 = jam tangan, 6 = besi/baja, 7 = buku, 8 = elektronik, 9 = mainan, 10 = aksesori).
- `kw`: tarif khusus bila nama barang mengandung kata tertentu (misalnya "kulit", "parfum", "laptop").
- `versi`: naikkan tanggalnya setiap kali file diubah. Aplikasi hanya mengganti data bila versinya berbeda.

Server data INSW memakai token login, jadi tidak diambil otomatis oleh bot. Tarif MFN hanya berubah bila
terbit PMK penetapan tarif baru (biasanya setahun sekali atau lebih jarang). Saat itu cukup ubah angka di
file ini lewat GitHub (ikon pensil → Commit changes); semua pengguna aplikasi otomatis memakai tarif baru
tanpa perlu update APK. Barang yang tidak tercantum tetap diisi manual oleh pengguna.
