"""The build workflow: the four packages built together for Windows and Linux, one release, the same checks."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "build-windows.yml"
NOTIFY = ROOT / "packaging" / "notify" / "notify-bundle.yml"
SCRIPTS = ROOT / "packaging" / "windows"

TABS = {"brasil": "plugin:terrascope-br", "grande_sp": "plugin:terrascope-rmsp"}
LAYERS = {
    "br_global_rain": "plugin:terrascope-br-core", "br_global_temp": "plugin:terrascope-br-core",
    "br_ufs": "plugin:terrascope-br-core", "br_municipios": "plugin:terrascope-br-core",
    "br_inmet_alerts": "plugin:terrascope-br-core",
    "br_fires": "plugin:terrascope-br", "br_quakes": "plugin:terrascope-br",
    "br_viario": "plugin:terrascope-rmsp", "br_radar": "plugin:terrascope-rmsp",
    "br_pmsp_cge": "plugin:terrascope-rmsp",
}
PACKAGES = (("terrascope-br-core", "terrascope_br_core"), ("terrascope-br", "terrascope_br"),
            ("terrascope-rmsp", "terrascope_rmsp"))


def _load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def workflow():
    return _load(WORKFLOW)


@pytest.fixture(scope="module")
def jobs(workflow):
    return workflow["jobs"]


def _script(job) -> str:
    return "\n".join(step.get("run", "") for step in job["steps"])


# ---- structure --------------------------------------------------------------------------

def test_the_windows_check_keeps_its_id_and_both_builds_follow_the_names_job(jobs):
    assert list(jobs) == ["names", "build", "build-linux", "publish"]
    for name in ("build", "build-linux"):
        assert jobs[name]["needs"] == "names"
        assert jobs[name]["if"] == "needs.names.outputs.skip != 'true'"


def test_linux_builds_on_the_core_release_runners(jobs):
    matrix = jobs["build-linux"]["strategy"]["matrix"]["include"]
    assert {(m["os"], m["arch"]) for m in matrix} == {("ubuntu-22.04", "x86_64"), ("ubuntu-22.04-arm", "arm64")}


def test_both_builds_install_build_and_check_with_the_same_scripts(jobs):
    for name in ("build", "build-linux"):
        script = _script(jobs[name])
        assert ("bash packaging/windows/install_bundle.sh ${{ needs.names.outputs.core_sha }} "
                "${{ needs.names.outputs.brcore_sha }} ${{ needs.names.outputs.rmsp_sha }}") in script
        assert "bash packaging/windows/build_bundle.sh" in script
        assert "bash packaging/windows/check_bundle.sh dist/terrascope/terrascope" in script
    assert "build_bundle.sh --collect-all tzdata" in _script(jobs["build"])
    assert "tzdata" not in _script(jobs["build-linux"])


def test_the_linux_tarball_follows_the_windows_zip_name(jobs):
    windows, linux = _script(jobs["build"]), _script(jobs["build-linux"])
    assert 'zip="terrascope-br_${version}_windows_x86_64.zip"' in windows
    assert 'tarball="terrascope-br_${version}_linux_${ARCH}.tar.gz"' in linux
    for text in (windows, linux):
        assert 'version="${core_version}-${TAG#windows-}"' in text


def test_publish_waits_for_every_build_and_attaches_all_assets(jobs):
    publish = jobs["publish"]
    assert publish["needs"] == ["names", "build", "build-linux"]
    download = next(step for step in publish["steps"] if step.get("uses", "").startswith("actions/download-artifact"))
    assert download["with"]["merge-multiple"] is True
    script = _script(publish)
    assert "--linux-asset" in script
    assert 'gh release create "$TAG" release/*' in script


def test_publish_puts_the_release_number_in_the_manifest_before_publishing(jobs):
    names = [step.get("name") for step in jobs["publish"]["steps"]]
    rewrite = names.index("Put the release number in the Scoop manifest")
    assert names.index("Name the release") < rewrite < names.index("Publish the release")
    step = jobs["publish"]["steps"][rewrite]
    assert step["env"]["TITLE"] == "${{ steps.title.outputs.name }}"
    assert '--release "${TITLE%% *}" --manifest release/terrascope-br.json' in step["run"]


# ---- the four packages --------------------------------------------------------------------

def test_the_names_job_resolves_the_three_other_packages_and_names_the_tag_from_four_commits(workflow, jobs):
    names = jobs["names"]
    assert set(names["outputs"]) == {"tag", "core_sha", "brcore_sha", "rmsp_sha", "skip", "latest"}
    step = next(step for step in names["steps"] if step.get("id") == "names")
    assert step["env"]["CORE_REF"] == "${{ github.event.client_payload.core || inputs.core_ref || 'main' }}"
    assert step["env"]["BRCORE_REF"] == "${{ github.event.client_payload.brcore || inputs.brcore_ref || 'main' }}"
    assert step["env"]["RMSP_REF"] == "${{ github.event.client_payload.rmsp || inputs.rmsp_ref || 'main' }}"
    run = step["run"]
    for repo, ref in (("CORE_REPO", "CORE_REF"), ("BRCORE_REPO", "BRCORE_REF"), ("RMSP_REPO", "RMSP_REF")):
        assert f'resolve "${repo}" "${ref}"' in run
        # A pull request into an integration branch builds with the other packages' branch of that name.
        assert f'{ref}=$(base_or "${repo}" "${ref}")' in run
    assert step["env"]["BASE_REF"] == "${{ github.base_ref }}"
    assert 'release_name.py tag --commits "$core_sha" "$br_sha" "$brcore_sha" "$rmsp_sha"' in run
    env = workflow["env"]
    assert env["BRCORE_REPO"] == "fernandoaugusto21/TerrascopeBrCore"
    assert env["RMSP_REPO"] == "fernandoaugusto21/TerrascopeRmsp"


def test_a_dispatch_from_any_package_or_by_hand_starts_a_build(workflow):
    on = workflow[True]   # YAML reads the key "on" as True
    assert on["repository_dispatch"]["types"] == ["core-main", "brcore-main", "rmsp-main"]
    assert set(on["workflow_dispatch"]["inputs"]) == {"core_ref", "brcore_ref", "rmsp_ref", "version"}
    assert on["schedule"]


def test_the_release_notes_compare_all_four_repositories(jobs):
    script = _script(jobs["publish"])
    assert "read -r previous_core previous_br previous_brcore previous_rmsp" in script
    for pair in ('"$CORE_REPO $previous_core $CORE_SHA"', '"$BRCORE_REPO $previous_brcore $BRCORE_SHA"',
                 '"$REPO $previous_br $BR_SHA"', '"$RMSP_REPO $previous_rmsp $RMSP_SHA"'):
        assert pair in script
    assert 'if [ "$base" = "-" ]' in script and "select(.merged_at)" in script


def test_the_build_scripts_install_copy_and_collect_every_package():
    install = (SCRIPTS / "install_bundle.sh").read_text(encoding="utf-8")
    build = (SCRIPTS / "build_bundle.sh").read_text(encoding="utf-8")
    order = [install.index(f'"{dist} @ git+') for dist in ("terrascope", "terrascope-br-core", "terrascope-rmsp")]
    assert order == sorted(order) and install.index("pip install . pyinstaller") > order[-1]
    for dist, module in PACKAGES:
        assert f'"$PYTHON" -m {module}' in install
        assert f"--copy-metadata {dist} " in build
        assert f"--collect-all {module} " in build
    assert "--onedir" in build and "--onefile" not in build


def test_the_notify_workflow_sends_its_package_with_the_token_and_does_nothing_without_it():
    notify = _load(NOTIFY)
    assert notify[True]["push"]["branches"] == ["main"]
    step = notify["jobs"]["notify"]["steps"][0]
    assert step["env"]["GH_TOKEN"] == "${{ secrets.BUNDLE_DISPATCH_TOKEN }}"
    run = step["run"]
    assert "TerrascopeBrCore) package=brcore" in run and "TerrascopeRmsp) package=rmsp" in run
    assert run.index('if [ -z "$GH_TOKEN" ]') < run.index("gh api repos/fernandoaugusto21/TerrascopeBr/dispatches")
    assert '"event_type=$package-main"' in run and '"client_payload[$package]=${{ github.sha }}"' in run


# ---- check_bundle.sh, run against a stand-in executable ------------------------------------

def _bash() -> str | None:
    # On Windows, Git's bash: the bash.exe of System32 runs WSL, with other paths.
    if os.name == "nt":
        for candidate in (r"C:\Program Files\Git\bin\bash.exe", r"C:\Program Files (x86)\Git\bin\bash.exe"):
            if Path(candidate).exists():
                return candidate
        return None
    return shutil.which("bash")


def _fake_exe(folder: Path, tabs: dict, layers: dict) -> Path:
    tab_lines = "".join(f" {n}\\t{name}\\tbasemap\\tblurb\\t{origin}\\n" for n, (name, origin) in enumerate(tabs.items(), 5))
    layer_lines = "".join(f"{name}\\toff\\t-\\t{origin}\\n" for name, origin in layers.items())
    exe = folder / "terrascope"
    exe.write_text("#!/usr/bin/env bash\n"
                   'case "$1" in\n'
                   "  --version) echo 'terrascope 1.1.0' ;;\n"
                   f"  --list-tabs) printf '*1\\tmap\\tbasemap\\tworld\\tbuilt-in\\n{tab_lines}' ;;\n"
                   f"  --list-layers) printf 'basemap\\ton\\t-\\tbuilt-in\\n{layer_lines}' ;;\n"
                   "esac\n", encoding="utf-8", newline="\n")
    exe.chmod(0o755)
    return exe


def _check(tmp_path, tabs, layers):
    bash = _bash()
    if not bash:
        pytest.skip("no bash")
    exe = _fake_exe(tmp_path, tabs, layers)
    script = SCRIPTS / "check_bundle.sh"
    return subprocess.run([bash, script.as_posix(), exe.as_posix()], cwd=tmp_path, capture_output=True, text=True,
                          encoding="utf-8")


def test_the_check_passes_with_both_tabs_and_every_layer_from_its_package(tmp_path):
    result = _check(tmp_path, TABS, LAYERS)
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize("change", ["missing tab", "layer from another package", "missing layer", "gauges"])
def test_the_check_fails_on_a_wrong_build(tmp_path, change):
    tabs, layers = dict(TABS), dict(LAYERS)
    if change == "missing tab":
        del tabs["grande_sp"]
    elif change == "layer from another package":
        layers["br_viario"] = "plugin:terrascope-br"
    elif change == "missing layer":
        del layers["br_inmet_alerts"]
    else:
        layers["br_gauges"] = "plugin:terrascope-rmsp"
    result = _check(tmp_path, tabs, layers)
    assert result.returncode == 1
    assert "::error::" in result.stdout
