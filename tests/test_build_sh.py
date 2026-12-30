"""Host unit tests for rocky9-systemd-toolchain recipe, mirror profile, and build.sh."""

import atexit
import http.server
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import unittest

ROOT = Path(__file__).resolve().parents[1]
KIT = 'rocky9-systemd-toolchain'
VERSION = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
MAINTAINERS = '\n## Maintainers: working from a clone\n'
# The Hull wrappers that the registration hint of both build scripts names.
WRAPPERS = 'hull-core, hull-amber, hull-cobalt, hull-jade, hull-opal, hull-quartz or hull-slate'
BUILD_SH = ROOT / 'build.sh'
ROCKY9_RECIPE = ROOT / 'recipes/rocky9-systemd.x86_64.json'
ROCKY9_ARM64_RECIPE = ROOT / 'recipes/rocky9-systemd.aarch64.json'
MIRROR_PROFILE = ROOT / 'mirrors/rocky9.x86_64.json'
MIRROR_ARM64_PROFILE = ROOT / 'mirrors/rocky9.aarch64.json'
PINNED_IMAGE = (
    'docker.io/rockylinux/rockylinux:9-ubi-init'
    '@sha256:0e02ee0d20517b17de815092208d45182effb57465f5bb918e1b2c3a39bd208d'
)
PINNED_ARM64_IMAGE = (
    'docker.io/rockylinux/rockylinux:9-ubi-init'
    '@sha256:583f3198533de8d7550f78a2670519af5c4f821441721fff4309da5283a6fc25'
)
EXPECTED_UPSTREAMS = [
    {
        'id': 'baseos',
        'ecosystem': 'rpm',
        'base_url': 'https://dl.rockylinux.org/pub/rocky/9/BaseOS/x86_64/os/',
    },
    {
        'id': 'appstream',
        'ecosystem': 'rpm',
        'base_url': 'https://dl.rockylinux.org/pub/rocky/9/AppStream/x86_64/os/',
    },
    {
        'id': 'extras',
        'ecosystem': 'rpm',
        'base_url': 'https://dl.rockylinux.org/pub/rocky/9/extras/x86_64/os/',
    },
]
EXPECTED_ARM64_UPSTREAMS = [
    {
        'id': 'baseos',
        'ecosystem': 'rpm',
        'base_url': 'https://dl.rockylinux.org/pub/rocky/9/BaseOS/aarch64/os/',
    },
    {
        'id': 'appstream',
        'ecosystem': 'rpm',
        'base_url': 'https://dl.rockylinux.org/pub/rocky/9/AppStream/aarch64/os/',
    },
    {
        'id': 'extras',
        'ecosystem': 'rpm',
        'base_url': 'https://dl.rockylinux.org/pub/rocky/9/extras/aarch64/os/',
    },
]


def path_is_trusted(path):
    """Return True when path and every existing ancestor satisfy sandbox trusted()."""
    uid = os.getuid()
    resolved = path.resolve(strict=False)
    for candidate in (path, *path.parents, resolved, *resolved.parents):
        if not os.path.lexists(candidate):
            continue
        info = os.stat(candidate)
        if info.st_uid not in (0, uid) or (info.st_mode & 0o022):
            return False
    return True


def trusted_temp_root():
    """Find a writable directory with trusted ancestors, or return None."""
    candidates = []
    for var in ('ROCKY9_TOOLCHAIN_TEST_TMPDIR', 'HULL_TEST_TMPDIR'):
        value = os.environ.get(var, '').strip()
        if value:
            candidates.append(Path(value))
    home = Path.home()
    candidates.extend([home / '.cache', home, Path(tempfile.gettempdir())])
    for candidate in candidates:
        try:
            candidate.mkdir(mode=0o700, parents=True, exist_ok=True)
        except OSError:
            continue
        if candidate.is_dir() and os.access(candidate, os.W_OK | os.X_OK) and path_is_trusted(candidate):
            return candidate
    return None


_ASSEMBLED_REFERENCES = {}


def _resolve_reference_tree(checkout):
    """Return an assembled hull-core tree when checkout is the hull monorepo."""
    if (checkout / 'agent' / 'profile.json').is_file():
        return checkout
    if not (
        (checkout / 'tools' / 'assemble.py').is_file()
        and (checkout / 'products' / 'hull-core' / 'agent' / 'profile.json').is_file()
    ):
        return checkout
    key = str(checkout.resolve())
    cached = _ASSEMBLED_REFERENCES.get(key)
    if cached is not None and (cached / 'agent' / 'profile.json').is_file():
        return cached
    dest = Path(tempfile.mkdtemp(prefix='hull-ref-'))
    os.chmod(dest, 0o700)
    atexit.register(shutil.rmtree, dest, True)
    subprocess.run(
        [sys.executable, '-I', str(checkout / 'tools' / 'assemble.py'), 'build', 'hull-core', '--output', str(dest)],
        check=True,
        capture_output=True,
        text=True,
    )
    tree = dest / 'hull-core'
    _ASSEMBLED_REFERENCES[key] = tree
    return tree


def find_sandbox_container():
    """Locate sibling hull checkout for real cross-validation, if present."""
    override = os.environ.get('HULL_REFERENCE_DIR', '').strip()
    candidates = [Path(override)] if override else []
    candidates.append(ROOT.parent / 'hull')
    for candidate in candidates:
        if (candidate / 'setup/toolchains.py').is_file() and (candidate / 'setup/mirrors.py').is_file():
            return _resolve_reference_tree(candidate)
    return None


class RecipeAndMirrorTests(unittest.TestCase):
    def test_rocky9_recipes_are_pinned_image_only_schema_2_with_registries(self):
        for path, image, expected_mirror_hint in (
            (ROCKY9_RECIPE, PINNED_IMAGE, 'rocky9-mirror-9-x86_64-1.json'),
            (ROCKY9_ARM64_RECIPE, PINNED_ARM64_IMAGE, 'rocky9-mirror-9-aarch64-1.json'),
        ):
            with self.subTest(recipe=path.name):
                recipe = json.loads(path.read_text(encoding='utf-8'))
                self.assertEqual(recipe['schema'], 2)
                self.assertEqual(recipe['name'], 'rocky9-systemd')
                self.assertEqual(recipe['version'], '1.1.0')
                self.assertIs(recipe['default'], False)
                self.assertEqual(recipe['images'], [image])
                self.assertEqual(recipe['registries'], ['rocky9'])
                self.assertNotIn('sources', recipe)
                self.assertIn('--network=none', recipe['check'])
                self.assertIn('--pull=never', recipe['check'])
                self.assertIn(image, recipe['check'])
                self.assertTrue(all(0 < len(note) <= 300 for note in recipe['notes']))
                self.assertTrue(any('--hull-mirror add <file>' in note for note in recipe['notes']))
                self.assertTrue(any(expected_mirror_hint in note for note in recipe['notes']))
                self.assertTrue(any('.hull-mirrors.json' in note for note in recipe['notes']))

    def test_rocky9_mirror_profiles_are_reviewed_public_schema_1(self):
        for path, revision, upstreams in (
            (MIRROR_PROFILE, '9-x86_64-1', EXPECTED_UPSTREAMS),
            (MIRROR_ARM64_PROFILE, '9-aarch64-1', EXPECTED_ARM64_UPSTREAMS),
        ):
            with self.subTest(mirror=path.name):
                profile = json.loads(path.read_text(encoding='utf-8'))
                self.assertEqual(profile, {
                    'schema': 1,
                    'name': 'rocky9',
                    'revision': revision,
                    'default': False,
                    'upstreams': upstreams,
                })
                self.assertNotIn('addresses', profile)

    def test_repo_text_files_use_lf_and_no_bom(self):
        patterns = ('.gitignore', '.gitattributes', 'build.sh',
                    'build.ps1', 'README.md', 'recipes/*.json', 'mirrors/*.json',
                    'tests/*.py', 'tests/*.sh', 'tests/*.ps1')
        checked = 0
        for pattern in patterns:
            for path in sorted(ROOT.glob(pattern)):
                if not path.is_file():
                    continue
                checked += 1
                raw = path.read_bytes()
                self.assertNotIn(b'\r', raw, f'CRLF found in {path.relative_to(ROOT)}')
                self.assertFalse(raw.startswith(b'\xef\xbb\xbf'), f'UTF-8 BOM found in {path.relative_to(ROOT)}')
        self.assertGreaterEqual(checked, 8)


class BuildShTests(unittest.TestCase):
    def setUp(self):
        self.trusted_root = trusted_temp_root()
        if self.trusted_root is not None:
            self.tmp = tempfile.TemporaryDirectory(prefix='rocky9-tc-test-', dir=str(self.trusted_root))
            self.addCleanup(self.tmp.cleanup)
            self.work = Path(self.tmp.name)
            os.chmod(self.work, 0o700)
        else:
            self.work = None

    def require_trusted_work(self):
        if self.work is None:
            self.skipTest('No private trusted temp root found; set ROCKY9_TOOLCHAIN_TEST_TMPDIR to a 0700 directory')
        return self.work

    def run_build(self, *args, script=BUILD_SH, env=None, cwd=None):
        run_env = dict(os.environ) if env is None else dict(env)
        return subprocess.run(
            ['bash', str(script), *args],
            cwd=str(cwd or script.parent),
            env=run_env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def base_env(self, home):
        return {
            'PATH': os.environ.get('PATH', '/usr/bin:/bin'),
            'HOME': str(home),
        }

    def test_help_exits_zero(self):
        result = self.run_build('--help')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('--arch', result.stdout)
        self.assertIn('--recipe-dir', result.stdout)
        self.assertIn('--mirror-name', result.stdout)
        self.assertIn('--mirror-default', result.stdout)
        self.assertIn('--no-register-hint', result.stdout)

    def test_default_install_creates_0700_dir_and_separate_registration_hints(self):
        work = self.require_trusted_work()
        home = work / 'home'
        home.mkdir(mode=0o700)
        result = self.run_build('--arch', 'x86_64', env=self.base_env(home))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(f'Register the toolchain with any sandbox wrapper ({WRAPPERS})', result.stdout)

        out_dir = home / '.config/rocky9-systemd-toolchain'
        recipe_out = out_dir / 'rocky9-systemd-1.1.0.json'
        mirror_out = out_dir / 'rocky9-mirror-9-x86_64-1.json'
        self.assertTrue(out_dir.is_dir())
        self.assertEqual(stat.S_IMODE(out_dir.stat().st_mode), 0o700)
        self.assertEqual(recipe_out.read_bytes(), ROCKY9_RECIPE.read_bytes())
        self.assertEqual(mirror_out.read_bytes(), MIRROR_PROFILE.read_bytes())
        self.assertEqual(
            sorted(p.name for p in out_dir.iterdir()),
            ['rocky9-mirror-9-x86_64-1.json', 'rocky9-systemd-1.1.0.json'],
        )
        tc_idx = result.stdout.find('--hull-toolchain add ' + str(recipe_out))
        mirror_idx = result.stdout.find('--hull-mirror add ' + str(mirror_out))
        self.assertGreater(tc_idx, -1)
        self.assertGreater(mirror_idx, tc_idx)
        self.assertIn('hull-core --hull-mirror verify rocky9', result.stdout)
        self.assertIn('.hull-mirrors.json', result.stdout)

    def test_aarch64_and_arm64_install_exact_aarch64_recipe_and_mirror(self):
        work = self.require_trusted_work()
        for requested in ('aarch64', 'arm64'):
            with self.subTest(arch=requested):
                out_dir = work / f'out-{requested}'
                result = self.run_build('--arch', requested, '--recipe-dir', str(out_dir), env=self.base_env(work))
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual((out_dir / 'rocky9-systemd-1.1.0.json').read_bytes(), ROCKY9_ARM64_RECIPE.read_bytes())
                self.assertEqual((out_dir / 'rocky9-mirror-9-aarch64-1.json').read_bytes(), MIRROR_ARM64_PROFILE.read_bytes())
                self.assertIn('(aarch64;', result.stdout)
                self.assertEqual(len(list(out_dir.iterdir())), 2)

    def test_unsupported_architecture_fails_without_writing(self):
        work = self.require_trusted_work()
        out_dir = work / 'arch-out'
        for bad_arch in ('riscv64', 'ppc64le'):
            with self.subTest(arch=bad_arch):
                result = self.run_build('--arch', bad_arch, '--recipe-dir', str(out_dir), env=self.base_env(work))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('aarch64', result.stderr)
                self.assertIn('x86_64', result.stderr)
                self.assertFalse(out_dir.exists())

    def test_xdg_config_home_and_special_chars_quoting(self):
        work = self.require_trusted_work()
        home = work / 'home'
        xdg = work / 'xdg'
        home.mkdir(mode=0o700)
        xdg.mkdir(mode=0o700)
        env = self.base_env(home)
        env['XDG_CONFIG_HOME'] = str(xdg)
        result = self.run_build('--arch', 'amd64', env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((xdg / 'rocky9-systemd-toolchain/rocky9-systemd-1.1.0.json').is_file())
        self.assertTrue((xdg / 'rocky9-systemd-toolchain/rocky9-mirror-9-x86_64-1.json').is_file())

        spaced = work / "operator's rocky9 dir"
        result = self.run_build('--arch', 'x64', '--recipe-dir', str(spaced), env=env)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("operator'\"'\"'s rocky9 dir/rocky9-systemd-1.1.0.json", result.stdout)
        self.assertIn("operator'\"'\"'s rocky9 dir/rocky9-mirror-9-x86_64-1.json", result.stdout)

    def test_atomic_reinstall_replaces_both_files(self):
        work = self.require_trusted_work()
        out_dir = work / 'out'
        out_dir.mkdir(mode=0o700)
        for name in ('rocky9-systemd-1.1.0.json', 'rocky9-mirror-9-x86_64-1.json'):
            (out_dir / name).write_text('{"stale": true}\n', encoding='utf-8')
        result = self.run_build('--arch', 'x86_64', '--recipe-dir', str(out_dir), env=self.base_env(work))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((out_dir / 'rocky9-systemd-1.1.0.json').read_bytes(), ROCKY9_RECIPE.read_bytes())
        self.assertEqual((out_dir / 'rocky9-mirror-9-x86_64-1.json').read_bytes(), MIRROR_PROFILE.read_bytes())
        self.assertEqual(len(list(out_dir.iterdir())), 2)

    def test_refuses_root_user(self):
        work = self.require_trusted_work()
        fake_bin = work / 'fake-bin'
        fake_bin.mkdir(mode=0o700)
        fake_id = fake_bin / 'id'
        fake_id.write_text('#!/bin/sh\necho 0\n', encoding='utf-8')
        os.chmod(fake_id, 0o755)
        out_dir = work / 'root-out'
        env = self.base_env(work)
        env['PATH'] = f"{fake_bin}:{env['PATH']}"
        result = self.run_build('--recipe-dir', str(out_dir), env=env)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('root', result.stderr.lower())
        self.assertFalse(out_dir.exists())

    def test_refuses_recipe_dir_inside_kit(self):
        for target in (ROOT, ROOT / 'nested-recipes'):
            with self.subTest(target=target):
                result = self.run_build('--recipe-dir', str(target))
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('inside the kit', result.stderr)

    def test_refuses_untrusted_ancestor_and_symlink_recipe_dir(self):
        result = self.run_build('--recipe-dir', '/tmp/rocky9-toolchain-untrusted-test')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('unsafe directory permissions', result.stderr)

        work = self.require_trusted_work()
        gw = work / 'gw-parent'
        gw.mkdir(mode=0o700)
        os.chmod(gw, 0o775)
        target = gw / 'out'
        result = self.run_build('--recipe-dir', str(target), env=self.base_env(work))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('chmod 700', result.stderr)
        self.assertFalse(target.exists())

        existing_gw = work / 'existing-gw'
        existing_gw.mkdir(mode=0o700)
        os.chmod(existing_gw, 0o775)
        result = self.run_build('--recipe-dir', str(existing_gw), env=self.base_env(work))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('chmod 700', result.stderr)
        self.assertEqual(list(existing_gw.iterdir()), [])

        real_dir = work / 'real-out'
        real_dir.mkdir(mode=0o700)
        link_dir = work / 'link-out'
        link_dir.symlink_to(real_dir)
        result = self.run_build('--recipe-dir', str(link_dir), env=self.base_env(work))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('symlink', result.stderr)

    def test_kit_cloned_in_home_uses_tests_as_register_dir(self):
        work = self.require_trusted_work()
        home = work / 'home'
        home.mkdir(mode=0o700)
        kit_copy = home / 'rocky9-systemd-toolchain'
        (kit_copy / 'recipes').mkdir(parents=True)
        (kit_copy / 'mirrors').mkdir(parents=True)
        (kit_copy / 'tests').mkdir(parents=True)
        shutil.copy2(BUILD_SH, kit_copy / 'build.sh')
        shutil.copy2(ROCKY9_RECIPE, kit_copy / 'recipes/rocky9-systemd.x86_64.json')
        shutil.copy2(ROCKY9_ARM64_RECIPE, kit_copy / 'recipes/rocky9-systemd.aarch64.json')
        shutil.copy2(MIRROR_PROFILE, kit_copy / 'mirrors/rocky9.x86_64.json')
        shutil.copy2(MIRROR_ARM64_PROFILE, kit_copy / 'mirrors/rocky9.aarch64.json')
        result = self.run_build('--arch', 'x86_64', script=kit_copy / 'build.sh', env=self.base_env(home))
        self.assertEqual(result.returncode, 0, result.stderr)
        expected_cd = f'cd {kit_copy / "tests"} && '
        self.assertIn(expected_cd + 'hull-core --hull-toolchain add', result.stdout)
        self.assertIn(expected_cd + 'hull-core --hull-mirror add', result.stdout)

    def test_kit_in_home_without_tests_directory_is_refused(self):
        work = self.require_trusted_work()
        home = work / 'home'
        home.mkdir(mode=0o700)
        kit_copy = home / f'{KIT}-v{VERSION}'
        (kit_copy / 'recipes').mkdir(parents=True)
        (kit_copy / 'mirrors').mkdir(parents=True)
        shutil.copy2(BUILD_SH, kit_copy / 'build.sh')
        shutil.copy2(ROCKY9_RECIPE, kit_copy / 'recipes/rocky9-systemd.x86_64.json')
        shutil.copy2(ROCKY9_ARM64_RECIPE, kit_copy / 'recipes/rocky9-systemd.aarch64.json')
        shutil.copy2(MIRROR_PROFILE, kit_copy / 'mirrors/rocky9.x86_64.json')
        shutil.copy2(MIRROR_ARM64_PROFILE, kit_copy / 'mirrors/rocky9.aarch64.json')
        result = self.run_build('--arch', 'x86_64', script=kit_copy / 'build.sh', env=self.base_env(home))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(f'the kit has no tests directory ({kit_copy / "tests"}); move the kit into a subdirectory '
                      'such as ~/kits/ and run the build again', result.stderr)
        self.assertEqual(sorted(path.name for path in home.iterdir()), [kit_copy.name])

    def test_custom_mirror_name_default_preserves_three_rpm_upstreams_and_no_register_hint(self):
        work = self.require_trusted_work()
        out_dir = work / 'custom-mirror'
        result = self.run_build(
            '--arch', 'x86_64',
            '--recipe-dir', str(out_dir),
            '--mirror-name', 'corporate-rocky9',
            '--mirror-default',
            '--no-register-hint',
            env=self.base_env(work),
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        mirror_out = out_dir / 'corporate-rocky9-mirror-9-x86_64-1.json'
        raw = mirror_out.read_bytes()
        self.assertNotIn(b'\r', raw)
        self.assertFalse(raw.startswith(b'\xef\xbb\xbf'))
        data = json.loads(raw.decode('utf-8'))
        self.assertEqual(data, {
            'schema': 1,
            'name': 'corporate-rocky9',
            'revision': '9-x86_64-1',
            'default': True,
            'upstreams': EXPECTED_UPSTREAMS,
        })
        self.assertNotIn('--hull-toolchain add', result.stdout)
        self.assertNotIn('--hull-mirror add', result.stdout)

        with_hint = self.run_build(
            '--arch', 'x86_64',
            '--recipe-dir', str(out_dir),
            '--mirror-name', 'corporate-rocky9',
            '--mirror-default',
            env=self.base_env(work),
        )
        self.assertEqual(with_hint.returncode, 0, with_hint.stderr)
        self.assertIn('hull-core --hull-mirror verify corporate-rocky9', with_hint.stdout)
        self.assertNotIn('.hull-mirrors.json', with_hint.stdout)

        arm_dir = work / 'custom-mirror-arm64'
        arm_custom = self.run_build(
            '--arch', 'aarch64',
            '--recipe-dir', str(arm_dir),
            '--mirror-name', 'corporate-rocky9',
            '--mirror-default',
            '--no-register-hint',
            env=self.base_env(work),
        )
        self.assertEqual(arm_custom.returncode, 0, arm_custom.stderr)
        arm_data = json.loads((arm_dir / 'corporate-rocky9-mirror-9-aarch64-1.json').read_text(encoding='utf-8'))
        self.assertEqual(arm_data, {
            'schema': 1,
            'name': 'corporate-rocky9',
            'revision': '9-aarch64-1',
            'default': True,
            'upstreams': EXPECTED_ARM64_UPSTREAMS,
        })

    def test_rejects_invalid_mirror_name_without_writing(self):
        work = self.require_trusted_work()
        out_dir = work / 'bad-mirror'
        for bad in ('BadName', '', '../escape', 'my rocky9'):
            with self.subTest(bad=bad):
                result = self.run_build('--recipe-dir', str(out_dir),
                                        '--mirror-name', bad, env=self.base_env(work))
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(out_dir.exists())

    def test_rejects_unknown_argument_and_missing_home(self):
        result = self.run_build('--unknown-flag')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('unknown argument', result.stderr)

        no_home = self.run_build(env={'PATH': os.environ.get('PATH', '/usr/bin:/bin')})
        self.assertNotEqual(no_home.returncode, 0)
        self.assertIn('--recipe-dir', no_home.stderr)


class SandboxCrossValidationTests(unittest.TestCase):
    def test_installed_files_pass_sandbox_container_validation(self):
        sandbox_root = find_sandbox_container()
        if sandbox_root is None:
            self.skipTest('Sibling hull checkout not found; set HULL_REFERENCE_DIR to cross-validate')
        trusted_root = trusted_temp_root()
        if trusted_root is None:
            self.skipTest('No private trusted temp root found; set ROCKY9_TOOLCHAIN_TEST_TMPDIR to a 0700 directory')

        with tempfile.TemporaryDirectory(prefix='rocky9-tc-xval-', dir=str(trusted_root)) as raw_tmp:
            work = Path(raw_tmp)
            os.chmod(work, 0o700)
            home = work / 'home'
            home.mkdir(mode=0o700)
            xdg_data = work / 'xdg-data'
            xdg_data.mkdir(mode=0o700)

            kit_copy = home / 'rocky9-systemd-toolchain'
            (kit_copy / 'recipes').mkdir(parents=True)
            (kit_copy / 'mirrors').mkdir(parents=True)
            (kit_copy / 'tests').mkdir(parents=True)
            shutil.copy2(BUILD_SH, kit_copy / 'build.sh')
            shutil.copy2(ROCKY9_RECIPE, kit_copy / 'recipes/rocky9-systemd.x86_64.json')
            shutil.copy2(ROCKY9_ARM64_RECIPE, kit_copy / 'recipes/rocky9-systemd.aarch64.json')
            shutil.copy2(MIRROR_PROFILE, kit_copy / 'mirrors/rocky9.x86_64.json')
            shutil.copy2(MIRROR_ARM64_PROFILE, kit_copy / 'mirrors/rocky9.aarch64.json')

            env = {
                'PATH': os.environ.get('PATH', '/usr/bin:/bin'),
                'HOME': str(home),
                'XDG_DATA_HOME': str(xdg_data),
            }
            res = subprocess.run(
                ['bash', str(kit_copy / 'build.sh'), '--arch', 'x86_64'],
                cwd=str(kit_copy),
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            arm_out_dir = home / '.config/rocky9-systemd-toolchain-aarch64'
            arm_res = subprocess.run(
                ['bash', str(kit_copy / 'build.sh'), '--arch', 'aarch64',
                 '--recipe-dir', str(arm_out_dir), '--mirror-name', 'rocky9-arm64',
                 '--no-register-hint'],
                cwd=str(kit_copy),
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(arm_res.returncode, 0, arm_res.stderr)

            custom_res = subprocess.run(
                ['bash', str(kit_copy / 'build.sh'), '--arch', 'x86_64',
                 '--mirror-name', 'corporate-rocky9', '--mirror-default', '--no-register-hint'],
                cwd=str(kit_copy),
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(custom_res.returncode, 0, custom_res.stderr)

            out_dir = home / '.config/rocky9-systemd-toolchain'
            recipe_out = out_dir / 'rocky9-systemd-1.1.0.json'
            arm_recipe_out = arm_out_dir / 'rocky9-systemd-1.1.0.json'
            mirror_out = out_dir / 'rocky9-mirror-9-x86_64-1.json'
            arm_mirror_out = arm_out_dir / 'rocky9-arm64-mirror-9-aarch64-1.json'
            custom_mirror_out = out_dir / 'corporate-rocky9-mirror-9-x86_64-1.json'

            ws_default = work / 'ws-default'
            ws_default.mkdir(mode=0o700)
            ws_selected = work / 'ws-selected'
            ws_selected.mkdir(mode=0o700)
            (ws_selected / '.hull-mirrors.json').write_text('{"profiles": ["rocky9"]}\n', encoding='utf-8')

            checker = """
import os, sys
from pathlib import Path

sandbox = Path(sys.argv[1])
recipe_path = Path(sys.argv[2])
arm_recipe_path = Path(sys.argv[3])
mirror_path = Path(sys.argv[4])
arm_mirror_path = Path(sys.argv[5])
custom_mirror_path = Path(sys.argv[6])
ws_default = Path(sys.argv[7])
ws_selected = Path(sys.argv[8])
client_dir = Path(sys.argv[9])

sys.path.insert(0, str(sandbox / 'setup'))
sys.path.insert(0, str(sandbox / 'network'))

import toolchains
import mirrors
import mirror_settings

for path, digest_prefix in (
    (recipe_path, 'sha256:99cbe0f1'),
    (arm_recipe_path, 'sha256:6e04b867'),
):
    toolchains.check_recipe_location(path, os.environ)
    recipe = toolchains.load_recipe(path)
    assert recipe['name'] == 'rocky9-systemd'
    assert recipe['version'] == '1.1.0'
    assert recipe['default'] is False
    assert recipe['registries'] == ['rocky9']
    assert digest_prefix in recipe['images'][0]['image']

assert mirrors.main(['add', str(mirror_path)], env=os.environ) == 0
assert mirrors.main(['add', str(arm_mirror_path)], env=os.environ) == 0
assert mirrors.main(['add', str(custom_mirror_path)], env=os.environ) == 0

lib = mirrors.library_path(os.environ)
installed = mirrors.installed_profiles(lib)
assert set(installed) == {'rocky9', 'rocky9-arm64', 'corporate-rocky9'}, installed
assert installed['rocky9']['default'] is False
assert installed['rocky9-arm64']['default'] is False
assert installed['rocky9-arm64']['revision'] == '9-aarch64-1'
assert installed['corporate-rocky9']['default'] is True
assert [u['id'] for u in installed['rocky9']['upstreams']] == ['baseos', 'appstream', 'extras']
assert [u['id'] for u in installed['rocky9-arm64']['upstreams']] == ['baseos', 'appstream', 'extras']
assert [u['id'] for u in installed['corporate-rocky9']['upstreams']] == ['baseos', 'appstream', 'extras']

snap_default = mirrors.selection_snapshot(ws_default, [ws_default], [], os.environ)
assert set(snap_default['profiles']) == {'corporate-rocky9'}, snap_default

snap_selected = mirrors.selection_snapshot(ws_selected, [ws_selected], [], os.environ)
assert set(snap_selected['profiles']) == {'corporate-rocky9', 'rocky9'}, snap_selected

rpm_env = mirror_settings.settings(client_dir, {'rocky9': installed['rocky9']})
assert rpm_env == {}, rpm_env
"""
            xval = subprocess.run(
                [sys.executable, '-I', '-c', checker,
                 str(sandbox_root), str(recipe_out), str(arm_recipe_out),
                 str(mirror_out), str(arm_mirror_out), str(custom_mirror_out),
                 str(ws_default), str(ws_selected), str(work / 'client')],
                cwd=str(kit_copy / 'tests'),
                env=env,
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(xval.returncode, 0, xval.stdout + '\n' + xval.stderr)


class SmokeScriptTests(unittest.TestCase):
    def setUp(self):
        root = trusted_temp_root()
        self.tmp = tempfile.TemporaryDirectory(prefix='rocky9-tc-smoke-', dir=str(root) if root is not None else None)
        self.addCleanup(self.tmp.cleanup)
        self.work = Path(self.tmp.name)

    def start_mock_mirror(self, allowed_paths):
        seen_paths = []

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                seen_paths.append(self.path)
                if self.path in allowed_paths:
                    body = b'<?xml version="1.0" encoding="UTF-8"?><repomd></repomd>\n'
                    self.send_response(200)
                    self.send_header('Content-Type', 'application/xml')
                    self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                else:
                    body = b'forbidden\n'
                    self.send_response(403)
                    self.send_header('Content-Length', str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)

            def log_message(self, format, *args):
                pass

        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return server.server_address[1], seen_paths

    def make_fake_podman(self, *, image_exists=True, netnone='isolated'):
        """A fake session engine; netnone is the --network=none probe outcome: isolated, reached or other."""
        fake_bin = self.work / 'fake-bin'
        fake_bin.mkdir(exist_ok=True)
        log_file = self.work / 'podman.log'
        if log_file.exists():
            log_file.unlink()
        fake_podman = fake_bin / 'podman'
        fake_podman.write_text(
            '#!/usr/bin/env bash\n'
            'set -euo pipefail\n'
            f'printf "%s\\n" "$*" >> {str(log_file)!r}\n'
            'case "${1:-}" in\n'
            '  info) echo "true"; exit 0 ;;\n'
            f'  image) exit {0 if image_exists else 1} ;;\n'
            '  create) echo "cid-mock-123"; exit 0 ;;\n'
            '  start) exit 0 ;;\n'
            '  exec) exit 0 ;;\n'
            '  run)\n'
            f'    case {netnone!r} in\n'
            '      reached) exit 0 ;;\n'
            '      isolated)\n'
            '        echo "  - Curl error (7): Couldn\'t connect to server for http://127.0.0.1:18081/mirror/ '
            '[Failed to connect to 127.0.0.1 port 18081: Connection refused]"\n'
            '        echo "Error: Failed to download metadata for repo \'m-baseos\'" >&2\n'
            '        exit 1 ;;\n'
            '      *) echo "Error: creating container storage: the container name is already in use" >&2; exit 125 ;;\n'
            '    esac\n'
            '    ;;\n'
            '  rm) exit 0 ;;\n'
            'esac\n'
            'exit 1\n',
            encoding='utf-8',
        )
        os.chmod(fake_podman, 0o755)
        return fake_bin, log_file

    def run_smoke(self, *args, fake_bin, extra_env=None):
        env = {
            'PATH': f"{fake_bin}:{os.environ.get('PATH', '/usr/bin:/bin')}",
        }
        if extra_env:
            env.update(extra_env)
        return subprocess.run(
            ['bash', str(ROOT / 'tests/smoke-dnf-mirror.sh'), *args],
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_smoke_dnf_mirror_passes_default_and_custom_package_and_cleans_up(self):
        port, seen = self.start_mock_mirror({
            '/mirror/rocky9/baseos/repodata/repomd.xml',
            '/mirror/corporate-rocky9/baseos/repodata/repomd.xml',
        })
        fake_bin, log_file = self.make_fake_podman(image_exists=True, netnone='isolated')
        base_url = f'http://127.0.0.1:{port}/mirror'

        res = self.run_smoke(fake_bin=fake_bin, extra_env={'ROCKY9_MIRROR_BASE': base_url})
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn('Rocky Linux 9 DNF mirror smoke test passed (tree via rocky9).', res.stdout)
        self.assertIn('/mirror/rocky9/baseos/repodata/repomd.xml', seen)
        calls = log_file.read_text(encoding='utf-8')
        # Checked before the image reference, which depends on the host architecture.
        install = [line for line in calls.splitlines() if line.startswith('exec ') and 'install -- tree' in line]
        probe = [line for line in calls.splitlines() if line.startswith('run ') and '--network=none' in line]
        self.assertEqual(len(install), 1, calls)
        self.assertEqual(len(probe), 1, calls)
        self.assertIn('--setopt=m-baseos.skip_if_unavailable=False', install[0])
        self.assertIn('--setopt=m-app.skip_if_unavailable=False', install[0])
        self.assertIn('--setopt=m-baseos.skip_if_unavailable=False', probe[0])
        self.assertIn(f'image exists {PINNED_IMAGE}', calls)
        self.assertIn('--setopt=m-baseos.gpgcheck=1', calls)
        self.assertIn('--setopt=m-app.gpgcheck=1', calls)
        self.assertIn('file:///etc/pki/rpm-gpg/RPM-GPG-KEY-Rocky-9', calls)
        self.assertIn('install -- tree', calls)
        self.assertIn('rpm -q -- tree', calls)
        self.assertIn('--network=none', calls)
        self.assertIn('rm --force --ignore --time 5 cid-mock-123', calls)

        res_custom = self.run_smoke(
            'jq',
            fake_bin=fake_bin,
            extra_env={'ROCKY9_MIRROR_BASE': base_url, 'ROCKY9_MIRROR_PROFILE': 'corporate-rocky9'},
        )
        self.assertEqual(res_custom.returncode, 0, res_custom.stderr)
        self.assertIn('Rocky Linux 9 DNF mirror smoke test passed (jq via corporate-rocky9).', res_custom.stdout)
        self.assertIn('/mirror/corporate-rocky9/baseos/repodata/repomd.xml', seen)
        calls_custom = log_file.read_text(encoding='utf-8')
        self.assertIn('install -- jq', calls_custom)
        self.assertIn('rpm -q -- jq', calls_custom)

    def test_smoke_dnf_mirror_selects_aarch64_image_on_arm64(self):
        port, _ = self.start_mock_mirror({'/mirror/rocky9/baseos/repodata/repomd.xml'})
        fake_bin, log_file = self.make_fake_podman(image_exists=True, netnone='isolated')
        fake_uname = fake_bin / 'uname'
        fake_uname.write_text('#!/bin/sh\necho aarch64\n', encoding='utf-8')
        os.chmod(fake_uname, 0o755)
        res = self.run_smoke(fake_bin=fake_bin, extra_env={'ROCKY9_MIRROR_BASE': f'http://127.0.0.1:{port}/mirror'})
        self.assertEqual(res.returncode, 0, res.stderr)
        calls = log_file.read_text(encoding='utf-8')
        self.assertIn(f'image exists {PINNED_ARM64_IMAGE}', calls)

    def test_smoke_dnf_mirror_reports_missing_image_without_creating_container(self):
        fake_bin, log_file = self.make_fake_podman(image_exists=False)
        res = self.run_smoke(fake_bin=fake_bin)
        self.assertNotEqual(res.returncode, 0)
        self.assertIn('README.md', res.stderr)
        self.assertIn('--hull-toolchain add', res.stderr)
        calls = log_file.read_text(encoding='utf-8')
        self.assertNotIn('create ', calls)

    def test_smoke_dnf_mirror_reports_inactive_mirror_without_creating_container(self):
        port, _ = self.start_mock_mirror(set())
        fake_bin, log_file = self.make_fake_podman(image_exists=True)
        res = self.run_smoke(
            fake_bin=fake_bin,
            extra_env={'ROCKY9_MIRROR_BASE': f'http://127.0.0.1:{port}/mirror'},
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn('README.md', res.stderr)
        self.assertIn('--mirror-default', res.stderr)
        self.assertIn('.hull-mirrors.json', res.stderr)
        calls = log_file.read_text(encoding='utf-8')
        self.assertNotIn('create ', calls)

    def test_smoke_dnf_mirror_fails_when_network_none_reaches_mirror_and_still_cleans_up(self):
        port, _ = self.start_mock_mirror({'/mirror/rocky9/baseos/repodata/repomd.xml'})
        fake_bin, log_file = self.make_fake_podman(image_exists=True, netnone='reached')
        res = self.run_smoke(
            fake_bin=fake_bin,
            extra_env={'ROCKY9_MIRROR_BASE': f'http://127.0.0.1:{port}/mirror'},
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn('Container with --network=none unexpectedly reached the local mirror', res.stderr)
        self.assertNotIn('smoke test passed', res.stdout)
        calls = log_file.read_text(encoding='utf-8')
        self.assertIn('rm --force --ignore --time 5 cid-mock-123', calls)

    def test_smoke_dnf_mirror_fails_when_network_none_probe_fails_without_connection_error(self):
        port, _ = self.start_mock_mirror({'/mirror/rocky9/baseos/repodata/repomd.xml'})
        fake_bin, log_file = self.make_fake_podman(image_exists=True, netnone='other')
        res = self.run_smoke(
            fake_bin=fake_bin,
            extra_env={'ROCKY9_MIRROR_BASE': f'http://127.0.0.1:{port}/mirror'},
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn('isolation probe failed without a connection error (status 125)', res.stderr)
        self.assertIn('the container name is already in use', res.stderr)
        self.assertNotIn('smoke test passed', res.stdout)
        calls = log_file.read_text(encoding='utf-8')
        self.assertIn('rm --force --ignore --time 5 cid-mock-123', calls)

    def test_smoke_dnf_mirror_rejects_invalid_package_and_profile(self):
        fake_bin, log_file = self.make_fake_podman(image_exists=True)
        bad_pkg = self.run_smoke('-bad', fake_bin=fake_bin)
        self.assertNotEqual(bad_pkg.returncode, 0)
        self.assertIn('invalid package', bad_pkg.stderr)
        self.assertFalse(log_file.exists())

        bad_prof = self.run_smoke(fake_bin=fake_bin, extra_env={'ROCKY9_MIRROR_PROFILE': 'BadProfile'})
        self.assertNotEqual(bad_prof.returncode, 0)
        self.assertIn('ROCKY9_MIRROR_PROFILE', bad_prof.stderr)
        self.assertFalse(log_file.exists())


class ReadmeTests(unittest.TestCase):
    def test_readme_covers_platforms_mirror_activation_dnf_and_tests(self):
        text = (ROOT / 'README.md').read_text(encoding='utf-8')
        for expected in (
            'Linux and WSL',
            'Windows (Podman Machine)',
            'macOS (Apple Silicon Podman Machine)',
            'recipes/rocky9-systemd.x86_64.json',
            'recipes/rocky9-systemd.aarch64.json',
            'mirrors/rocky9.x86_64.json',
            'mirrors/rocky9.aarch64.json',
            'rocky9-mirror-9-x86_64-1.json',
            'rocky9-mirror-9-aarch64-1.json',
            'hull-opal',
            'podman machine ssh',
            './build.sh',
            '.\\build.ps1',
            '--arch',
            '--recipe-dir',
            '--mirror-name',
            '--mirror-default',
            '--no-register-hint',
            '-Arch',
            '-RecipeDir',
            '-MirrorName',
            '-MirrorDefault',
            '-NoRegisterHint',
            '0700',
            'chmod 700',
            '--hull-toolchain add',
            '--hull-toolchain verify rocky9-systemd',
            '--hull-toolchain remove rocky9-systemd',
            '--hull-mirror add',
            '--hull-mirror verify rocky9',
            '--hull-mirror remove rocky9',
            '.hull-mirrors.json',
            'http://127.0.0.1:18081/mirror/rocky9/baseos/',
            'http://127.0.0.1:18081/mirror/rocky9/appstream/',
            'http://127.0.0.1:18081/mirror/rocky9/extras/',
            'gpgcheck=1',
            'RPM-GPG-KEY-Rocky-9',
            '--setopt=m-baseos.skip_if_unavailable=False --setopt=m-app.skip_if_unavailable=False',
            '/toolchains/toolchains.md',
            'tests/smoke-systemd.sh',
            'tests/smoke-dnf-mirror.sh',
            'tests\\build_ps1_tests.ps1',
            'ROCKY9_TOOLCHAIN_TEST_TMPDIR',
            'dl.rockylinux.org',
            PINNED_IMAGE,
            PINNED_ARM64_IMAGE,
        ):
            with self.subTest(expected=expected):
                self.assertIn(expected, text)
        self.assertNotIn('hull-ref-', text)
        self.assertNotIn('cd ~ &&', text)
        self.assertNotIn('cd "$HOME" &&', text)


    def test_readme_names_the_hull_machine_and_describes_recreation(self):
        text = (ROOT / 'README.md').read_text(encoding='utf-8')
        def section(heading):
            start = text.index(heading + '\n')
            match = re.search(r'^(?:##|###) ', text[start + len(heading) + 1:], re.M)
            end = start + len(heading) + 1 + match.start() if match else len(text)
            return text[start:end]
        operators = section('## Operators')
        windows = section('### Windows (Podman Machine)')
        macos = section('### macOS (Apple Silicon Podman Machine)')
        with self.subTest(section='Operators'):
            self.assertIn('mirror profiles and saved recipes stay on the host',
                          ' '.join(operators.split()))
        for expected in ('podman machine stop hull',
                         'podman machine set hull --import-native-ca',
                         'podman machine start hull',
                         '%USERPROFILE%\\.config\\hull\\shared\\mirrors\\',
                         '%USERPROFILE%\\.config\\hull\\shared\\toolchains\\',
                         'hull-core --hull-toolchain restore'):
            with self.subTest(section='Windows', expected=expected):
                self.assertIn(expected, windows)
        for expected in ('~/.config/hull/shared/mirrors/',
                         '~/.config/hull/shared/toolchains/',
                         'hull-core --hull-toolchain restore'):
            with self.subTest(section='macOS', expected=expected):
                self.assertIn(expected, macos)
        with self.subTest(section='README'):
            self.assertNotIn('its toolchain and mirror libraries are', text)
            self.assertNotRegex(text, r'podman machine (?:stop|start|set)(?! hull\b)')

    def test_readme_installs_the_release_of_version(self):
        text = (ROOT / 'README.md').read_text(encoding='utf-8')
        operator, heading, maintainers = text.partition(MAINTAINERS)
        self.assertTrue(heading, 'missing maintainer section')
        for repo_only in ('git clone', 'git pull', 'tests/', 'tests\\', 'unittest', 'this checkout'):
            with self.subTest(repo_only=repo_only):
                self.assertNotIn(repo_only, operator)
        self.assertIn(f'git clone https://github.com/yarilc/{KIT}.git', maintainers)
        self.assertIn('git pull', maintainers)
        download = f'https://github.com/yarilc/{KIT}/releases/download/v{VERSION}/'
        attestation = f'--signer-workflow yarilc/{KIT}/.github/workflows/release.yml'
        sections = {
            '### Linux and WSL': (f'{download}{KIT}-v{VERSION}.tar.gz', f"grep ' {KIT}-v{VERSION}.tar.gz$' SHA256SUMS | sha256sum -c -",
                                   f'tar -xzf {KIT}-v{VERSION}.tar.gz', f'cd ~/kits/{KIT}-v{VERSION}'),
            '### Windows (Podman Machine)': (f'{download}{KIT}-v{VERSION}.zip', 'Get-FileHash', 'Unblock-File',
                                             f'Expand-Archive -LiteralPath {KIT}-v{VERSION}.zip -DestinationPath C:\\Kits',
                                             f'Set-Location -LiteralPath C:\\Kits\\{KIT}-v{VERSION}'),
            '### macOS (Apple Silicon Podman Machine)': (f'{download}{KIT}-v{VERSION}.tar.gz',
                                                         f"grep ' {KIT}-v{VERSION}.tar.gz$' SHA256SUMS | shasum -a 256 -c -",
                                                         f'cd ~/kits/{KIT}-v{VERSION}'),
        }
        headings = list(sections)
        for index, title in enumerate(headings):
            start = operator.index(title + '\n')
            end = operator.index('\n## ', start)
            if index + 1 < len(headings):
                end = min(end, operator.index(headings[index + 1] + '\n'))
            section = operator[start:end]
            for expected in ('#### Install from a release', f'{download}SHA256SUMS', 'gh attestation verify',
                             attestation, *sections[title]):
                with self.subTest(section=title, expected=expected):
                    self.assertIn(expected, section)
        for expected in (f'cd /home/me/kits/{KIT}-v{VERSION} && hull-core --hull-toolchain add',
                         f"Set-Location -LiteralPath 'C:\\Kits\\{KIT}-v{VERSION}'",
                         'does not prove where the archive came from', '## Upgrading and rolling back',
                         'hull-core --hull-toolchain verify rocky9-systemd'):
            with self.subTest(expected=expected):
                self.assertIn(expected, operator)


if __name__ == '__main__':
    unittest.main()
