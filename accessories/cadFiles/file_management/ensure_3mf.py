"""Create a .3mf next to every .FCStd that doesn't have one yet (never overwrites).

Run with FreeCAD's headless interpreter, from anywhere:
    CADROOT=<path to cadFiles> QT_QPA_PLATFORM=offscreen \
      ~/claude-workspace/tools/freecad/1.1.3/usr/bin/freecadcmd ensure_3mf.py

CI (tests/specs/cad3mf.spec.js) fails if any .FCStd is still missing its .3mf,
so run this, then build_models.py, before committing new parts.
"""
import os
import FreeCAD
import Mesh

ROOT = os.environ.get("CADROOT") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def top_level_shapes(doc):
    shapes = [o for o in doc.Objects
              if o.isDerivedFrom("Part::Feature") and o.Visibility and not o.InList]
    if not shapes:  # fall back: ignore visibility
        shapes = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature") and not o.InList]
    return shapes


def export_missing(root):
    made, failed = 0, 0
    for folder, _dirs, files in os.walk(root):
        for name in files:
            if not name.endswith(".FCStd"):
                continue
            out = os.path.join(folder, name[:-len(".FCStd")] + ".3mf")
            if os.path.exists(out):
                continue
            doc = None
            try:
                doc = FreeCAD.openDocument(os.path.join(folder, name))
                doc.recompute()
                Mesh.export(top_level_shapes(doc), out)
                print("EXPORTED", out)
                made += 1
            except Exception as err:
                print("FAILED", out, err)
                failed += 1
            finally:
                if doc is not None:
                    FreeCAD.closeDocument(doc.Name)
    print(f"ensure_3mf: created {made}, failed {failed}")


export_missing(ROOT)
