from __future__ import annotations

import argparse
import os
import shutil
from pathlib import Path


def sync_outputs(mode: str = "symlink") -> None:
    output_dir = Path(os.getenv("OUTPUT_DIR", "./outputs")).resolve()
    site_dir = Path(os.getenv("SITE_DIR", "./portfolio/public/research")).resolve()
    site_dir.parent.mkdir(parents=True, exist_ok=True)

    if mode == "symlink":
        if site_dir.exists() or site_dir.is_symlink():
            if site_dir.is_symlink() or site_dir.is_file():
                site_dir.unlink()
            else:
                shutil.rmtree(site_dir)
        site_dir.symlink_to(output_dir, target_is_directory=True)
    elif mode == "copy":
        if site_dir.exists():
            shutil.rmtree(site_dir)
        shutil.copytree(output_dir, site_dir)
    else:
        raise ValueError(f"Unknown mode: {mode}")


def main() -> None:
    from scheduler.env import load_env

    load_env()
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["symlink", "copy"], default="symlink")
    args = parser.parse_args()
    sync_outputs(args.mode)


if __name__ == "__main__":
    main()
