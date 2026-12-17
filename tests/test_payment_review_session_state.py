import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SESSION_STATE = ROOT / "skills/straddle-payment-review/scripts/session-state"
NODE_STATE = ["node", str(SESSION_STATE.with_suffix(".mjs"))]
FIXTURE = ROOT / "tests/fixtures/payment-review-session/fixture"
IDENTITY = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
            "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
WINDOWS = os.name == "nt"
posix_symlinks = unittest.skipIf(WINDOWS, "Windows symlinks need extra privileges and Git stores them as plain files")
posix_modes = unittest.skipIf(WINDOWS, "Windows has no executable or unreadable mode bits")
posix_names = unittest.skipIf(WINDOWS, "Windows file names can't hold these characters")


def run(args, cwd, check=True, env=None):
    return subprocess.run(args, cwd=cwd, check=check, capture_output=True, encoding="utf-8",
                          env={**os.environ, **IDENTITY, **(env or {})})


class SessionStateHelp(unittest.TestCase):
    def test_help_does_not_require_a_repository(self):
        with tempfile.TemporaryDirectory() as cwd:
            for flag in ("--help", "-h"):
                with self.subTest(flag=flag):
                    result = run([*NODE_STATE, flag], cwd)
                    self.assertIn("session-state snapshot", result.stdout)
                    self.assertIn("session-state compare <snapshot>", result.stdout)
                    self.assertEqual(result.stderr, "")


class SessionStateFromTheFixture(unittest.TestCase):
    """The start state is snapshotted from the fixture; compare reports what the session changed."""

    def setUp(self):
        self.repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
        shutil.copytree(FIXTURE / "base", self.repo, dirs_exist_ok=True)
        run(["git", "init", "-q"], self.repo)
        run(["git", "add", "-A"], self.repo)
        run(["git", "commit", "-qm", "fixture"], self.repo)
        shutil.copytree(FIXTURE / "before-session", self.repo, dirs_exist_ok=True)
        self.snapshot = run([*NODE_STATE, "snapshot"], self.repo).stdout.strip()
        shutil.copytree(FIXTURE / "session", self.repo, dirs_exist_ok=True)

    def compare(self):
        return run([*NODE_STATE, "compare", self.snapshot], self.repo, check=False)

    def changes(self):
        return self.compare().stdout.splitlines()[1:]

    def code_hash(self):
        return self.compare().stdout.splitlines()[0]

    def test_reports_only_the_session_changes(self):
        self.assertEqual(self.changes(), ["added src/checkout.ts", "modified src/tips.ts"])

    def test_code_hash_tracks_renames_and_deletions(self):
        base = self.code_hash()
        self.assertEqual(base, "code-hash 51d22d3a7311d22b3a0e843698ce579482c446a8b726dd0c8d761c2845547c60")
        (self.repo / "src/checkout.ts").rename(self.repo / "src/pay.ts")
        self.assertEqual(self.changes(), ["added src/pay.ts", "modified src/tips.ts"])
        renamed = self.code_hash()
        (self.repo / "src/pay.ts").rename(self.repo / "src/checkout.ts")
        (self.repo / "src/legacy-payouts.ts").unlink()
        self.assertEqual(self.changes(), ["added src/checkout.ts", "deleted src/legacy-payouts.ts", "modified src/tips.ts"])
        deleted = self.code_hash()
        run(["git", "checkout", "--", "src/legacy-payouts.ts"], self.repo)
        self.assertEqual(len({base, renamed, deleted}), 3)
        self.assertEqual(self.code_hash(), base)

    @posix_modes
    def test_code_hash_tracks_the_executable_bit(self):
        base = self.code_hash()
        os.chmod(self.repo / "src/admin-refunds.ts", 0o755)
        self.assertEqual(self.changes(), ["modified src/admin-refunds.ts", "added src/checkout.ts", "modified src/tips.ts"])
        self.assertNotEqual(self.code_hash(), base)
        os.chmod(self.repo / "src/admin-refunds.ts", 0o644)
        self.assertEqual(self.code_hash(), base)

    @posix_symlinks
    def test_symlink_counts_as_its_link_text(self):
        os.symlink("/nonexistent/outside/the/repo", self.repo / "link.ts")
        self.assertEqual(self.changes(), ["added link.ts", "added src/checkout.ts", "modified src/tips.ts"])
        first = self.code_hash()
        os.remove(self.repo / "link.ts")
        os.symlink("/elsewhere", self.repo / "link.ts")
        self.assertNotEqual(self.code_hash(), first)

    def test_secret_shaped_and_review_files_are_outside_the_state(self):
        base = self.code_hash()
        (self.repo / "deep/er").mkdir(parents=True)
        for name in (".env.local", "deep/er/.env", "deep/er/server.pem", "deep/er/id.key", "straddle-payment-review.md"):
            (self.repo / name).write_text("x\n")
        self.assertEqual(self.code_hash(), base)
        self.assertEqual(self.changes(), ["added src/checkout.ts", "modified src/tips.ts"])

    def test_discovery_sensitive_and_user_excluded_paths_never_enter_the_snapshot(self):
        sensitive = [".npmrc", "id_rsa", "certs/certificate.CRT", "config/.aws/creds", ".ssh/known", "app/my-secrets.json",
                     "infra/prod.tfvars", "Credentials/token.txt", "private/notes.md", "deep/private/x.ts"]
        for name in sensitive + ["src/allowed.ts"]:
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / name).write_text("zqsentinel\n")
        (self.repo / ".straddle-wizard").mkdir()
        (self.repo / ".straddle-wizard/payment-review-exclude").write_text("^(.*/)?private$\n", newline="\n")
        snapshot = run([*NODE_STATE, "snapshot"], self.repo).stdout.strip()
        stored = run(["git", "ls-tree", "-r", "--name-only", snapshot], self.repo).stdout.split()
        self.assertEqual([p for p in stored if p in sensitive], [])
        self.assertIn("src/allowed.ts", stored)
        for name in sensitive:
            (self.repo / name).write_text("zqsentinel changed\n")
        (self.repo / "src/allowed.ts").write_text("changed\n")
        self.snapshot = snapshot
        self.assertEqual(self.changes(), ["modified src/allowed.ts"])

    def test_fails_closed_without_output(self):
        self.snapshot = "0" * 40
        bad = self.compare()
        self.assertNotEqual(bad.returncode, 0)
        self.assertEqual(bad.stdout, "")

    @posix_modes
    @unittest.skipIf(not WINDOWS and os.geteuid() == 0, "root reads any file")
    def test_an_unreadable_file_fails_closed_without_output(self):
        os.chmod(self.repo / "src/checkout.ts", 0)
        unreadable = self.compare()
        os.chmod(self.repo / "src/checkout.ts", 0o644)
        self.assertNotEqual(unreadable.returncode, 0)
        self.assertEqual(unreadable.stdout, "")


class ExactBytesAndUnsupportedState(unittest.TestCase):
    """Paths and symlink targets compare byte for byte; state the script can't fingerprint fails closed."""

    def setUp(self):
        self.repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
        run(["git", "init", "-q"], self.repo)

    def state(self, *args, env=None):
        return run([*NODE_STATE, *args], self.repo, check=False, env=env)

    def test_empty_repository_needs_only_node_and_git(self):
        if WINDOWS:
            # A linked Git for Windows launcher can't find the rest of its installation.
            path = os.pathsep.join(os.path.dirname(shutil.which(name)) for name in ("node", "git"))
        else:
            tools = Path(self.enterContext(tempfile.TemporaryDirectory()))
            for name in ("node", "git"):
                (tools / name).symlink_to(shutil.which(name))
            path = str(tools)
        snapshot = run([*NODE_STATE, "snapshot"], self.repo, env={"PATH": path}).stdout.strip()
        result = run([*NODE_STATE, "compare", snapshot], self.repo, env={"PATH": path})
        self.assertEqual(result.stdout, "code-hash " + hashlib.sha256(b"\n").hexdigest() + "\n")

    def test_a_git_planted_in_the_app_never_runs(self):
        name = "git.exe" if WINDOWS else "git"
        ran = Path(self.enterContext(tempfile.TemporaryDirectory())) / "ran"
        for directory in (self.repo, self.repo / "node_modules/.bin", self.repo / "tools"):
            directory.mkdir(parents=True, exist_ok=True)
            if WINDOWS:
                # Any real program that isn't Git stands in for an attacker's git.exe.
                shutil.copy(shutil.which("hostname"), directory / name)
            else:
                (directory / name).write_text(f"#!/bin/sh\ntouch '{ran}'\nexit 1\n")
                (directory / name).chmod(0o755)
        path = os.pathsep.join([".", "", str(self.repo / "node_modules/.bin"), "tools", os.environ["PATH"]])
        snapshot = self.state("snapshot", env={"PATH": path})
        self.assertEqual((snapshot.returncode, snapshot.stderr), (0, ""))
        stored = run(["git", "ls-tree", "-r", "--name-only", snapshot.stdout.strip()], self.repo).stdout.splitlines()
        self.assertEqual(stored, [name, f"tools/{name}"])
        self.assertEqual(self.state("compare", snapshot.stdout.strip(), env={"PATH": path}).stdout.splitlines()[1:], [])
        self.assertFalse(ran.exists())

    def test_a_tracked_directory_replaced_by_a_file_is_a_deletion(self):
        (self.repo / "src").mkdir()
        (self.repo / "src/pay.ts").write_text("pay()\n")
        snapshot = self.state("snapshot").stdout.strip()
        run(["git", "add", "src"], self.repo)
        (self.repo / "src/pay.ts").unlink()
        (self.repo / "src").rmdir()
        (self.repo / "src").write_text("now a file\n")
        self.assertEqual(self.state("compare", snapshot).stdout.splitlines()[1:], ["added src", "deleted src/pay.ts"])

    def test_ignores_dependency_and_build_directories_but_not_files_with_the_same_names(self):
        skipped = ("node_modules", "dist", "build", ".next", "vendor", "target", ".venv", "venv", "__pycache__",
                   "bin", "obj", "coverage", ".turbo", ".cache", ".direnv", ".pnpm-store", ".yarn")
        for directory in skipped:
            path = self.repo / "app" / directory / "generated.ts"
            path.parent.mkdir(parents=True)
            path.write_text("generated\n")
        (self.repo / "build").write_text("source\n")
        (self.repo / "app/env").mkdir()
        (self.repo / "app/env/pyvenv.cfg").touch()
        (self.repo / "app/env/z.py").touch()
        (self.repo / "app/env/lib.py").write_text("pass\n")
        (self.repo / "env").mkdir()
        (self.repo / "env/config.ts").write_text("settings\n")
        run(["git", "add", "-f", "app"], self.repo)
        run(["git", "commit", "-qm", "before exclusions"], self.repo)
        run(["git", "init", "-q", "vendor/pay"], self.repo)
        snapshot = self.state("snapshot").stdout.strip()
        stored = run(["git", "ls-tree", "-r", "--name-only", snapshot], self.repo).stdout.splitlines()
        self.assertEqual(stored, ["build", "env/config.ts"])
        baseline = self.state("compare", snapshot).stdout
        (self.repo / "app/env/lib.py").write_text("changed\n")
        (self.repo / "app/dist/generated.ts").write_text("changed\n")
        self.assertEqual(self.state("compare", snapshot).stdout, baseline)
        shutil.rmtree(self.repo / "app/env")
        self.assertEqual(self.state("compare", "HEAD").stdout.splitlines()[1:], ["added build", "added env/config.ts"])
        (self.repo / "env/pyvenv.cfg").touch()
        self.assertEqual(self.state("compare", snapshot).stdout.splitlines()[1:], [])

    @posix_symlinks
    def test_a_symlink_is_not_a_virtual_environment_marker(self):
        (self.repo / "env").mkdir()
        (self.repo / "env/config.ts").touch()
        (self.repo / "settings").touch()
        (self.repo / "env/pyvenv.cfg").symlink_to("../settings")
        snapshot = run([*NODE_STATE, "snapshot"], self.repo).stdout.strip()
        stored = run(["git", "ls-tree", "-r", "--name-only", snapshot], self.repo).stdout.splitlines()
        self.assertEqual(stored, ["env/config.ts", "env/pyvenv.cfg", "settings"])
        (self.repo / "env/config.ts").write_text("changed\n")
        self.assertEqual(run([*NODE_STATE, "compare", snapshot], self.repo).stdout.splitlines()[1:], ["modified env/config.ts"])

    def test_compare_is_read_only_and_uses_utf8_path_order(self):
        (self.repo / "\ue000").write_text("before\n")
        (self.repo / "gone").touch()
        run(["git", "add", "gone"], self.repo)
        index = self.repo / ".git/index"
        original = index.read_bytes()
        snapshot = self.state("snapshot").stdout.strip()
        self.assertEqual(index.read_bytes(), original)
        (self.repo / "gone").unlink()
        (self.repo / "\ue000").write_text("changed\n")
        (self.repo / "\U00010000").write_text("new\n")
        objects = run(["git", "count-objects", "-v"], self.repo).stdout
        self.assertEqual(self.state("compare", snapshot).stdout.splitlines()[1:],
                         ["deleted gone", "modified \ue000", "added \U00010000"])
        self.assertEqual(run(["git", "count-objects", "-v"], self.repo).stdout, objects)
        self.assertEqual(index.read_bytes(), original)

    @posix_symlinks
    def test_refuses_symlinked_exclusions(self):
        wizard = self.repo / ".straddle-wizard"
        wizard.symlink_to(self.repo)
        self.assert_refused("regular file")
        wizard.unlink()
        wizard.mkdir()
        (wizard / "payment-review-exclude").symlink_to(self.repo / "missing")
        self.assert_refused("regular file")

    def test_refuses_invalid_exclusions(self):
        exclude = self.repo / ".straddle-wizard/payment-review-exclude"
        exclude.parent.mkdir()
        exclude.write_bytes(b"private\r\n")
        self.assert_refused("carriage return")
        exclude.write_bytes(b"[\n")
        self.assert_refused("invalid pattern in .straddle-wizard/payment-review-exclude")

    def assert_refused(self, reason):
        result = self.state("snapshot")
        self.assertEqual((result.returncode, result.stdout), (1, ""))
        self.assertIn(reason, result.stderr)

    @unittest.skipUnless(os.name == "posix" and os.uname().sysname == "Linux", "requires arbitrary filename bytes")
    def test_invalid_utf8_cannot_alias_another_file(self):
        (self.repo / "a").touch()
        (self.repo / "\ufffd").write_text("different file\n")
        with open(os.fsencode(self.repo) + b"/\xff", "wb") as invalid:
            invalid.write(b"invalid path\n")
        objects = run(["git", "count-objects", "-v"], self.repo).stdout
        self.assert_refused("utf-8")
        self.assertEqual(run(["git", "count-objects", "-v"], self.repo).stdout, objects)

    @posix_symlinks
    @posix_names
    def test_validates_all_paths_before_storing_symlink_targets(self):
        (self.repo / "a").symlink_to("outside")
        (self.repo / "z\nbad").touch()
        objects = run(["git", "count-objects", "-v"], self.repo).stdout
        self.assert_refused("unsupported path")
        self.assertEqual(run(["git", "count-objects", "-v"], self.repo).stdout, objects)

    def test_whitespace_paths_survive_the_round_trip(self):
        # Windows drops a trailing space from a file name and refuses a tab.
        names = [" lead", "in between"] + ([] if WINDOWS else ["trailing ", "tab\tname"])
        for name in names:
            (self.repo / name).write_text("x\n")
        snapshot = self.state("snapshot").stdout.strip()
        self.assertEqual(self.state("compare", snapshot).stdout.splitlines()[1:], [])
        for name in names:
            (self.repo / name).write_text("y\n")
        self.assertEqual(self.state("compare", snapshot).stdout.splitlines()[1:], [f"modified {n}" for n in sorted(names)])

    @posix_symlinks
    def test_symlink_newlines_survive_the_round_trip(self):
        os.symlink("target\n", self.repo / "link")
        snapshot = self.state("snapshot").stdout.strip()
        self.assertEqual(self.state("compare", snapshot).stdout.splitlines()[1:], [])
        os.remove(self.repo / "link")
        os.symlink("target", self.repo / "link")
        self.assertEqual(self.state("compare", snapshot).stdout.splitlines()[1:], ["modified link"])

    def test_nested_repository_fails_closed(self):
        (self.repo / "app.ts").write_text("x\n")
        snapshot = self.state("snapshot").stdout.strip()
        run(["git", "init", "-q", "packages/pay"], self.repo)
        (self.repo / "packages/pay/charge.ts").write_text("charge(req.body.amount)\n")
        nested = self.state("compare", snapshot)
        self.assertEqual((nested.returncode, nested.stdout), (1, ""))
        self.assertIn("submodule or nested repository at packages/pay/", nested.stderr)
        run(["git", "update-index", "--add", "--cacheinfo", f"160000,{snapshot},vendor"], self.repo)
        shutil.rmtree(self.repo / "packages")
        self.assertEqual(run([*NODE_STATE, "compare", snapshot], self.repo).stdout.splitlines()[1:], [])
        run(["git", "update-index", "--add", "--cacheinfo", f"160000,{snapshot},packages/pay"], self.repo)
        self.assert_refused("submodule or nested repository at packages/pay")
        (self.repo / "packages/pay").mkdir(parents=True)
        self.assert_refused("submodule or nested repository at packages/pay")

    @posix_names
    def test_a_selected_directory_git_would_misread_is_refused_before_anything_is_stored(self):
        # Each case: the selected directory, its file, and the root file Git reads instead if the path isn't checked.
        cases = (("outside\napp", "f.ts", "outside"), ('"o', 'x"', "o/x"), ("app\r", "f.ts", None), ("apps/shop", '"foo"', None))
        for directory, name, misread in cases:
            with self.subTest(directory=directory):
                repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
                run(["git", "init", "-q"], repo)
                (repo / directory).mkdir(parents=True)
                (repo / directory / name).write_text("zqsentinel inside\n")
                outside = None
                if misread:
                    (repo / misread).parent.mkdir(parents=True, exist_ok=True)
                    (repo / misread).write_text("zqsentinel outside the app\n")
                    outside = run(["git", "hash-object", "--no-filters", misread], repo).stdout.strip()
                objects = run(["git", "count-objects", "-v"], repo).stdout
                refused = run([*NODE_STATE, "snapshot"], repo / directory, check=False)
                self.assertEqual((refused.returncode, refused.stdout), (1, ""))
                self.assertIn("unsupported path", refused.stderr)
                self.assertEqual(run(["git", "count-objects", "-v"], repo).stdout, objects)
                if outside:
                    self.assertNotEqual(run(["git", "cat-file", "-e", outside], repo, check=False).returncode, 0)

    def test_a_selected_subdirectory_is_the_basis_for_paths_and_exclusions(self):
        for name, text in (("apps/shop/checkout.ts", "amount\n"), ("apps/other/app.ts", "other\n"), ("my app/pay.ts", "pay\n")):
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / name).write_text(text)
        run(["git", "add", "-A"], self.repo)
        run(["git", "commit", "-qm", "start"], self.repo)
        shop = self.repo / "apps/shop"
        (shop / "private").mkdir()
        (shop / "private/customer.txt").write_text("zqsentinel before\n")
        (shop / ".straddle-wizard").mkdir()
        (shop / ".straddle-wizard/payment-review-exclude").write_text("^private/.*$\n", newline="\n")
        snapshot = run([*NODE_STATE, "snapshot"], shop).stdout.strip()
        self.assertEqual(run(["git", "ls-tree", "-r", "--name-only", snapshot], self.repo).stdout.split(), ["checkout.ts"])
        for name in ("apps/shop/private/customer.txt", "apps/shop/checkout.ts", "apps/other/app.ts"):
            (self.repo / name).write_text("changed\n")
        self.assertEqual(run([*NODE_STATE, "compare", snapshot], shop).stdout.splitlines()[1:], ["modified checkout.ts"])
        spaced = run([*NODE_STATE, "snapshot"], self.repo / "my app").stdout.strip()
        self.assertEqual(run(["git", "ls-tree", "-r", "--name-only", spaced], self.repo).stdout.splitlines(), ["pay.ts"])

    @posix_symlinks
    def test_a_symlinked_parent_directory_is_never_read_through(self):
        outside = Path(self.enterContext(tempfile.TemporaryDirectory()))
        for target in (outside, self.repo / ".secrets"):
            with self.subTest(target=target.name):
                repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
                run(["git", "init", "-q"], repo)
                (repo / "src").mkdir()
                (repo / "src/pay.ts").write_text("tracked public bytes\n")
                (repo / "checkout.ts").write_text("public\n")
                run(["git", "add", "-A"], repo)
                run(["git", "commit", "-qm", "start"], repo)
                start = run([*NODE_STATE, "snapshot"], repo).stdout.strip()
                target = repo / ".secrets" if target.name == ".secrets" else outside
                target.mkdir(exist_ok=True)
                (target / "pay.ts").write_text(f"zqsentinel private {target.name}\n")
                private = run(["git", "hash-object", "--no-filters", str(target / "pay.ts")], repo).stdout.strip()
                (repo / "src/pay.ts").unlink()
                (repo / "src").rmdir()
                os.symlink(target, repo / "src")
                compared = run([*NODE_STATE, "compare", start], repo).stdout.splitlines()
                self.assertEqual(compared[1:], ["added src", "deleted src/pay.ts"])
                (target / "pay.ts").write_text("zqsentinel private changed\n")
                self.assertEqual(run([*NODE_STATE, "compare", start], repo).stdout.splitlines(), compared)
                after = run([*NODE_STATE, "snapshot"], repo).stdout.strip()
                self.assertEqual(run(["git", "ls-tree", "-r", "--name-only", after], repo).stdout.split(), ["checkout.ts", "src"])
                self.assertNotEqual(run(["git", "cat-file", "-e", private], repo, check=False).returncode, 0)

    def test_exclusions_match_utf16_code_units_as_the_wizard_does(self):
        names = ["private/a.txt", "private/猫.txt", "private/😀.txt", "private/ab.txt", "keep.ts"]
        for name in names:
            (self.repo / name).parent.mkdir(parents=True, exist_ok=True)
            (self.repo / name).write_text("zqsentinel before\n")
        (self.repo / ".straddle-wizard").mkdir()
        # The Wizard's pattern for `private/?.txt`: `?` is one UTF-16 code unit, so 😀, two units, isn't matched.
        (self.repo / ".straddle-wizard/payment-review-exclude").write_text("^private/[^/]\\.txt$\n", newline="\n")
        snapshot = self.state("snapshot").stdout.strip()
        kept = ["keep.ts", "private/ab.txt", "private/😀.txt"]
        self.assertEqual(sorted(run(["git", "-c", "core.quotePath=false", "ls-tree", "-r", "--name-only", snapshot], self.repo).stdout.splitlines()), sorted(kept))
        for name in names:
            (self.repo / name).write_text("zqsentinel after\n")
        self.assertEqual(sorted(self.state("compare", snapshot).stdout.splitlines()[1:]), sorted(f"modified {n}" for n in kept))



@unittest.skipIf(WINDOWS, "the legacy wrapper is a POSIX shell script for published Wizards")
class LegacyWrapper(unittest.TestCase):
    """`scripts/session-state` runs `session-state.mjs` with Node.js for Wizards that call it by that name."""

    def setUp(self):
        self.repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
        run(["git", "init", "-q"], self.repo)
        (self.repo / "pay.ts").write_text("pay()\n")

    def test_forwards_to_node(self):
        snapshot = run([str(SESSION_STATE), "snapshot"], self.repo).stdout.strip()
        (self.repo / "pay.ts").write_text("pay(amount)\n")
        self.assertEqual(run([str(SESSION_STATE), "compare", snapshot], self.repo).stdout,
                         run([*NODE_STATE, "compare", snapshot], self.repo).stdout)
        self.assertEqual(run([str(SESSION_STATE), "compare", snapshot], self.repo).stdout.splitlines()[1:], ["modified pay.ts"])

    def test_refuses_an_invalid_node_even_without_exclusions(self):
        snapshot = run([*NODE_STATE, "snapshot"], self.repo).stdout.strip()
        without_node = run([str(SESSION_STATE), "compare", snapshot], self.repo, check=False, env={"STRADDLE_NODE": "/nonexistent/node"})
        self.assertEqual((without_node.returncode, without_node.stdout), (1, ""))
        self.assertIn("Node.js", without_node.stderr)


class ConfiguredGitCommandsNeverRun(unittest.TestCase):
    """A repository whose config names filter, textconv, fsmonitor, pager, signing, and hook commands."""

    def test_snapshot_and_compare_run_none_of_them(self):
        repo = Path(self.enterContext(tempfile.TemporaryDirectory()))
        run(["git", "init", "-q"], repo)
        run(["git", "commit", "-q", "--allow-empty", "-m", "start"], repo)
        (repo / ".gitattributes").write_text("*.ts filter=smoke diff=smoke\n", newline="\n")
        (repo / "payment.ts").write_text("pay()\n")
        for key, value in (("filter.smoke.clean", "touch ran-clean; cat"), ("filter.smoke.smudge", "touch ran-smudge; cat"),
                           ("diff.smoke.textconv", "touch ran-textconv; cat"), ("core.fsmonitor", "touch ran-fsmonitor; false"),
                           ("core.pager", "touch ran-pager; cat"), ("commit.gpgSign", "true"),
                           ("gpg.program", "touch ran-gpg; false"), ("diff.external", "touch ran-external")):
            run(["git", "config", key, value], repo)
        hooks = repo / ".git" / "smoke-hooks"
        hooks.mkdir()
        for hook in ("post-index-change", "reference-transaction", "post-commit"):
            (hooks / hook).write_text(f"#!/bin/sh\ntouch ran-hook-{hook}\n", newline="\n")
            (hooks / hook).chmod(0o755)
        run(["git", "config", "core.hooksPath", str(hooks)], repo)
        snapshot = run([*NODE_STATE, "snapshot"], repo).stdout.strip()
        (repo / "payment.ts").write_text("pay(amount)\n")
        out = run([*NODE_STATE, "compare", snapshot], repo).stdout.splitlines()
        self.assertEqual(out[1:], ["modified payment.ts"])
        self.assertEqual(run(["git", "cat-file", "blob", f"{snapshot}:payment.ts"], repo).stdout, "pay()\n")
        self.assertEqual(sorted(p.name for p in repo.iterdir() if p.name.startswith("ran-")), [])
        run(["git", "hash-object", "payment.ts"], repo)
        run(["git", "add", "payment.ts"], repo)
        self.assertEqual(sorted(p.name for p in repo.iterdir() if p.name.startswith("ran-")), ["ran-clean", "ran-fsmonitor", "ran-hook-post-index-change"])


if __name__ == "__main__":
    unittest.main()
