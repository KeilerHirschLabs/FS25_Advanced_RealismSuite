"""Build the committed ARS Physics Beta payload, with exact project notices."""
import argparse
from pathlib import Path
import subprocess
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = {
    "scripts/ARSBootstrap.lua",
    "scripts/ARSCore.lua",
    "scripts/ARSPhysics.lua",
}
PHYSICS_FILES = {"LICENSE", "README.md", "icon_ARS.dds", "modDesc.xml"} | SCRIPTS
NOTICE = "THIRD_PARTY_NOTICES.md"


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def committed_payload(root):
    commit = git(root, "rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    tree = git(root, "ls-tree", "-r", "-z", commit, "--", "physics-beta", "LICENSE", NOTICE)
    blobs = {}
    for entry in tree.split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, kind, oid = metadata.split()
        path = raw_path.decode("utf-8")
        if mode not in (b"100644", b"100755") or kind != b"blob" or path in blobs:
            raise ValueError(f"Unexpected Git entry: {path}")
        blobs[path] = git(root, "cat-file", "blob", oid.decode("ascii"))
    expected = {"LICENSE", NOTICE} | {"physics-beta/" + name for name in PHYSICS_FILES}
    if set(blobs) != expected:
        raise ValueError("Unexpected committed Physics Beta file set")
    payload = {name: blobs["physics-beta/" + name] for name in PHYSICS_FILES}
    payload[NOTICE] = blobs[NOTICE]
    validate_payload(payload, blobs["LICENSE"])
    return commit, payload


def validate_payload(payload, root_license):
    if set(payload) != PHYSICS_FILES | {NOTICE}:
        raise ValueError("Unexpected package file set")
    if not root_license or payload["LICENSE"] != root_license:
        raise ValueError("Physics Beta LICENSE differs from project LICENSE")
    if not payload[NOTICE].strip():
        raise ValueError("Missing third-party notices")
    desc = ElementTree.fromstring(payload["modDesc.xml"])
    sources = [entry.get("filename") for entry in desc.findall("extraSourceFiles/sourceFile")]
    if (desc.tag != "modDesc" or desc.findtext("iconFilename") != "icon_ARS.dds"
            or len(sources) != len(SCRIPTS) or set(sources) != SCRIPTS):
        raise ValueError("modDesc payload references differ from the committed package contract")


def build(root, destination):
    commit, payload = committed_payload(root)
    with ZipFile(destination, "x") as archive:
        for name, content in sorted(payload.items()):
            entry = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content, compress_type=ZIP_DEFLATED, compresslevel=9)
    return commit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="New ZIP file")
    args = parser.parse_args()
    print("SourceRevision=" + build(ROOT, args.destination))
