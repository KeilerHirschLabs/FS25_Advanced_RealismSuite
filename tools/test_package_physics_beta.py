"""Regression checks for the Physics Beta package contract."""
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import package_physics_beta as package


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.payload = {name: b"fixture" for name in package.PHYSICS_FILES}
        self.payload[package.NOTICE] = b"fixture notice"
        refs = "".join(f'<sourceFile filename="{name}"/>' for name in sorted(package.SCRIPTS))
        self.payload["modDesc.xml"] = (
            '<modDesc><iconFilename>icon_ARS.dds</iconFilename><extraSourceFiles>'
            + refs + "</extraSourceFiles></modDesc>"
        ).encode()

    def test_valid_fixture(self):
        package.validate_payload(self.payload, b"fixture")

    def test_missing_notice(self):
        del self.payload[package.NOTICE]
        with self.assertRaisesRegex(ValueError, "file set"):
            package.validate_payload(self.payload, b"fixture")

    def test_mismatched_license(self):
        with self.assertRaisesRegex(ValueError, "LICENSE differs"):
            package.validate_payload(self.payload, b"other")

    def test_unexpected_member(self):
        self.payload["private.log"] = b"unexpected"
        with self.assertRaisesRegex(ValueError, "file set"):
            package.validate_payload(self.payload, b"fixture")

    def test_invalid_moddesc_reference(self):
        self.payload["modDesc.xml"] = self.payload["modDesc.xml"].replace(
            b"icon_ARS.dds", b"missing.dds"
        )
        with self.assertRaisesRegex(ValueError, "references"):
            package.validate_payload(self.payload, b"fixture")

    def test_committed_package_bytes_and_exclusive_output(self):
        with tempfile.TemporaryDirectory() as temp:
            paths = [Path(temp) / "lf.zip", Path(temp) / "crlf.zip"]
            commits = []
            for path, eol, autocrlf in zip(paths, ("lf", "crlf"), ("false", "true")):
                with patch.dict(os.environ, {
                    "GIT_CONFIG_COUNT": "2",
                    "GIT_CONFIG_KEY_0": "core.autocrlf",
                    "GIT_CONFIG_VALUE_0": autocrlf,
                    "GIT_CONFIG_KEY_1": "core.eol",
                    "GIT_CONFIG_VALUE_1": eol,
                }):
                    commits.append(package.build(package.ROOT, path))
            self.assertEqual(*commits)
            self.assertEqual(paths[0].read_bytes(), paths[1].read_bytes())
            with ZipFile(paths[0]) as archive:
                self.assertIsNone(archive.testzip())
                self.assertEqual(set(archive.namelist()), package.PHYSICS_FILES | {package.NOTICE})
                for name in archive.namelist():
                    source = name if name == package.NOTICE else "physics-beta/" + name
                    self.assertEqual(archive.read(name), package.git(
                        package.ROOT, "show", commits[0] + ":" + source
                    ), name)
            before = paths[0].read_bytes()
            with self.assertRaises(FileExistsError):
                package.build(package.ROOT, paths[0])
            self.assertEqual(paths[0].read_bytes(), before)
