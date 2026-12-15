from __future__ import annotations

import json
import sys
import tempfile
import unittest
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING, final

sys.path.insert(0, str(Path(__file__).resolve().parent))

if TYPE_CHECKING:
    from . import update_formulae as subject
else:
    subject = import_module("update_formulae")

TARGETS = subject.TARGETS.values()


def sums(name: str, tag: str) -> str:
    return "".join(f"{index:064x}  {name}-{tag}-{target}.tar.gz\n" for index, target in enumerate(TARGETS, start=1))


@final
class FakeGitHub:
    def __init__(self, tags: dict[str, str]) -> None:
        self.tags = tags

    def __call__(self, url: str) -> bytes:
        for name, tag in self.tags.items():
            if url == f"https://api.github.com/repos/why-first/{name}/releases/latest":
                return json.dumps({"tag_name": tag}).encode()
            if url == f"https://github.com/why-first/{name}/releases/download/{tag}/SHA256SUMS":
                return sums(name, tag).encode()
        raise AssertionError(f"unexpected request: {url}")


class ParseChecksumsTest(unittest.TestCase):
    def test_reads_text_and_binary_mode_lines_and_skips_others(self) -> None:
        text = "aa  one.tar.gz\nbb *two.tar.gz\n\nmalformed\n"
        self.assertEqual(subject.parse_checksums(text), {"one.tar.gz": "aa", "two.tar.gz": "bb"})


class RenderTest(unittest.TestCase):
    def test_lists_every_platform_with_its_url_and_checksum(self) -> None:
        server = subject.SERVERS[0]
        formula = subject.render(server, "v1.2.3", subject.parse_checksums(sums(server.name, "v1.2.3")))
        for index, target in enumerate(TARGETS, start=1):
            self.assertIn(
                f'url "https://github.com/why-first/{server.name}/releases/download/v1.2.3/{server.name}-v1.2.3-{target}.tar.gz"', formula
            )
            self.assertIn(f'sha256 "{index:064x}"', formula)
        self.assertIn(f"class {server.class_name} < Formula", formula)

    def test_refuses_a_release_without_an_archive_for_a_platform(self) -> None:
        server = subject.SERVERS[0]
        incomplete = subject.parse_checksums(sums(server.name, "v1.2.3"))
        _ = incomplete.pop(f"{server.name}-v1.2.3-x86_64-unknown-linux-gnu.tar.gz")
        with self.assertRaises(ValueError):
            _ = subject.render(server, "v1.2.3", incomplete)


class UpdateTest(unittest.TestCase):
    def test_writes_new_formulae_then_reports_only_changes(self) -> None:
        tags = {server.name: "v1.0.0" for server in subject.SERVERS}
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            self.assertEqual(subject.update(folder, FakeGitHub(tags)), [f"{server.name} to 1.0.0" for server in subject.SERVERS])
            self.assertEqual(subject.update(folder, FakeGitHub(tags)), [])
            tags["why-mcp"] = "v1.1.0"
            self.assertEqual(subject.update(folder, FakeGitHub(tags)), ["why-mcp to 1.1.0"])
            self.assertIn("/v1.1.0/why-mcp-v1.1.0-", (folder / "why-mcp.rb").read_text(encoding="utf-8"))


if __name__ == "__main__":
    _ = unittest.main()
