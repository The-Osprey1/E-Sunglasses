"""Join recipe.py and fusion_backend.py into the Fusion script folder GlassesFrame/."""
import json
import os

here = os.path.dirname(os.path.abspath(__file__))
out_dir = os.path.join(here, "GlassesFrame")
os.makedirs(out_dir, exist_ok=True)
recipe = open(os.path.join(here, "recipe.py"), encoding="utf-8").read()
backend = open(os.path.join(here, "fusion_backend.py"), encoding="utf-8").read()
header = ("# GlassesFrame.py - builds the electronic sunglasses frame (v0a) in Autodesk Fusion.\n"
          "# MADE BY make_fusion_script.py: edit recipe.py or fusion_backend.py, then run that again.\n"
          "# You can also change the numbers in P below directly and run this script again in Fusion.\n\n")
with open(os.path.join(out_dir, "GlassesFrame.py"), "w", encoding="utf-8", newline="\r\n") as f:
    f.write(header + recipe + "\n\n" + backend)
manifest = {
    "autodeskProduct": "Fusion360",
    "type": "script",
    "author": "E-Sunglasses project",
    "description": {"": "Builds the electronic sunglasses frame v0a (front, bezels, temples, electronics box)."},
    "supportedOS": "windows|mac",
    "editEnabled": True,
}
with open(os.path.join(out_dir, "GlassesFrame.manifest"), "w", encoding="utf-8") as f:
    json.dump(manifest, f, indent=4)
print("wrote", out_dir)
