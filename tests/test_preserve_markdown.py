"""Build actual sites so links, Markdown frontmatter and static file copies agree."""

from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, skipUnless

from mkdocs.commands.build import build
from mkdocs.config import load_config
from mkdocs.structure.files import File

SKILL = b"---\r\nname: report\r\ndescription: Summarize a table.\r\n---\r\n# Report\r\n"
PATH = "skills/report/SKILL.md"


class PreserveMarkdownTests(TestCase):
    def build_site(self, options, directory_urls=True, site_config="", skill_path=PATH):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        docs = root / "docs"
        (docs / skill_path).parent.mkdir(parents=True)
        (docs / skill_path).write_bytes(SKILL)
        (docs / "index.md").write_text(
            f"# Guide\n\n[Download]({skill_path})\n", encoding="utf-8"
        )
        config = root / "mkdocs.yml"
        config.write_text(
            "site_name: Guide\nsite_url: https://example.org/manual/\n"
            f"use_directory_urls: {str(directory_urls).lower()}\n"
            f"{site_config}"
            f"plugins:\n  - llmstxt-md:\n{options}",
            encoding="utf-8",
        )
        build(load_config(config_file=str(config)))
        return root / "site"

    def test_preserve_skill_as_a_download(self):
        site = self.build_site(
            '      preserve_markdown: ["skills/*/SKILL.md"]\n'
            "      sections:\n        Downloads:\n"
            f"          - {PATH}: Get the report skill\n"
        )
        self.assertEqual((site / PATH).read_bytes(), SKILL)
        self.assertFalse((site / "skills/report/SKILL").exists())
        self.assertIn(f'href="{PATH}"', (site / "index.html").read_text("utf-8"))
        index = (site / "llms.txt").read_text("utf-8")
        self.assertIn(
            f"(https://example.org/manual/{PATH}): Get the report skill", index
        )
        self.assertNotIn(".md.md", index)

    def test_preserve_without_sections_or_directory_urls(self):
        site = self.build_site(f"      preserve_markdown: [{PATH}]\n", False)
        self.assertEqual((site / PATH).read_bytes(), SKILL)
        self.assertFalse((site / "skills/report/SKILL.html").exists())
        self.assertIn(
            f"(https://example.org/manual/{PATH})",
            (site / "llms.txt").read_text("utf-8"),
        )
        self.assertIn("# Guide", (site / "index.md").read_text("utf-8"))

    def test_root_download_is_independent_of_rendered_markdown_urls(self):
        site = self.build_site(
            "      preserve_markdown: [SKILL.md]\n      enable_markdown_urls: false\n",
            skill_path="SKILL.md",
        )
        self.assertEqual((site / "SKILL.md").read_bytes(), SKILL)
        self.assertFalse((site / "index.md").exists())
        self.assertIn('href="SKILL.md"', (site / "index.html").read_text("utf-8"))
        self.assertIn(
            "(https://example.org/manual/SKILL.md)",
            (site / "llms.txt").read_text("utf-8"),
        )

    def test_sections_still_control_which_files_are_indexed(self):
        site = self.build_site(
            f"      preserve_markdown: [{PATH}]\n"
            "      sections:\n        Guide: [index.md]\n"
        )
        self.assertEqual((site / PATH).read_bytes(), SKILL)
        self.assertNotIn(PATH, (site / "llms.txt").read_text("utf-8"))
        self.assertNotIn("name: report", (site / "llms-full.txt").read_text("utf-8"))

    @skipUnless(hasattr(File, "generated"), "draft_docs requires MkDocs 1.6")
    def test_draft_is_neither_published_nor_linked(self):
        site = self.build_site(
            f"      preserve_markdown: [{PATH}]\n"
            f"      sections:\n        Downloads: [{PATH}]\n",
            site_config=f"draft_docs: {PATH}\n",
        )
        self.assertFalse((site / PATH).exists())
        self.assertNotIn(PATH, (site / "llms.txt").read_text("utf-8"))

    def test_default_still_renders_every_page(self):
        site = self.build_site("      enable_markdown_urls: true\n")
        self.assertTrue((site / "skills/report/SKILL/index.html").is_file())
        self.assertTrue((site / "skills/report/SKILL/index.md").is_file())
        self.assertFalse((site / PATH).exists())
