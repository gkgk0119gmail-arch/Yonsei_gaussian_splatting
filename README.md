# Yonsei Gaussian Splatting

Yonsei campus image set reconstruction using the official 3D Gaussian Splatting codebase. This repository keeps the original GraphDECO implementation and adds a short workflow for training, rendering, interactive viewing, and CloudCompare export.

The original upstream README is preserved as `README_GRAPHDECO_ORIGINAL.md`.

## What Was Done

The trained result currently used here is:

```text
output/f93727d0-4
```

Available checkpoints:

```text
output/f93727d0-4/point_cloud/iteration_7000/point_cloud.ply
output/f93727d0-4/point_cloud/iteration_30000/point_cloud.ply
```

Rendered image sequences were generated with:

```bash
/home/yax/miniconda3/envs/gsplat/bin/python render.py -m output/f93727d0-4 --iteration 7000
/home/yax/miniconda3/envs/gsplat/bin/python render.py -m output/f93727d0-4 --iteration 30000
```

CloudCompare-friendly point clouds were exported to `output/`:

```text
output/iter_30000_xyzrgb_cloudcompare_sample300k.ply
output/iter_30000_xyzrgb_cloudcompare.ply
output/iter_7000_xyzrgb_cloudcompare_sample300k.ply
output/iter_7000_xyzrgb_cloudcompare.ply
```

Open the lightweight CloudCompare file first:

```bash
CloudCompare -O output/iter_30000_xyzrgb_cloudcompare_sample300k.ply
```

## Environment

The working conda environment on this machine is:

```bash
conda activate gsplat
```

or directly:

```bash
/home/yax/miniconda3/envs/gsplat/bin/python
```

If OpenCV is missing:

```bash
python -m pip install opencv-python-headless
```

## Start From New Photos

Put new photos under a scene folder:

```text
data/my_scene/input/
  image_0001.jpg
  image_0002.jpg
  image_0003.jpg
```

Convert the photos with COLMAP:

```bash
python convert.py -s data/my_scene
```

This creates the camera reconstruction needed by Gaussian Splatting.

Train from scratch:

```bash
python train.py -s data/my_scene -m output/my_scene
```

Useful options:

```bash
python train.py -s data/my_scene -m output/my_scene -r 4
python train.py -s data/my_scene -m output/my_scene --eval
```

`-r 4` trains at lower resolution and is useful when images are large or GPU memory is limited. `--eval` creates a train/test split.

## Render Like NeRF

Render camera-view images from a trained model:

```bash
python render.py -m output/my_scene --iteration 30000
```

Outputs appear under:

```text
output/my_scene/train/ours_30000/renders/
output/my_scene/test/ours_30000/renders/
```

If the model was not trained with `--eval`, the test folder can be empty. In that case, inspect the train renders.

## Interactive Gaussian Viewer

Use the SIBR viewer for NeRF-style interactive navigation:

```bash
./SIBR_viewers/install/bin/SIBR_gaussianViewer_app -m output/my_scene
```

For the current result:

```bash
./SIBR_viewers/install/bin/SIBR_gaussianViewer_app -m output/f93727d0-4
```

## CloudCompare Export

The original Gaussian checkpoint PLY stores learned Gaussian parameters such as `f_dc_*`, `opacity`, `scale_*`, and `rot_*`. CloudCompare expects normal point cloud fields like `x y z red green blue`, so export a converted file:

```bash
python scripts/export_cloudcompare_xyzrgb.py -m output/my_scene --iteration 30000 -o output
```

Export multiple checkpoints:

```bash
python scripts/export_cloudcompare_xyzrgb.py -m output/my_scene --iteration 7000 30000 -o output
```

The sampled file is easier to open first:

```text
output/iter_30000_xyzrgb_cloudcompare_sample300k.ply
```

## Current Local Results

The local `output/` folder contains:

```text
compare_7000_30000.mp4
train_30000.mp4
train_7000.mp4
comparison_7000_vs_30000.jpg
iter_30000_xyzrgb_cloudcompare_sample300k.ply
iter_30000_xyzrgb_cloudcompare.ply
iter_7000_xyzrgb_cloudcompare_sample300k.ply
iter_7000_xyzrgb_cloudcompare.ply
```

These files are local artifacts. Large training outputs are ignored by git by default.

## Notes

- Use many overlapping photos for stable reconstruction.
- Avoid blurry, reflective, or fast-motion images when possible.
- For a new scene, always verify COLMAP conversion before training.
- For CloudCompare, open the sampled PLY first, then the full PLY if the machine handles it.
