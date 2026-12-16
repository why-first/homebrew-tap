from __future__ import annotations

import json
import re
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
        raise OSError(f"HTTP 404: {url}")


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
        _ = incomplete.pop(f"{server.name}-v1.2.3-x86_64-unknown-linux-musl.tar.gz")
        with self.assertRaises(ValueError):
            _ = subject.render(server, "v1.2.3", incomplete)


class UpdateTest(unittest.TestCase):
    def test_writes_new_formulae_then_reports_only_changes(self) -> None:
        tags = {server.name: "v1.0.0" for server in subject.SERVERS}
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            self.assertEqual(subject.update(folder, FakeGitHub(tags)), ([f"update {s.name} to 1.0.0" for s in subject.SERVERS], []))
            self.assertEqual(subject.update(folder, FakeGitHub(tags)), ([], []))
            tags["why-mcp"] = "v1.1.0"
            self.assertEqual(subject.update(folder, FakeGitHub(tags)), (["update why-mcp to 1.1.0"], []))
            self.assertIn("/v1.1.0/why-mcp-v1.1.0-", (folder / "why-mcp.rb").read_text(encoding="utf-8"))

    def test_calls_a_template_change_at_the_same_version_a_regeneration(self) -> None:
        tags = {server.name: "v1.0.0" for server in subject.SERVERS}
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            _ = subject.update(folder, FakeGitHub(tags))
            formula = folder / "why-mcp.rb"
            _ = formula.write_text(formula.read_text(encoding="utf-8").replace("  livecheck", "  # old\n  livecheck"), encoding="utf-8")
            self.assertEqual(subject.update(folder, FakeGitHub(tags)), (["regenerate why-mcp"], []))

    def test_updates_the_other_servers_when_one_release_is_broken(self) -> None:
        tags = {server.name: "v1.0.0" for server in subject.SERVERS if server.name != "why-mcp"}
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            changes, errors = subject.update(folder, FakeGitHub(tags))
            self.assertEqual(changes, ["update agent-feedback-mcp to 1.0.0"])
            self.assertEqual(len(errors), 1)
            self.assertTrue(errors[0].startswith("why-mcp: "))
            self.assertFalse((folder / "why-mcp.rb").exists())

    def test_removes_the_formula_of_a_server_that_left_the_tap(self) -> None:
        tags = {server.name: "v1.0.0" for server in subject.SERVERS}
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            _ = (folder / "gone-mcp.rb").write_text("class GoneMcp < Formula\nend\n", encoding="utf-8")
            changes, _errors = subject.update(folder, FakeGitHub(tags))
            self.assertIn("remove gone-mcp", changes)
            self.assertFalse((folder / "gone-mcp.rb").exists())


class CommittedFormulaeTest(unittest.TestCase):
    def test_match_the_template_for_their_release(self) -> None:
        directory = Path(__file__).resolve().parents[2] / "Formula"
        self.assertEqual(sorted(path.name for path in directory.glob("*.rb")), sorted(f"{s.name}.rb" for s in subject.SERVERS))
        for server in subject.SERVERS:
            committed = (directory / f"{server.name}.rb").read_text(encoding="utf-8")
            tag = subject.written_tag(committed)
            if tag is None:
                self.fail(f"{server.name}: no release URL")
            checksums = dict(re.findall(r'url ".*/([^/"]+)"\n\s+sha256 "([0-9a-f]+)"', committed))
            self.assertEqual(committed, subject.render(server, tag, checksums), f"regenerate {server.name}")


if __name__ == "__main__":
    _ = unittest.main()
