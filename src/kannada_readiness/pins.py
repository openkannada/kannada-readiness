# SPDX-FileCopyrightText: 2026 The Open Kannada Authors
# SPDX-License-Identifier: MIT OR Apache-2.0

"""Pinned inputs from `sources.toml`: files in other repositories at a commit, and checked downloads."""

from __future__ import annotations

import hashlib
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .http import Client


@dataclass(frozen=True)
class RepoPin:
    """A GitHub repository at 1 commit. A sibling clone is read first, since a commit may not be
    pushed yet; otherwise the file comes from the GitHub API through `gh`."""

    name: str
    repo: str
    ref: str
    clone: str

    @property
    def url(self) -> str:
        return f"https://github.com/{self.repo}/tree/{self.ref}"

    def read(self, root: Path, path: str) -> bytes:
        clone = (root / self.clone).resolve() if self.clone else None
        if clone and (clone / ".git").exists():
            shown = subprocess.run(
                ["git", "-C", str(clone), "show", f"{self.ref}:{path}"], capture_output=True, check=False
            )
            if shown.returncode == 0:
                return shown.stdout
        return subprocess.run(
            [
                "gh",
                "api",
                "-H",
                "Accept: application/vnd.github.raw",
                f"repos/{self.repo}/contents/{path}?ref={self.ref}",
            ],
            capture_output=True,
            check=True,
        ).stdout


@dataclass(frozen=True)
class Download:
    name: str
    url: str
    sha256: str
    filename: str

    def fetch(self, client: Client, into: Path) -> Path:
        """The file, downloaded once and checked against its SHA-256."""
        path = into / self.filename
        if not path.exists():
            into.mkdir(parents=True, exist_ok=True)
            path.write_bytes(client.get(self.url, timeout=600))
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != self.sha256:
            raise ValueError(f"{path} has SHA-256 {digest}, expected {self.sha256}")
        return path


@dataclass(frozen=True)
class Pins:
    repos: dict[str, RepoPin]
    downloads: dict[str, Download]
    live: dict[str, str]

    @classmethod
    def load(cls, path: Path) -> Pins:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        repos = {name: RepoPin(name=name, **fields) for name, fields in data.get("repo", {}).items()}
        downloads = {name: Download(name=name, **fields) for name, fields in data.get("download", {}).items()}
        return cls(repos, downloads, data.get("live", {}))
