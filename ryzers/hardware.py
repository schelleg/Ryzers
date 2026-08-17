# Copyright(C) 2026 Advanced Micro Devices, Inc. All rights reserved.
# SPDX-License-Identifier: MIT

"""Detect whether the host GPU is AMD Strix (gfx1150) or Strix Halo (gfx1151) via rocm-smi."""

import re
import shutil
import subprocess
from typing import Optional

STRIX_GFX = "gfx1150"
STRIX_HALO_GFX = "gfx1151"

GFX_TO_FAMILY = {
    STRIX_GFX: "Strix",
    STRIX_HALO_GFX: "Strix Halo",
}


def is_rocm_smi_installed(rocm_smi_bin: str = "rocm-smi") -> bool:
    return shutil.which(rocm_smi_bin) is not None


def require_rocm_smi(rocm_smi_bin: str = "rocm-smi") -> None:
    """Exits with a friendly install hint if rocm-smi is not on PATH."""
    if not is_rocm_smi_installed(rocm_smi_bin):
        raise SystemExit(
            "ryzers requires rocm-smi to detect your GPU architecture, but it "
            "isn't installed.\n\n"
            "    sudo apt install rocm-smi\n\n"
            "Then re-run ryzers."
        )


def get_gfx_version(rocm_smi_bin: str = "rocm-smi") -> Optional[str]:
    """
    Returns the GPU's gfx ISA version (e.g. "gfx1151") as reported by
    `rocm-smi --showhw`, or None if rocm-smi is unavailable or no gfx
    version could be found in its output.
    """
    try:
        result = subprocess.run(
            [rocm_smi_bin, "--showhw"],
            capture_output=True, text=True, check=True, timeout=10,
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return None

    match = re.search(r"gfx[0-9a-fA-F]+", result.stdout)
    return match.group(0) if match else None


def get_gpu_family(gfx_version: Optional[str] = None) -> Optional[str]:
    """Maps a gfx ISA version to its marketing family name (e.g. "Strix Halo")."""
    if gfx_version is None:
        gfx_version = get_gfx_version()
    return GFX_TO_FAMILY.get(gfx_version) if gfx_version else None


def is_strix(gfx_version: Optional[str] = None) -> bool:
    return (gfx_version or get_gfx_version()) == STRIX_GFX


def is_strix_halo(gfx_version: Optional[str] = None) -> bool:
    return (gfx_version or get_gfx_version()) == STRIX_HALO_GFX


def is_strix_or_strix_halo(gfx_version: Optional[str] = None) -> bool:
    gfx_version = gfx_version or get_gfx_version()
    return gfx_version in (STRIX_GFX, STRIX_HALO_GFX)


if __name__ == "__main__":
    gfx = get_gfx_version()
    if gfx is None:
        print("Could not detect a GPU gfx version via rocm-smi.")
    else:
        family = get_gpu_family(gfx)
        print(f"Detected {family} ({gfx})" if family else f"Detected {gfx} (not Strix or Strix Halo)")
