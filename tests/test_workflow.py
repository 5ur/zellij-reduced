"""Test workflow steps offline with temporary Git repos and fake cargo and gh commands."""

import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile
import textwrap
import unittest


WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/build.yml"


def step_script(name):
    # Read the workflow's literal Bash blocks without a YAML dependency.
    step = WORKFLOW.read_text().split(f"      - name: {name}\n", 1)[1]
    block = step.split("        run: |\n", 1)[1]
    lines = []
    for line in block.splitlines():
        if line and not line.startswith("          "):
            break
        lines.append(line[10:])
    return "\n".join(lines) + "\n"


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = self.root / "zellij-src"
        self.source.mkdir()
        self.git("init", "-q")
        self.git("config", "user.name", "Workflow test")
        self.git("config", "user.email", "test@example.invalid")
        (self.source / "value.txt").write_text("original\n")
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")
        self.env = dict(os.environ, UPSTREAM_SHA=self.git("rev-parse", "HEAD").stdout.strip(),
                        GITHUB_STEP_SUMMARY=str(self.root / "summary"))

    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.source, text=True,
                              capture_output=True, check=True)

    def run_step(self, name):
        return subprocess.run(["bash", "-c", step_script(name)], cwd=self.root,
                              env=self.env, text=True, capture_output=True)

    def apply(self):
        return self.run_step("Verify upstream revision and apply patches")

    def patch(self, filename, before="original", after="patched"):
        patches = self.root / "patches"
        patches.mkdir(exist_ok=True)
        (patches / filename).write_text(
            "diff --git a/value.txt b/value.txt\n"
            "--- a/value.txt\n+++ b/value.txt\n@@ -1 +1 @@\n"
            f"-{before}\n+{after}\n")

    def assert_ok(self, result):
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_patch_directory(self):
        self.assert_ok(self.apply())
        self.assertEqual(self.git("diff").stdout, "")

    def test_empty_patch_directory(self):
        (self.root / "patches").mkdir()
        self.assert_ok(self.apply())

    def test_added_patches_apply_in_filename_order(self):
        self.patch("002 second.patch", "first", "second")
        self.patch("001 first.patch", "original", "first")
        self.patch("003 disabled.patch.disabled", "second", "disabled")
        self.assert_ok(self.apply())
        self.assertEqual((self.source / "value.txt").read_text(), "second\n")

    def test_removing_patch_restores_upstream_on_fresh_build(self):
        self.patch("001.patch")
        self.assert_ok(self.apply())
        self.assertEqual((self.source / "value.txt").read_text(), "patched\n")
        (self.root / "patches/001.patch").unlink()
        self.git("reset", "--hard", "HEAD")  # disposable fixture only
        self.assert_ok(self.apply())
        self.assertEqual((self.source / "value.txt").read_text(), "original\n")

    def test_stale_patch_fails(self):
        self.patch("001.patch", "wrong-base", "patched")
        result = self.apply()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("::error file=patches/001.patch::", result.stdout)
        self.assertIn(self.env["UPSTREAM_SHA"], result.stdout)
        self.assertEqual((self.source / "value.txt").read_text(), "original\n")

    def test_patches_ignore_unrelated_upstream_edits(self):
        bars = [self.source / f"default-plugins/bars/src/{name}/line.rs"
                for name in ("compact_bar", "tab_bar")]
        for path in bars:
            path.parent.mkdir(parents=True)
            path.write_text('use unrelated::new_import;\n\n'
                            'pub(crate) const PREFIX_TEXT: &str = " Zellij ";\n\n'
                            'pub struct Changed;\n')
        utils = self.source / "zellij-utils/src"
        utils.mkdir(parents=True)
        sessions = utils / "sessions.rs"
        sessions.write_text("    // New session checks\n\n    let name = get_name_generator()\n"
                            "        .take(1000)\n        .find(available);\n\n"
                            "pub fn generate_random_name() -> String {\n"
                            "    get_name_generator().next().unwrap()\n}\n")
        title = utils / "shared.rs"
        title.write_text('    // New title checks\n    format!(\n'
                         '        "\\u{1b}]0;{}{}\\u{07}",\n        get_session_name()\n'
                         '            .map(clean),\n        pane_title\n    )\n')
        self.git("add", ".")
        patches = self.root / "patches"
        patches.mkdir()
        for name in ("0001-remove-bar-label", "0003-session-names", "0004-terminal-title-marker"):
            original = WORKFLOW.parents[2] / "patches" / (name + ".patch")
            if not original.is_file():
                self.skipTest(f"{name} disabled")
            (patches / original.name).write_bytes(original.read_bytes())
        self.assert_ok(self.apply())
        for path in bars:
            self.assertIn('pub(crate) const PREFIX_TEXT: &str = " ";', path.read_text())
        self.assertIn('format!("session-{pid}")', sessions.read_text())
        self.assertIn('format!("session-{pid}-{index}")', sessions.read_text())
        self.assertIn(".take(1000)\n        .find(available);", sessions.read_text())
        self.assertIn("    generate_session_id()\n}", sessions.read_text())
        self.assertIn(r'\u{1b}]0;󰷟 {}{}\u{07}', title.read_text())

    def test_wrong_revision_fails_before_patching(self):
        self.patch("001.patch")
        self.env["UPSTREAM_SHA"] = "0" * 40
        self.assertNotEqual(self.apply().returncode, 0)
        self.assertEqual((self.source / "value.txt").read_text(), "original\n")

    def prepare_release(self):
        build_sha = "b" * 40  # A release tag must point to the fork's commit.
        fake_bin = self.root / "bin"
        fake_bin.mkdir()
        gh = fake_bin / "gh"
        gh.write_text(textwrap.dedent("""\
            #!/usr/bin/env python3
            import json, os, sys
            with open(os.environ["GH_TRACE"], "a") as trace:
                trace.write(json.dumps(sys.argv[1:]) + "\\n")
            if sys.argv[1] == "api" and "--jq" in sys.argv:
                if "--method" in sys.argv:
                    print(os.environ["GITHUB_SHA"])
                elif "TAG_SHA" in os.environ:
                    print(os.environ["TAG_SHA"])
                else:
                    sys.exit(1)
            """))
        git = fake_bin / "git"
        git.write_text('#!/usr/bin/env python3\nimport os\n'
                       'print(os.environ["UPSTREAM_SHA"] + "\\trefs/heads/main")\n')
        gh.chmod(0o755)
        git.chmod(0o755)
        self.env.update(PATH=str(fake_bin) + os.pathsep + self.env["PATH"],
                        GH_TRACE=str(self.root / "gh-trace"),
                        TAG_SHA=build_sha,
                        GITHUB_SHA=build_sha,
                        GITHUB_REPOSITORY="owner/build-repo",
                        GITHUB_RUN_ID="123", GITHUB_RUN_ATTEMPT="1",
                        GITHUB_OUTPUT=str(self.root / "outputs"),
                        SHORT_SHA=self.env["UPSTREAM_SHA"][:12])

    def test_publish_retry_reuses_reserved_tag_and_exact_build_revision(self):
        self.prepare_release()
        self.assert_ok(self.run_step("Resolve zellij-org/zellij main"))
        outputs = dict(line.split("=", 1) for line in
                       (self.root / "outputs").read_text().splitlines())
        self.env["RELEASE_TAG"] = outputs["release_tag"]
        self.env["GITHUB_RUN_ATTEMPT"] = "2"
        self.assert_ok(self.run_step("Publish release"))
        calls = [json.loads(line) for line in (self.root / "gh-trace").read_text().splitlines()]
        self.assertIn("sha=" + self.env["GITHUB_SHA"], calls[0])
        self.assertIn("ref=refs/tags/" + outputs["release_tag"], calls[0])
        self.assertEqual(outputs["release_tag"], f"zellij-main-{self.env['SHORT_SHA']}-run-123-1")
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[-1][:3], ["release", "create", outputs["release_tag"]])
        self.assertIn("--verify-tag", calls[-1])
        self.assertNotIn("--target", calls[-1])

    def test_publish_restores_deleted_tag_at_original_revision(self):
        self.prepare_release()
        tag = "zellij-main-abcdef012345-run-123-1"
        self.env.update(RELEASE_TAG=tag, TAG_SHA="", GITHUB_RUN_ATTEMPT="2")
        self.assert_ok(self.run_step("Publish release"))
        lookup, create, publish = [json.loads(line) for line in
                                   (self.root / "gh-trace").read_text().splitlines()]
        self.assertIn("repos/owner/build-repo/git/matching-refs/tags/" + tag, lookup)
        self.assertEqual(create[:4], ["api", "--method", "POST", "repos/owner/build-repo/git/refs"])
        self.assertIn("ref=refs/tags/" + tag, create)
        self.assertIn("sha=" + self.env["GITHUB_SHA"], create)
        self.assertEqual(publish[:3], ["release", "create", tag])
        self.assertIn("--verify-tag", publish)

    def test_publish_does_not_create_tag_on_lookup_failure(self):
        self.prepare_release()
        self.env["RELEASE_TAG"] = "reserved-tag"
        del self.env["TAG_SHA"]
        self.assertNotEqual(self.run_step("Publish release").returncode, 0)
        self.assertEqual(len((self.root / "gh-trace").read_text().splitlines()), 1)

    def test_publish_refuses_tag_pointing_to_another_revision(self):
        self.prepare_release()
        self.env.update(RELEASE_TAG="reserved-tag", TAG_SHA="0" * 40)
        result = self.run_step("Publish release")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("expected build revision", result.stdout)
        calls = [json.loads(line) for line in (self.root / "gh-trace").read_text().splitlines()]
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], "api")

    def prepare_plugins(self):
        assets = self.source / "zellij-utils/assets/plugins"
        assets.mkdir(parents=True)
        for name in ("bars", "another_output"):
            (assets / f"{name}.wasm").write_text("upstream binary")
        (self.source / "Cargo.lock").write_text("locked\n")
        self.git("add", ".")
        self.assert_ok(self.apply())
        self.assertEqual(list(assets.glob("*.wasm")), [])
        fake_bin = self.root / "bin"
        fake_bin.mkdir()
        cargo = fake_bin / "cargo"
        cargo.write_text(textwrap.dedent("""\
            #!/usr/bin/env python3
            import os, sys
            from pathlib import Path
            Path("cargo-args.txt").write_text("\\n".join(sys.argv[1:]))
            Path("rustflags.txt").write_text(os.environ.get("RUSTFLAGS", ""))
            if os.environ.get("FAIL_CARGO"):
                sys.exit(1)
            if "--plugins-only" in sys.argv:
                for name in ("bars", "another_output"):
                    Path(f"zellij-utils/assets/plugins/{name}.wasm").write_text("rebuilt")
            """))
        cargo.chmod(0o755)
        self.env["PATH"] = str(fake_bin) + os.pathsep + self.env["PATH"]
        return assets

    def test_upstream_builds_all_plugin_outputs(self):
        assets = self.prepare_plugins()
        self.assert_ok(self.run_step("Rebuild built-in plugins"))
        args = (self.source / "cargo-args.txt").read_text().splitlines()
        self.assertEqual(args, ["run", "--locked", "--package", "xtask", "--",
                                "build", "--release", "--plugins-only"])
        self.assertEqual((assets / "another_output.wasm").read_text(), "rebuilt")

    def test_cache_hit_requires_every_asset_and_skips_cargo(self):
        assets = self.prepare_plugins()
        self.env["PLUGIN_CACHE_HIT"] = "true"
        (assets / "bars.wasm").write_text("cached")
        extra = assets / "another_output.wasm"
        for data in (None, b"", b"cached"):
            with self.subTest(data=data):
                if data is not None:
                    extra.write_bytes(data)
                result = self.run_step("Rebuild built-in plugins")
                if data:
                    self.assert_ok(result)
                else:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertIn(extra.name, result.stdout)
                self.assertFalse((self.source / "cargo-args.txt").exists())

    def test_plugin_build_failure_stops_workflow(self):
        self.prepare_plugins()
        self.env["FAIL_CARGO"] = "1"
        self.assertNotEqual(self.run_step("Rebuild built-in plugins").returncode, 0)

    def test_plugin_build_cannot_change_lockfile(self):
        self.prepare_plugins()
        (self.source / "Cargo.lock").write_text("changed\n")
        self.assertNotEqual(self.run_step("Rebuild built-in plugins").returncode, 0)

    def test_native_targets_receive_the_patched_tree_with_rebuilt_plugins(self):
        self.patch("001.patch")
        self.prepare_plugins()
        self.assert_ok(self.run_step("Rebuild built-in plugins"))
        self.assert_ok(self.run_step("Archive patched source"))
        with tarfile.open(self.root / "zellij-src.tar.gz") as archive:
            files = {item.name: archive.extractfile(item).read()
                     for item in archive if item.isfile()}
        self.assertEqual(files, {
            "zellij-src/Cargo.lock": b"locked\n",
            "zellij-src/value.txt": b"patched\n",
            "zellij-src/zellij-utils/assets/plugins/bars.wasm": b"rebuilt",
            "zellij-src/zellij-utils/assets/plugins/another_output.wasm": b"rebuilt",
        })

    def test_native_build_is_cli_only(self):
        self.prepare_plugins()
        self.env.update(TARGET="aarch64-apple-darwin", CPU="apple-m5")
        self.assert_ok(self.run_step("Build optimized Zellij binary"))
        args = (self.source / "cargo-args.txt").read_text().splitlines()
        self.assertEqual(args, ["build", "--locked", "--release", "--target", self.env["TARGET"],
                                "--bin", "zellij", "--no-default-features", "--features",
                                "vendored_curl"])
        self.assertEqual((self.source / "rustflags.txt").read_text(), "-C target-cpu=apple-m5")

    def test_package_contains_one_executable(self):
        self.env.update(TARGET="aarch64-apple-darwin", ARCHIVE="macos.tar.gz")
        binary = self.source / "target" / self.env["TARGET"] / "release/zellij"
        binary.parent.mkdir(parents=True)
        binary.write_bytes(b"binary")
        self.assert_ok(self.run_step("Package and verify release archive"))
        with tarfile.open(self.source / self.env["ARCHIVE"]) as archive:
            self.assertEqual(archive.getnames(), ["zellij"])
            self.assertEqual(archive.getmember("zellij").mode, 0o755)
            self.assertEqual(archive.extractfile("zellij").read(), b"binary")


if __name__ == "__main__":
    unittest.main()
