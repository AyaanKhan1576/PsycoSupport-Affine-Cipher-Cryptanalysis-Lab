# PsycoSupport Affine Cipher Cryptanalysis Lab

Information Security Assignment 1 for recovering and decrypting PsycoSupport chat messages captured from a local packet trace. The project extracts ciphertexts from the PCAP, analyzes their letter frequencies, derives affine-cipher keys per mood, decrypts the messages, and validates the result with a universal brute-force solver.

## What this project does

1. Captures server-to-client payloads from the PsycoSupport lab traffic and extracts the ciphertexts.
2. Normalizes each message to A-Z text and measures frequency patterns, chi-square distance, and index of coincidence.
3. Derives affine keys using top-letter mapping and English-frequency scoring.
4. Decrypts the ciphertexts with the recovered keys and writes the plaintext evidence to text files.
5. Runs a bonus exhaustive affine search that can score any sample against English and surface the best candidate keys.

## Repository layout

- `i220832-AyaanKhan-Scripts-A01/` Python scripts for extraction, frequency analysis, key derivation, decryption, and the bonus solver.
- `i220832-AyaanKhan-Evidence-A01/` generated evidence, intermediate outputs, packet capture, and screenshots.
- `i220832-AyaanKhan-Ciphertexts-A01.csv` extracted ciphertext dataset.
- `i220832-AyaanKhan-Report-A01.docx` and `i220832-AyaanKhan-Report-A01.pdf` written report.
- `i220832-AyaanKhan-PsyCare-A01.zip` bundled submission archive.

## Setup

### Prerequisites

- Python 3.10 or newer.
- `matplotlib` for the frequency analysis plots.
- Optional: Wireshark or `tshark` if you want to regenerate the ciphertext extraction from the PCAP.

### Install dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install matplotlib
```

If you are using WSL or another Unix-like shell, use the equivalent `python3 -m venv` and activate command for that shell.

## How to run

The scripts use relative input and output paths, so run each stage from the directory that contains its input file, or adjust the `INPUT_CSV` and `OUT_DIR` constants at the top of the script if you prefer a single repo-root workflow.

1. Extract ciphertexts from `frames_hex.txt`.
   - Run the extractor from the folder that contains `frames_hex.txt`.
   - Example:

```powershell
Set-Location .\i220832-AyaanKhan-Evidence-A01\Extract_Ciphertexts
python ..\..\i220832-AyaanKhan-Scripts-A01\extract_ciphertexts.py
```

2. Run frequency analysis on `ciphertexts.csv`.
   - Run the analysis script from the folder that contains the extracted CSV.
   - Example:

```powershell
python ..\..\i220832-AyaanKhan-Scripts-A01\frequency_analysis.py
```

3. Derive affine keys.
   - Use the same working directory as the previous step, or any directory where `ciphertexts.csv` is available.
   - Example:

```powershell
python ..\..\i220832-AyaanKhan-Scripts-A01\derivation.py
```

4. Decrypt the captured messages.
   - The decryption script reads `mood_keys.csv` when moods are present, otherwise it falls back to `row_keys.csv`.
   - Example:

```powershell
python ..\..\i220832-AyaanKhan-Scripts-A01\decrypt.py
```

5. Run the bonus universal affine solver.
   - Example:

```powershell
python ..\..\i220832-AyaanKhan-Scripts-A01\bonus.py
```

## Main outputs

- `ciphertexts.csv` extracted ciphertext table.
- `freq_tables.csv`, `freq_summary.csv`, and `frequency_report.txt` for the frequency analysis.
- `mood_key_derivation.txt` and `row_keys.csv` for the recovered affine keys.
- `decryptions.txt` and `decryptions_first3.txt` for the plaintext results.
- `bonus_universal.csv` and `bonus_universal.txt` for the exhaustive key search.

## Notes

- The recovered keys show a monoalphabetic affine substitution with keys that stay consistent within a mood and vary across moods.
- Index of coincidence values near 0.066 support the substitution-cipher assumption.
- Large captures, archives, screenshots, and generated outputs are intentionally ignored by Git so the repository stays lightweight.
