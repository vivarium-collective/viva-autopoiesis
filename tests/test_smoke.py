"""Fast, dependency-light smoke tests over the workspace and package.

These do NOT run simulations (the science checks in .github/workflows/check.yml do that).
They verify the repo is internally consistent: the package imports, the kernels compile,
and every investigation/study manifest parses and is wired up.

Run: uv run --with pytest python -m pytest    (or: pytest)
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "viva_autopoiesis"
INV = ROOT / "workspace" / "investigations" / "autopoiesis"


def _load(p: Path):
    with p.open() as fh:
        return yaml.safe_load(fh)


def test_workspace_yaml_declares_package():
    ws = _load(ROOT / "workspace.yaml")
    assert ws["package_path"] == "viva_autopoiesis"
    assert (ROOT / ws["package_path"] / "__init__.py").exists()


def test_investigation_parses_and_has_studies():
    inv = _load(INV / "investigation.yaml")
    assert inv["name"] == "autopoiesis"
    assert inv["question"]
    assert inv["hypothesis"]
    assert len(inv["studies"]) >= 8


@pytest.mark.parametrize("module", [
    "domain", "assembly", "vesicles", "polar", "particles",
    "phase", "isolation", "reference", "equilibrium",
])
def test_composite_modules_import(module):
    __import__(f"viva_autopoiesis.{module}")


def test_every_built_study_dir_exists_and_parses():
    inv = _load(INV / "investigation.yaml")
    built = [s for s in inv["studies"] if (INV / "studies" / s).is_dir()]
    assert built, "expected at least one built study on disk"
    for slug in built:
        study = INV / "studies" / slug / "study.yaml"
        if study.exists():  # some planned studies carry only a protocol
            data = _load(study)
            assert data["name"] == slug
            assert data["investigation"] == "autopoiesis"


def test_model_versions_bind_to_listed_studies():
    inv = _load(INV / "investigation.yaml")
    listed = set(inv["studies"])
    for mv in inv.get("model_versions", []):
        for b in mv.get("bound_to", []):
            assert b["study"] in listed, f"{mv['id']} binds unknown study {b['study']}"


@pytest.mark.skipif(shutil.which("g++") is None and shutil.which("c++") is None,
                    reason="no C++ compiler on PATH")
@pytest.mark.parametrize("cpp", sorted(p.name for p in PKG.glob("*.cpp")))
def test_kernels_compile(cpp):
    cxx = shutil.which("g++") or shutil.which("c++")
    r = subprocess.run([cxx, "-std=c++17", "-O2", "-fsyntax-only", str(PKG / cpp)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
