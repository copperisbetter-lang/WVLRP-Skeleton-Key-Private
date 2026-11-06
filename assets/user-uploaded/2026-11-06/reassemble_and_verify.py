#!/usr/bin/env python3
"""Reassemble ONLY complete original The Wild uploads from lossless numbered binary parts.
Run from any cwd; originals are not replaced or modified. Refuse partial archives.
"""
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECEIPT = json.loads((HERE / "ASSET_RECEIPT.json").read_text())
CHUNK_SIZE = 2 * 1024 * 1024
DIRECTORIES = {
    "picnic_table (1).glb": "picnic_table_1.glb",
    "picnic_table.glb": "picnic_table.glb",
    "sticktogether_free_fbx.zip": "sticktogether_free_fbx.zip",
}
destination = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else HERE / "reconstructed"
destination.mkdir(parents=True, exist_ok=True)
had_incomplete = False

for source in RECEIPT["original_files"]:
    filename = source["filename"]
    size = source["size_bytes"]
    expected = source["sha256"].lower()
    partdir = HERE / "chunks" / DIRECTORIES[filename]
    required = (size + CHUNK_SIZE - 1) // CHUNK_SIZE
    missing = [idx for idx in range(required) if not (partdir / f"part-{idx:05d}.bin").is_file()]
    if missing:
        print(f"INCOMPLETE: {filename}: {required-len(missing)}/{required} chunks. Missing first: {missing[:10]}")
        had_incomplete = True
        continue
    target = destination / filename
    temp = destination / (filename + ".partial")
    hasher = hashlib.sha256()
    copied = 0
    try:
        with temp.open("wb") as output:
            for idx in range(required):
                part = partdir / f"part-{idx:05d}.bin"
                n = min(CHUNK_SIZE, size - idx * CHUNK_SIZE)
                if part.stat().st_size != n:
                    raise ValueError(f"Wrong part size at {part}: expected {n}")
                with part.open("rb") as src:
                    while block := src.read(1024 * 1024):
                        hasher.update(block)
                        output.write(block)
                        copied += len(block)
        if copied != size or hasher.hexdigest() != expected:
            raise ValueError(f"Checksum mismatch for {filename}: got {hasher.hexdigest()}, expected {expected}")
        temp.replace(target)
        print(f"VERIFIED: {filename} ({copied:,} bytes), SHA256={expected}")
    except Exception:
        temp.unlink(missing_ok=True)
        raise
if had_incomplete:
    raise SystemExit("Asset backup is not yet complete. Missing chunks listed above.")
print("ALL THREE ORIGINAL ASSETS VERIFIED")
