# [D0-H0]: Konvensi Markdown Dokumen Knowledge

## [D0-H1]: Format Elemen Dokumen dan ID Tag 

### [D0-H1.1]: Hierarki Bagian
- Format:
  - H1: `# [D#-H0]: <Judul Dokumen>`
  - H2: `## [D#-H#]: <Judul Bagian>`
  - H3: `### [D#-H#.#]: <Judul Subbagian>`
  - H4: `#### [D#-H#.#.#]: <Judul Sub-subbagian>`
- Konten di bagian `[D#-H#]` sebelum `[D#-H#.#]` disebut bagian `[D#-H#.0]`.

### [D0-H1.2]: Langkah Prosedural (Berurutan)
- Format:
  `[H<level>-S<ID>]: <Konteks>`
  1. Langkah 1.
  2. Langkah 2, dst.

### [D0-H1.3]: Poin Tidak Berurutan (Non-Prosedural)
- Format:
  `[H<level>-P<ID>]: <Konteks>`
  - Poin 1.
  - Poin 2, atau;
  - Poin kunci 1: Poin.
  - Poin kunci 2: Poin, dst.

### [D0-H1.4]: Tabel
- Format:
  `[H<level>-T<ID>]: <Nama Tabel>`
  | Header 1 | Header 2, dst | 
  | :--- | :--- | :--- |
  | Baris 1A | Baris 1B, dst | 
  | Baris 2A | Baris 2B, dst | 
  | dst | dst |

### [D0-H1.5]: Blok Kode
- Format:
  `[H<level>-C<ID>]: [<bahasa>] <Konteks>`
  ```<bahasa>
  # Code disini
  ```

## [D0-H2]: Batasan Format
- Gunakan teks literal `[TBD]` untuk parameter yang belum diketahui.
- Dikesampingkan: Data biner, gambar, emoji.

## [D0-H3]: Kosakata dan Konteks
- (Opsional: Definsikan kosakata dan konteks spesifik disini).