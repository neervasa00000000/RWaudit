"""Shared paths for the real-world study. Aggregates only; name strings stay in memory."""
import hashlib
import json
import platform
import os
import sys
from pathlib import Path

SEED = 20261212
REALWORLD = Path(__file__).resolve().parents[1]
REPO = REALWORLD
DATA = Path(os.environ.get("RWAUDIT_PRIVATE_DATA", str(REALWORLD / "data_raw")))
RESULTS = Path(os.environ.get("RWAUDIT_RESULTS", str(REALWORLD / "local_results")))
FONTS = Path(os.environ.get("RWAUDIT_FONTS", str(DATA / "fonts")))
THREAD0 = DATA / "thread0.zip"
CENSUS = Path(os.environ.get("RWAUDIT_CENSUS", str(DATA / "Names_2010Census.csv")))
CENSUS_SHA = "6b4933178060b4e5ac8dd9a611ec15472d35eab98fe9027474bc5ccc5b7a8708"

FAMILY_FONT = {
    "Arial/Helvetica": "LiberationSans",
    "Times/Times New Roman": "LiberationSerif",
    "Courier/Courier New": "LiberationMono",
    "Calibri": "Carlito",
    "Cambria": "Caladea",
}


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def base_font(name):
    if "+" in name:
        prefix, rest = name.split("+", 1)
        if len(prefix) == 6 and prefix.isalpha() and prefix.isupper():
            return rest
    return name


def family_of(base):
    folded = base.lower().replace(" ", "").replace("-", "").replace("_", "")
    if "calibri" in folded or "carlito" in folded:
        return "Calibri"
    if "cambria" in folded or "caladea" in folded:
        return "Cambria"
    if "liberationmono" in folded or "courier" in folded:
        return "Courier/Courier New"
    if "liberationserif" in folded or "times" in folded:
        return "Times/Times New Roman"
    if "liberationsans" in folded or "arial" in folded or "helvetica" in folded:
        return "Arial/Helvetica"
    return None


def style_of(base):
    folded = base.lower()
    bold = "bold" in folded or "black" in folded
    italic = "italic" in folded or "oblique" in folded
    if bold and italic:
        return "BoldItalic"
    if bold:
        return "Bold"
    if italic:
        return "Italic"
    return "Regular"


def model_font_path(family, style):
    stem = FAMILY_FONT.get(family)
    if not stem:
        return None
    path = FONTS / f"{stem}-{style}.ttf"
    return path if path.is_file() else None


def package_versions():
    versions = {"python": platform.python_version()}
    modules = {
        "numpy": "numpy",
        "pymupdf": "fitz",
        "fonttools": "fontTools",
        "pillow": "PIL",
        "pandas": "pandas",
        "pdfrw": "pdfrw",
        "requests": "requests",
    }
    for label, module_name in modules.items():
        try:
            module = __import__(module_name)
        except Exception:
            versions[label] = None
            continue
        if label == "pymupdf":
            versions[label] = str(getattr(module, "VersionBind", None) or module.__version__)
        else:
            versions[label] = str(getattr(module, "__version__", "present"))
    return versions


def load_env():
    path = RESULTS / "env.json"
    if path.is_file():
        return json.loads(path.read_text())
    return {"seed": SEED}


def write_env(updates):
    RESULTS.mkdir(parents=True, exist_ok=True)
    env = load_env()
    env["seed"] = SEED
    env["python"] = sys.version.split()[0]
    env["packages"] = package_versions()
    for key, value in updates.items():
        if isinstance(value, dict) and isinstance(env.get(key), dict):
            env[key].update(value)
        else:
            env[key] = value
    (RESULTS / "env.json").write_text(json.dumps(env, indent=1, sort_keys=True) + "\n")


def census_names(limit=50000):
    """Alphabetic census surnames in file order. Caller must not print them."""
    import csv
    digest = sha256_file(CENSUS)
    if digest != CENSUS_SHA:
        raise SystemExit("census sha256 mismatch")
    names = []
    with open(CENSUS, newline="") as handle:
        for row in csv.DictReader(handle):
            if row["name"].isalpha():
                names.append(row["name"].title())
            if len(names) >= limit:
                break
    return names
