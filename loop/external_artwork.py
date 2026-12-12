"""Read and package a selected icon from the external asset catalog."""

from contextlib import closing
from hashlib import sha256
import os
from pathlib import Path
import sqlite3
from tempfile import NamedTemporaryFile


def load_external_icon(root, asset_id: str) -> dict:
    """Return a verified MIT icon using the external catalog's exact string ID."""
    root = Path(root).resolve()
    uri = (root / "assets.sqlite3").as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as con:
        con.row_factory = sqlite3.Row
        row = con.execute(
            """SELECT id, relative_path, sha256, source_collection, source_url,
                      source_version, license_spdx, license_evidence
               FROM assets WHERE id = ? AND category = '图标' AND license_spdx = 'MIT'""",
            (asset_id,),
        ).fetchone()
    if row is None:
        raise ValueError(f"找不到可用的 MIT 图标：{asset_id}")
    relative = Path(row["relative_path"])
    path = (root / relative).resolve()
    if relative.anchor or not path.is_relative_to(root):
        raise ValueError(f"素材文件路径超出素材库：{asset_id}")
    if sha256(path.read_bytes()).hexdigest() != row["sha256"]:
        raise ValueError(f"素材文件校验失败：{asset_id}")
    return dict(row, path=path.as_posix())


def package_external_icon(source, expected_sha: str, out_dir) -> str:
    """Copy the verified bytes beside the exported chart and return its image path."""
    data = Path(source).read_bytes()
    if sha256(data).hexdigest() != expected_sha:
        raise ValueError(f"导出前素材文件发生变化：{source}")
    folder = Path(out_dir).resolve() / "external-assets"
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"{expected_sha}.png"
    temporary = None
    try:
        with NamedTemporaryFile(dir=folder, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(data)
        os.replace(temporary, target)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    project_root = Path(__file__).resolve().parents[1]
    return (target.relative_to(project_root) if target.is_relative_to(project_root)
            else target).as_posix()
