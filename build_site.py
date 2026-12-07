"""Rebuild data/workouts.json, then inline it into index.html (a single self-contained page)."""
import pathlib, runpy

root = pathlib.Path(__file__).parent
runpy.run_path(str(root / "data" / "build_data.py"))
data = (root / "data" / "workouts.json").read_text().replace("</", "<\\/")
html = (root / "src" / "index.template.html").read_text().replace("/*DATA*/null", data, 1)
(root / "index.html").write_text(html)
print(f"index.html written ({len(html) // 1024} KB)")
