#!/usr/bin/env python3
"""Export 3D Gaussian Splatting checkpoints as CloudCompare-friendly XYZRGB PLY."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from plyfile import PlyData, PlyElement


SH_C0 = 0.28209479177387814


def gaussian_dc_to_rgb(vertices: np.ndarray) -> np.ndarray:
    features = np.stack(
        [vertices["f_dc_0"], vertices["f_dc_1"], vertices["f_dc_2"]],
        axis=1,
    ).astype(np.float32)
    return np.clip((features * SH_C0 + 0.5) * 255.0, 0, 255).astype(np.uint8)


def make_xyzrgb(vertices: np.ndarray) -> np.ndarray:
    rgb = gaussian_dc_to_rgb(vertices)
    out = np.empty(
        len(vertices),
        dtype=[
            ("x", "f4"),
            ("y", "f4"),
            ("z", "f4"),
            ("red", "u1"),
            ("green", "u1"),
            ("blue", "u1"),
        ],
    )
    out["x"] = vertices["x"]
    out["y"] = vertices["y"]
    out["z"] = vertices["z"]
    out["red"] = rgb[:, 0]
    out["green"] = rgb[:, 1]
    out["blue"] = rgb[:, 2]
    return out


def write_ply(path: Path, vertices: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    PlyData([PlyElement.describe(vertices, "vertex")], text=False).write(path)


def export_checkpoint(src: Path, out_dir: Path, name: str, sample: int | None) -> None:
    print(f"Reading {src}")
    vertices = PlyData.read(src)["vertex"].data
    xyzrgb = make_xyzrgb(vertices)

    full_path = out_dir / f"{name}_xyzrgb_cloudcompare.ply"
    write_ply(full_path, xyzrgb)
    print(f"Wrote {full_path} ({len(xyzrgb)} points)")

    if sample and len(xyzrgb) > sample:
        rng = np.random.default_rng(42)
        indices = np.sort(rng.choice(len(xyzrgb), sample, replace=False))
        sampled_path = out_dir / f"{name}_xyzrgb_cloudcompare_sample{sample // 1000}k.ply"
        write_ply(sampled_path, xyzrgb[indices])
        print(f"Wrote {sampled_path} ({len(indices)} points)")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "-m",
        "--model-path",
        required=True,
        type=Path,
        help="Trained Gaussian Splatting model directory.",
    )
    parser.add_argument(
        "--iteration",
        type=int,
        nargs="+",
        required=True,
        help="Iteration number(s) to export, for example: 7000 30000.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory for exported CloudCompare PLY files.",
    )
    parser.add_argument(
        "--sample",
        type=int,
        default=300_000,
        help="Optional sampled point count. Use 0 to disable.",
    )
    args = parser.parse_args()

    for iteration in args.iteration:
        src = args.model_path / "point_cloud" / f"iteration_{iteration}" / "point_cloud.ply"
        export_checkpoint(
            src=src,
            out_dir=args.output_dir,
            name=f"iter_{iteration}",
            sample=args.sample or None,
        )


if __name__ == "__main__":
    main()
