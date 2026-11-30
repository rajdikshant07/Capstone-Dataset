"""
Land Stack: Integrated GIS-Based Digital Public Infrastructure for Land Governance
Module 3 / Phase 3: PostgreSQL 16 + PostGIS 3.4 Spatial Database
Automated Release Packager and SHA-256 Manifest Generator
Creates LandStack_Module3_PostGIS_Complete.zip
"""

import os
import sys
import zipfile
import hashlib
from pathlib import Path

current_dir = Path(__file__).resolve().parent
m3_dir = current_dir.parent
output_zip = current_dir / "LandStack_Module3_PostGIS_Complete.zip"
manifest_txt = current_dir / "SHA256_RELEASE_MANIFEST.txt"

def calculate_sha256(filepath):
    sha = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            sha.update(chunk)
    return sha.hexdigest()

def main():
    print("=" * 70)
    print("  LAND STACK - PHASE 3 RELEASE PACKAGER & SHA-256 INTEGRITY MANIFEST")
    print("=" * 70)

    excluded_dirs = {"__pycache__", ".git", ".idea", ".vscode"}
    excluded_exts = {".pyc", ".pyo", ".pyd", ".tmp"}
    
    file_list = []
    for root, dirs, files in os.walk(m3_dir):
        # Filter directories in-place
        dirs[:] = [d for d in dirs if d not in excluded_dirs]
        for f in files:
            p = Path(root) / f
            if p.suffix in excluded_exts or p == output_zip or p == manifest_txt:
                continue
            file_list.append(p)
            
    print(f"[*] Found {len(file_list)} release files. Calculating SHA-256 hashes...")
    
    manifest_lines = []
    with zipfile.ZipFile(output_zip, "w", zipfile.ZIP_DEFLATED) as zipf:
        for p in file_list:
            rel_path = p.relative_to(m3_dir)
            arcname = f"LandStack_Module3_PostGIS/{rel_path}"
            zipf.write(p, arcname=arcname)
            h = calculate_sha256(p)
            manifest_lines.append(f"{h}  {arcname}")
            
    with open(manifest_txt, "w", encoding="utf-8") as mf:
        mf.write("\n".join(manifest_lines) + "\n")
        
    zip_size_mb = round(output_zip.stat().st_size / (1024 * 1024), 2)
    zip_sha = calculate_sha256(output_zip)
    
    print("=" * 70)
    print(f"[+] Release Archive Created: {output_zip.name} ({zip_size_mb} MB)")
    print(f"[+] Total Files Packaged: {len(file_list)}")
    print(f"[+] Archive SHA-256: {zip_sha}")
    print(f"[+] Manifest Written: {manifest_txt.name}")
    print("=" * 70)

if __name__ == "__main__":
    main()
