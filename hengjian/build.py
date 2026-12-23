"""Build the Hengjian overlay for unsigned DSH 0.3.0-rc.4 Windows x64."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parent
ICONS = ROOT / "icons"
BRAND = "衡鉴专属构建".encode()
PROFILE = "Data/profiles/desktop/"
PLUGIN = PROFILE + "node_modules/dsh-hengjian-brand/"


def mark(suffix):
    svg = ET.parse(ICONS / "SVG" / f"衡鉴_{suffix}.svg").getroot()
    parts = []
    for node in svg:
        tag = node.tag.split("}")[-1]
        if tag in ("rect", "path"):
            props = json.dumps(node.attrib).replace("fill-rule", "fillRule")
            parts.append(f'jsx("{tag}",{props})')
    if len(parts) < 2:
        raise ValueError("Incomplete logo")
    return ('({size})=>jsxs("svg",{width:size,height:size,viewBox:'
            + json.dumps(svg.attrib["viewBox"])
            + ',role:"img","aria-label":"衡鉴",style:{display:"block",flexShrink:0},children:['
            + ",".join(parts) + "]})")


def desktop_assets(blob):
    """Append replacements and update ASAR offsets and per-file integrity."""
    _, header_size, _, length = struct.unpack_from("<4I", blob)
    tree = json.loads(blob[16:16 + length])
    start = 8 + header_size
    changes = {
        "renderer/assets/welcome-brand.svg": "衡鉴.svg",
        "dsh/node_modules/@deepseek-ai/dsh-web-frontend/dist/favicon.svg": "衡鉴_16.svg",
        "dsh/node_modules/@deepseek-ai/dsh-web-frontend/dist/favicon-dark.svg": "衡鉴_16.svg",
    }
    for name in ["main.js", "preload-app.cjs", "preload-welcome.cjs"]:
        changes["lib/" + name] = None
    changes["dsh/node_modules/@deepseek-ai/dsh-client-locale/lib/client.js"] = None
    changes["dsh/node_modules/@deepseek-ai/dsh-web-frontend/dist/index.html"] = None
    for name, svg in changes.items():
        entry = tree
        for part in name.split("/"):
            entry = entry["files"][part]
        pos = start + int(entry["offset"])
        old = bytes(blob[pos:pos + entry["size"]])
        integrity = entry["integrity"]
        if hashlib.sha256(old).hexdigest() != integrity["hash"]:
            raise ValueError("Invalid ASAR integrity: " + name)
        if svg:
            new = (ICONS / "SVG" / svg).read_bytes()
        elif name.startswith("lib/"):
            new = re.sub(rb'(?m)^\s*\w+: "[^"\n]*DeepSeek Harness[^"\n]*",?',
                         lambda m: m[0].replace(b"DeepSeek Harness", BRAND), old)
            if new.count(BRAND) < 88:
                raise ValueError("Unsupported desktop translations")
        elif name.endswith(".js"):
            new = re.sub(rb'"brand.localBuild":\x60[^\x60]+\x60',
                         b'"brand.localBuild":' + bytes([96]) + BRAND + bytes([96]), old)
            if new.count(BRAND) < 8:
                raise ValueError("Unsupported client translations")
        else:
            new = old.replace(b"DSH Local Build", BRAND)
        if new == old:
            continue
        block = integrity["blockSize"]
        integrity["hash"] = hashlib.sha256(new).hexdigest()
        integrity["blocks"] = [hashlib.sha256(new[i:i + block]).hexdigest()
                               for i in range(0, len(new), block)]
        entry.update(offset=str(len(blob) - start), size=len(new))
        blob.extend(new)
    head = json.dumps(tree, ensure_ascii=False, separators=(",", ":")).encode()
    length = len(head)
    pad = (-length) % 4
    return struct.pack("<4I", 4, 8 + length + pad, 4 + length + pad, length) + head + bytes(pad) + blob[start:]


def make_overlay(tmp, exe, key):
    csc = Path(os.environ["WINDIR"]) / "Microsoft.NET/Framework64/v4.0.30319/csc.exe"
    launcher = tmp / "launcher.exe"
    subprocess.run([csc, "/nologo", "/codepage:65001", "/target:winexe",
                    f"/out:{launcher}", ROOT / "Launcher.cs"], check=True)
    exe_in = tmp / "app.exe"
    exe_in.write_bytes(exe)
    files = {}
    for source, name in [(exe_in, "App/DeepSeek Harness.exe"), (launcher, "启动衡鉴.exe")]:
        output = tmp / ("branded-" + source.name)
        subprocess.run(["node", ROOT / "icon.mjs", source, output], check=True)
        files[name] = output.read_bytes()
    for folder, dest, names in [
        ("profile", PROFILE, ["cordis.yml", "cordis.patch.yml", "package.json.in"]),
        ("brand", PLUGIN, ["bundle.yml", "index.js", "client.js.in", "package.json.in"]),
    ]:
        for name in names:
            text = (ROOT / folder / name).read_text(encoding="utf8")
            if name == "client.js.in":
                text = text.replace("SIDEBAR_MARK", mark("24与48")).replace("HERO_MARK", mark("32与64"))
            files[dest + name.removesuffix(".in")] = text.encode()
    files["使用说明.txt"] = (ROOT / "使用说明.txt").read_bytes()
    files["App/resources/tray.ico"] = (ICONS / "Hengjian.ico").read_bytes()
    files["App/resources/icon.png"] = (ICONS / "PNG/衡鉴_512.png").read_bytes()
    files["Data/.credentials.yaml"] = ("version: 1\nrefs:\n  HENGJIAN_NEW_API_KEY: "
                                      + json.dumps(key) + "\n").encode()
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--dry-run", action="store_true", help="use a nonfunctional placeholder")
    args = parser.parse_args()
    key = os.environ.pop("HENGJIAN_NEW_API_KEY", "")
    if args.dry_run:
        key = "NOT_A_REAL_KEY"
    elif not key or any(c.isspace() for c in key):
        parser.error("Set HENGJIAN_NEW_API_KEY or use --dry-run")
    output = args.output.resolve()
    if ROOT.parent in output.parents or output.exists() or output.suffix.lower() != ".zip":
        parser.error("Use a new ZIP path outside the repository")
    with tempfile.TemporaryDirectory(dir=output.parent) as work, zipfile.ZipFile(args.source) as src:
        tmp = Path(work)
        prefix = "App/" if "App/DeepSeek Harness.exe" in src.namelist() else ""
        files = make_overlay(tmp, src.read(prefix + "DeepSeek Harness.exe"), key)
        files["App/resources/app.asar"] = desktop_assets(bytearray(src.read(prefix + "resources/app.asar")))
        archive = tmp / "packed.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=2) as dst:
            for item in src.infolist():
                if not item.filename.startswith(prefix) or item.is_dir():
                    continue
                rel = item.filename[len(prefix):]
                if "\\" in rel or ":" in rel or ".." in PurePosixPath(rel).parts or rel.startswith("/"):
                    raise ValueError("Unsafe ZIP entry")
                name = "App/" + rel
                if name not in files:
                    with src.open(item) as inp, dst.open(name, "w") as out:
                        shutil.copyfileobj(inp, out, 1024 * 1024)
            for name, data in files.items():
                dst.writestr(name, data)
        with zipfile.ZipFile(archive) as result:
            if len(set(result.namelist())) != len(result.namelist()) or result.testzip():
                raise ValueError("ZIP verification failed")
        archive.rename(output)
    print(output)


if __name__ == "__main__":
    main()
