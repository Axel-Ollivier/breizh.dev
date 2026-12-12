"""Exercise the actual legacy mini-app driver with a fake Docker CLI."""
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest

SOURCE = Path(__file__).with_name("deploy_mini_apps.sh").read_text()
STAGED = ".docker-compose.prod.128.1.yml"
MOCK_TOKEN = "test-token-never-logged"


class MiniAppDeployTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.base = self.root / "docker-compose.prod.yml"
        self.staged = self.root / STAGED
        self.base.write_text("original\n")
        self.staged.write_text("candidate\n")
        self.log = self.root / "commands"
        docker = self.root / "docker"
        docker.write_text("""#!/usr/bin/env bash
set -euo pipefail
printf '%s\\n' "$*" >> "$DOCKER_TEST_LOG"
if [[ "$1" == login ]]; then
  read -r credential
  [[ "$credential" == "test-token-never-logged" ]]
fi
if [[ "$1" == compose && "$4" == pull && "${FAIL_PULL:-0}" == 1 ]]; then
  exit 30
fi
""")
        docker.chmod(0o700)

    def invoke(self, *services, staged=STAGED, fail_pull=False):
        # Keep every real guard and command. Substitute only the real VPS base path.
        self.assertIn("== /apps/breizhdev ]]", SOURCE)
        command = SOURCE.replace("== /apps/breizhdev ]]", f"== {shlex.quote(str(self.root))} ]]")
        return subprocess.run(
            ["bash", "-c", command, "--", str(self.root), staged, "test-actor", *services],
            input=MOCK_TOKEN + "\n", text=True, capture_output=True,
            env={**os.environ, "PATH": f"{self.root}:{os.environ['PATH']}",
                 "DOCKER_TEST_LOG": str(self.log), "FAIL_PULL": str(int(fail_pull))},
        )

    def test_selected_services_only(self):
        result = self.invoke("bingo-frontend", "bingo-backend")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.base.read_text(), "candidate\n")
        self.assertFalse(self.staged.exists())
        commands = self.log.read_text().splitlines()
        self.assertEqual(commands, [
            f"compose -f {STAGED} config -q",
            "login ghcr.io --username test-actor --password-stdin",
            f"compose -f {STAGED} pull bingo-frontend bingo-backend",
            "compose -f docker-compose.prod.yml up -d --no-deps bingo-frontend bingo-backend",
            "logout ghcr.io",
        ])
        self.assertNotIn(MOCK_TOKEN, self.log.read_text() + result.stdout + result.stderr)

    def test_bad_arguments_are_refused_before_docker(self):
        for services, staged in [((), STAGED), (("app",), STAGED),
                                 (("awen", "app"), STAGED),
                                 (("krampouezh",), "docker-compose.prod.yml")]:
            with self.subTest(services=services, staged=staged):
                self.assertNotEqual(self.invoke(*services, staged=staged).returncode, 0)
                self.assertFalse(self.log.exists())
                self.assertEqual(self.base.read_text(), "original\n")

    def test_retired_apps_are_refused_before_docker(self):
        for service in ("prout", "awen", "riboul", "idle-consulting"):
            with self.subTest(service=service):
                self.assertNotEqual(self.invoke("krampouezh", service).returncode, 0)
                self.assertFalse(self.log.exists())

    def test_failed_pull_does_not_replace_base_or_restart(self):
        result = self.invoke("krampouezh", fail_pull=True)
        self.assertEqual(result.returncode, 30)
        self.assertEqual(self.base.read_text(), "original\n")
        self.assertFalse(self.staged.exists())
        self.assertNotIn("up -d", self.log.read_text())
        self.assertIn("logout ghcr.io", self.log.read_text())


if __name__ == "__main__":
    unittest.main()
