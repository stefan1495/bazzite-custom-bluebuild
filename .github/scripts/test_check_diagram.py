import unittest
from unittest.mock import patch

from check_diagram import DIAGRAM, REVIEWED, check, only_pin_updated


class DiagramCheckTests(unittest.TestCase):
    def test_relevant_changes_require_update_or_review(self):
        paths = b"system_files/etc/example.conf\0"
        for body, expected in (("", 1), (REVIEWED.replace("[x]", "[ ]"), 1), (REVIEWED, 0)):
            with self.subTest(body=body), patch("check_diagram.git", side_effect=[b"base\n", paths]):
                self.assertEqual(check("main", "pr", body)[0], expected)

    def test_documentation_change_does_not_require_review(self):
        with patch("check_diagram.git", side_effect=[b"base\n", b"README.md\0"]):
            self.assertEqual(check("main", "pr", "")[0], 0)

    def test_diagram_update_passes_but_deletion_fails(self):
        path = DIAGRAM.encode()
        for tree, expected in ((path + b"\n", 0), (b"", 1)):
            with self.subTest(tree=tree), patch("check_diagram.git", side_effect=[b"base\n", path + b"\0", tree]):
                self.assertEqual(check("main", "pr", "")[0], expected)

    def test_known_version_bumps_pass_only_when_the_pin_is_the_only_change(self):
        packages = "build_files/scripts/30-install-packages.sh"
        proton = b'PROTON_PASS_URL="https://proton.me/download/pass/linux/proton-pass-1.46.0-1.x86_64.rpm"\n'
        moonshine = b'MOONSHINE_VERSION="v0.23.0"\nMOONSHINE_SHA256="' + b"a" * 64 + b'"\n'
        updated = b'MOONSHINE_VERSION="v0.24.0"\nMOONSHINE_SHA256="' + b"b" * 64 + b'"\n'
        pins = [
            (
                "Containerfile",
                b"ARG SYSTEM_BRIDGE_VERSION=5.34.0\n",
                b"ARG SYSTEM_BRIDGE_VERSION=5.35.0\n",
            ),
            (
                "build_files/helpers/build-system-bridge-source.sh",
                b"source_pin=5.34.0@" + b"a" * 40 + b"\n",
                b"source_pin=5.35.0@" + b"b" * 40 + b"\n",
            ),
            (packages, proton + moonshine, proton.replace(b"1.46.0", b"1.47.0") + moonshine),
            (packages, proton + moonshine, proton + updated),
        ]
        for path, before, after in pins:
            with self.subTest(path=path):
                with patch("check_diagram.git", side_effect=[b"", before, after]):
                    self.assertTrue(only_pin_updated("base", "pr", path))
                with patch("check_diagram.git", side_effect=[b"", before, after + b"additional build step\n"]):
                    self.assertFalse(only_pin_updated("base", "pr", path))
                with patch("check_diagram.git", return_value=b" delete mode 100644\n"):
                    self.assertFalse(only_pin_updated("base", "pr", path))


if __name__ == "__main__":
    unittest.main()
