"""The build workflow: one release with the Windows zip and the Linux tar.gz files, the same checks on both."""

import re
from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

WORKFLOW = Path(__file__).parents[1] / ".github" / "workflows" / "build-windows.yml"


@pytest.fixture(scope="module")
def jobs():
    return yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))["jobs"]


def _script(job) -> str:
    return "\n".join(step.get("run", "") for step in job["steps"])


def _checked_layers(job) -> list[str]:
    match = re.search(r"for layer in (.*?); do", _script(job), re.S)
    assert match, "no layer check"
    return match.group(1).replace("\\", " ").split()


def test_the_windows_check_keeps_its_id_and_both_builds_follow_the_names_job(jobs):
    assert list(jobs) == ["names", "build", "build-linux", "publish"]
    for name in ("build", "build-linux"):
        assert jobs[name]["needs"] == "names"
        assert jobs[name]["if"] == "needs.names.outputs.skip != 'true'"


def test_linux_builds_on_the_core_release_runners(jobs):
    matrix = jobs["build-linux"]["strategy"]["matrix"]["include"]
    assert {(m["os"], m["arch"]) for m in matrix} == {("ubuntu-22.04", "x86_64"), ("ubuntu-22.04-arm", "arm64")}


def test_both_builds_are_onedir_with_the_metadata_and_check_the_same_layers(jobs):
    for name in ("build", "build-linux"):
        script = _script(jobs[name])
        assert "--onedir" in script and "--onefile" not in script
        assert "--copy-metadata terrascope --copy-metadata terrascope-br" in script
        assert 'grep -q "plugin:terrascope-br" tabs.txt' in script
        assert 'grep -q "^br_gauges" layers.txt' in script
    assert _checked_layers(jobs["build"]) == _checked_layers(jobs["build-linux"])


def test_the_linux_tarball_follows_the_windows_zip_name(jobs):
    windows, linux = _script(jobs["build"]), _script(jobs["build-linux"])
    assert 'zip="terrascope-br_${version}_windows_x86_64.zip"' in windows
    assert 'tarball="terrascope-br_${version}_linux_${ARCH}.tar.gz"' in linux
    assert 'version="${core_version}-${TAG#windows-}"' in windows and 'version="${core_version}-${TAG#windows-}"' in linux


def test_publish_waits_for_every_build_and_attaches_all_assets(jobs):
    publish = jobs["publish"]
    assert publish["needs"] == ["names", "build", "build-linux"]
    download = next(step for step in publish["steps"] if step.get("uses", "").startswith("actions/download-artifact"))
    assert download["with"]["merge-multiple"] is True
    script = _script(publish)
    assert "--linux-asset" in script
    assert 'gh release create "$TAG" release/*' in script
