# Spanish datasets and checkpoint backup

The [10 December 2026 assets release](https://github.com/AashutoshR/LocalVoice/releases/tag/assets-2026-12-10) preserves the active Spanish project assets separately from the source checkout.

## What is preserved

The snapshot contains 25,650 files with approximately 30.62 GB of source content, packaged in 19 independent ZIP archives. It includes the prepared FLEURS Spanish corpus, the downloaded FLEURS parquet files, the added Spanish MLS training sample, MLS diagnostic samples, Argentinian Spanish recordings, prepared features, locally downloaded Small base weights, E0–E23 experiment metadata and predictions, saved full and adapter checkpoints, and the Fisher estimate.

Only the locally downloaded Spanish subsets of the source corpora are included. This is a snapshot of the data used by this project. Dataset sizes, partition details, and attribution are recorded in the bundled source metadata and the experiment documentation.

Download locks, partial downloads, temporary files, download metadata caches, and logs are excluded. The Python environment is recreated from the source repository dependencies. The old `archives/` folder contains superseded work, including the abandoned language dataset, and is outside the active Spanish snapshot.

Each archive includes dataset attribution and copies of the upstream licenses. FLEURS and MLS retain CC-BY-4.0. The Argentinian Spanish recordings and prepared data retain CC-BY-SA-4.0. Whisper model cards specify Apache-2.0, and the upstream Whisper MIT notice is included as well. Keep the notices with redistributed assets. The checkpoints contain modifications described in their training metadata.

## Restore from a fresh source checkout

Use Python 3.11–3.13. The restoration script uses the standard library and runs before the ML dependencies are installed.

```powershell
git clone https://github.com/AashutoshR/LocalVoice.git
cd LocalVoice
python scripts/restore_assets.py
```

The script downloads the release manifest, checks every archive SHA-256 hash, verifies each restored data file against its manifest entry, and extracts into the project root. It retains each archive's license and attribution files under `.asset-downloads/notices/`. It refuses to overwrite a file with different content. After each archive is restored successfully, its temporary downloaded copy is removed. An interrupted restore can be rerun, and already restored matching files are retained.

Allow about 31 GB for the restored data and runs, plus up to 2 GiB of working space for an archive. The Python environment needs additional disk space. You can pass `--destination` with the path to a fresh checkout on another drive.

## Integrity and portability

The release provides `assets-manifest.json` with per-file and per-archive SHA-256 hashes, and `SHA256SUMS.txt` with archive checksums. GitHub's uploaded-asset checksums are compared with the local archives before publication. Locally generated ZIPs are read back and checked before upload.

Project-specific absolute paths in text metadata are made relative for portability. Original historical fingerprints are preserved, so regenerating a fingerprint after restoring to a new directory can produce a different value. Model weights and audio remain byte-for-byte copies. Logs and interrupted downloads have no restoration role.

The dataset loader accepts the restored project-relative audio paths with either Windows or forward slashes. It also retains support for the original absolute paths and paths relative to each dataset manifest.

Tiny pretrained baselines may still download their pinned upstream model on first use. The saved Tiny fine-tuned checkpoints are included. External package caches and the old Python environment are outside the snapshot.
