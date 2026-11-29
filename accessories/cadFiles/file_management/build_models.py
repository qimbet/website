"""Convert each CAD part's .3mf export into a .glb so the website can show an
interactive 3D viewer (<model-viewer>).

For every X.FCStd that has a sibling X.3mf, writes X.glb next to it.
Parts that already have a .glb are skipped (use --force to rebuild).

Run (needs trimesh, numpy, scipy):
    ~/claude-workspace/tools/meshenv/bin/python build_models.py [cadFilesDir] [--force]
"""
import os
import sys
import numpy as np
import trimesh


EDGE_ANGLE_DEG = 30


def find_models(root, force=False):
    """Return paths of .3mf files that still need a .glb."""
    todo = []
    for folder, _dirs, files in os.walk(root):
        for name in files:
            stem, ext = os.path.splitext(name)
            if ext != ".FCStd":
                continue
            src = f"{stem}.3mf"
            if src not in files:
                print(f"No .3mf for {os.path.join(folder, name)} (export it from FreeCAD)")
                continue
            if f"{stem}.glb" in files and not force:
                continue
            todo.append(os.path.join(folder, src))
    return todo


def convert(src):
    """Load a .3mf, centre it, and write a .glb beside it. Returns True on success."""
    out = os.path.splitext(src)[0] + ".glb"
    try:
        scene = trimesh.load(src, force="scene")
        if not scene.geometry:
            raise ValueError("no mesh found")
        mesh = trimesh.util.concatenate(list(scene.dump()))
        mesh.apply_translation(-mesh.bounds.mean(axis=0))   # centre on origin
        mesh.apply_scale(0.001)                              # mm -> metres (glTF unit)
        # CAD is Z-up, glTF is Y-up
        mesh.apply_transform(trimesh.transformations.rotation_matrix(-1.5707963, [1, 0, 0]))
        # Mid-grey material, like the FreeCAD previews
        mesh.visual = trimesh.visual.TextureVisuals(
            material=trimesh.visual.material.PBRMaterial(
                baseColorFactor=[77, 77, 80, 255], metallicFactor=0.1, roughnessFactor=0.45))
        parts = [mesh]
        # Dark outlines on sharp edges (angle > 30 deg), like the FreeCAD previews
        sharp = mesh.face_adjacency_edges[mesh.face_adjacency_angles > np.radians(EDGE_ANGLE_DEG)]
        if len(sharp):
            edges = trimesh.load_path(mesh.vertices[sharp])
            edges.colors = np.tile([20, 20, 30, 255], (len(edges.entities), 1))
            parts.append(edges)
        trimesh.Scene(parts).export(out)
        return True
    except Exception as err:
        print(f"Error converting {src}: {err}")
        return False


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    root = args[0] if args else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    todo = find_models(root, force="--force" in sys.argv)
    ok = sum(convert(p) for p in todo)
    print(f"Built {ok}/{len(todo)} .glb files")
    return 0 if ok == len(todo) else 1


if __name__ == "__main__":
    sys.exit(main())
