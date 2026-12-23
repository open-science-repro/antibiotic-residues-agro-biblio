# antibiotic-residues-agro-biblio

Analysis code accompanying the F1000Research manuscript:

> **Antibiotic Residues in Aquaculture and Crop Production: A Bibliometric and Content Analysis of Detection Methods, Regulatory Limits, and Resistance Risk**  
> F1000Research Manuscript ID: `197025`  
> Underlying and extended data: [https://doi.org/10.5281/zenodo.25174907](https://doi.org/10.5281/zenodo.25174907)

## Overview

This repository contains the Python and R scripts used for bibliographic corpus assembly, reference-key normalization, co-citation/bibliographic-coupling network construction (Leiden clustering, null-model comparison, main path analysis), dual-embedding topic modeling, inter-rater agreement, and summary figure generation.

## Repository Structure

- `scripts/` — Analysis pipeline scripts (27 files)
- `requirements.txt` — Python package dependencies
- `CITATION.cff` — Machine-readable citation metadata
- `LICENSE` — MIT License

### Scripts Included

- `scripts/02_jaringan_sitasi.py`
- `scripts/02b_uji_tambahan.py`
- `scripts/02c_uji_posthoc.py`
- `scripts/03_klaster.py`
- `scripts/03b_stabil_resolusi.py`
- `scripts/04_jalur_utama.py`
- `scripts/04b_cek_mpaR.R`
- `scripts/05_kinerja.py`
- `scripts/06_rujukan_acuan.py`
- `scripts/07_embedding.py`
- `scripts/08_topik.py`
- `scripts/08b_tren_topik.py`
- `scripts/09a_sampel_label.py`
- `scripts/09b_hitung_label.py`
- `scripts/10_calon_inti.py`
- `scripts/10b_pilih_inti.py`
- `scripts/11_akses_inti.py`
- `scripts/11b_daftar_inti.py`
- `scripts/12_teks_halaman.py`
- `scripts/13_kesepakatan.py`
- `scripts/13a_buat_lembar.py`
- `scripts/14_banding_RQ3.py`
- `scripts/15_kesepakatan_nilai.py`
- `scripts/16_ringkas_RQ3.py`
- `scripts/20_gambar.py`
- `scripts/22_cek_angka.py`
- `scripts/umum.py`

## Reproducibility

1. Download the underlying dataset from Zenodo ([https://doi.org/10.5281/zenodo.25174907](https://doi.org/10.5281/zenodo.25174907)) and place the data tables in the project working directory.
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the scripts in `scripts/` in numbered/alphanumeric sequence. Scripts querying OpenAlex or Crossref respect `OPENALEX_API_KEY` if set in the environment.

## License

This software is distributed under the terms of the [MIT License](LICENSE).
