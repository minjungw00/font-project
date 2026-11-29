#!/usr/bin/env python3
"""Package verified development fonts and notices for local release review."""
import argparse
import json
import shutil
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from fontTools.ttLib import TTFont

if __package__:
    from . import project
else:
    import project


UPSTREAM_NOTICES = (
    "Apache-2.0.txt",
    "Brand-Rights.md",
    "Codicons-0.0.45-LICENSE.txt",
    "Devicon-2.17.0.txt",
    "Devicons-Legacy-LICENSE.txt",
    "FontAwesomeExtension-MIT.txt",
    "FontLogos-1.4.0.txt",
    "Hack-LICENSE.md",
    "MaterialDesign-Brand-Logo.csv",
    "NerdFonts-Codicons.txt",
    "NerdFonts-FontAwesome.txt",
    "NerdFonts-Glyph-Sources.md",
    "NerdFonts-License-Audit.md",
    "NerdFonts-MaterialDesignIcons.txt",
    "NerdFonts-Octicons.txt",
    "NerdFonts-Pomicons.txt",
    "NerdFonts-PowerlineExtra.txt",
    "NerdFonts-PowerlineSymbols.txt",
    "README.md",
    "Seti-UI-0.8.1.txt",
    "UnicodeIEC.txt",
    "WeatherIcons-2.0.10-README.md",
)


def write_archive(archive_path, files):
    with ZipFile(archive_path, "w") as archive:
        for name, path in sorted(files.items()):
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = ZIP_DEFLATED
            with path.open("rb") as source, archive.open(info, "w") as entry:
                shutil.copyfileobj(source, entry)
    with ZipFile(archive_path) as archive:
        corrupt = archive.testzip()
        if corrupt:
            raise RuntimeError(f"Corrupt archive member: {corrupt}")


def package_preview(output):
    if output.exists():
        raise FileExistsError(f"Preview archive already exists: {output}")
    root = project.ROOT
    styles = project.CONFIG["styles"]
    version = project.CONFIG["version"]
    font_paths = [(style, project.DIST / project.font_filename(style)) for style in styles]
    files = {
        "README.md": root / "docs/PREVIEW.md",
        "sources.json": root / "config/sources.json",
        "specimen.txt": root / "tests/specimen.txt",
        "supported-characters.txt": root / "tests/supported-characters.txt",
        "LICENSES/README.md": root / "LICENSES/README.md",
        "LICENSES/Sarasa-OFL.txt": project.SARASA_LICENSE,
        "LICENSES/NerdFonts-SymbolsOnly-MIT.txt": project.VENDOR / "symbols/LICENSE",
    }
    files.update((f"fonts/{path.name}", path) for _, path in font_paths)
    for notice in UPSTREAM_NOTICES:
        name = f"LICENSES/upstream/{notice}"
        files[name] = root / name
    for path in files.values():
        if not path.is_file():
            raise FileNotFoundError(f"Required preview input is missing: {path}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        for name, source in files.items():
            target = work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
            files[name] = target
        license_path = work / "LICENSES/OFL.txt"
        license_path.write_text(project.font_license(), encoding="utf-8", newline="\n")
        files["LICENSES/OFL.txt"] = license_path

        manifest = {
            "family": project.CONFIG["family"],
            "version": version,
            "status": "local-preview",
            "fonts": [],
        }
        for style, source in font_paths:
            name = f"fonts/{source.name}"
            target = files[name]
            project.verify(style, target, require_current=True)
            with TTFont(target, lazy=True) as font:
                glyphs = font["maxp"].numGlyphs
                manifest["fonts"].append({
                    "file": name,
                    "style": style,
                    "glyphs": glyphs,
                    "glyph_slots_remaining": project.MAX_GLYPHS - glyphs,
                    "codepoints": len(project.cmap(font)),
                    "ivs_sequences": len(project.uv_keys(font)),
                })
        manifest_path = work / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
        files["manifest.json"] = manifest_path
        sums = work / "SHA256SUMS.txt"
        sums.write_text("".join(f"{project.digest(path)}  {name}\n"
                                for name, path in sorted(files.items())), encoding="ascii")
        files["SHA256SUMS.txt"] = sums
        candidate = work / "preview.zip"
        write_archive(candidate, files)
        output.hardlink_to(candidate)
    print(f"Preview archive: {output}")
    print(f"SHA-256: {project.digest(output)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stem = project.normalized(project.CONFIG["family"])
    version = project.CONFIG["version"]
    parser.add_argument("--output", type=Path, default=project.DIST / f"{stem}-{version}-preview.zip")
    package_preview(parser.parse_args().output)


if __name__ == "__main__":
    main()
