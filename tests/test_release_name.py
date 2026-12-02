"""The Windows build releases are named "0.<N> (<pull request titles>)" ("0.<N>.<M>" for a
hotfix), with the changelog of their pull requests as notes."""

import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "packaging" / "windows" / "release_name.py"
spec = importlib.util.spec_from_file_location("release_name", SCRIPT)
release_name = importlib.util.module_from_spec(spec)
spec.loader.exec_module(release_name)


def test_the_number_follows_the_highest_earlier_one():
    names = ["0.2 (Windows Support + .br plugin)", "Windows build windows-179e900-br930998f", "0.10 (x)"]
    assert release_name.next_number(names) == 11
    assert release_name.next_number(["Windows build windows-abc"]) == 1
    assert release_name.next_number(["0.2.1 (patch)"]) == 3   # after a hotfix of 0.2, the next minor is 0.3


def test_the_summary_joins_the_pull_request_titles():
    assert release_name.release_name(["0.2 (Windows Support + .br plugin)"],
                                     ["CGE regions: names, flood points, station and forecast",
                                      "Side panel: size the info box for the selected layer"]) == (
        "0.3 (CGE regions: names, flood points, station and forecast + "
        "Side panel: size the info box for the selected layer)")


def test_a_long_summary_is_cut_and_an_empty_one_says_rebuild():
    long = release_name.summary(["x" * 80, "y" * 80])
    assert len(long) == release_name.MAX_SUMMARY and long.endswith("…")
    assert release_name.release_name([], []) == "0.1 (rebuild)"
    assert release_name.summary(["A", "A", " "]) == "A"


def test_the_previous_release_says_what_it_was_built_from():
    releases = [{"name": "0.2 (Windows Support + .br plugin)", "tagName": "windows-cbe6c83-brf27ef28"},
                {"name": "0.3 (CGE regions)", "tagName": "windows-179e900-br930998f"},
                {"name": "Windows build windows-aaaaaaa-brbbbbbb", "tagName": "windows-aaaaaaa-brbbbbbb"}]
    assert release_name.previous_commits(releases) == ("179e900", "930998f")
    assert release_name.previous_commits([{"name": "Windows build x", "tagName": "windows-1234567-br89abcde"}]) is None


def test_the_tag_names_all_four_commits_and_old_tags_still_parse():
    tag = release_name.build_tag("a" * 40, "b" * 40, "c" * 40, "d" * 40)
    assert tag == "windows-aaaaaaa-brbbbbbbb-cccccccc-rddddddd"
    assert release_name.tag_commits(tag) == {"core": "aaaaaaa", "br": "bbbbbbb", "brcore": "ccccccc", "rmsp": "ddddddd"}
    assert release_name.tag_commits("windows-179e900-br930998f") == {
        "core": "179e900", "br": "930998f", "brcore": None, "rmsp": None}
    assert release_name.tag_commits("roads-20261122-0605") is None
    assert release_name.tag_commits("windows-179e900-br930998f-c1234567") is None   # both parts or none


def test_any_moved_commit_makes_a_new_tag():
    base = ["1" * 40, "2" * 40, "3" * 40, "4" * 40]
    tags = {release_name.build_tag(*base)}
    for index in range(4):
        moved = list(base)
        moved[index] = "f" * 40
        tags.add(release_name.build_tag(*moved))
    assert len(tags) == 5


def test_the_previous_build_reads_new_and_old_tags():
    old = {"name": "0.11 (Sync)", "tagName": "windows-8553ad5-br3ffc91b"}
    new = {"name": "0.12 (Split)", "tagName": "windows-1111111-br2222222-c3333333-r4444444"}
    assert release_name.previous_build([old]) == {"core": "8553ad5", "br": "3ffc91b", "brcore": None, "rmsp": None}
    assert release_name.previous_build([old, new])["rmsp"] == "4444444"
    assert release_name.previous_commits([old, new]) == ("1111111", "2222222")


def test_the_previous_and_tag_commands_print_four_parts(tmp_path):
    import json, subprocess, sys
    releases = tmp_path / "r.json"
    releases.write_text(json.dumps([{"name": "0.11 (Sync)", "tagName": "windows-8553ad5-br3ffc91b"}]), encoding="utf-8")
    run = lambda *args: subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
                                       check=True).stdout.strip()
    assert run("previous", "--releases", str(releases)) == "8553ad5 3ffc91b - -"
    releases.write_text(json.dumps([{"name": "0.12 (x)", "tagName": "windows-1111111-br2222222-c3333333-r4444444"}]),
                        encoding="utf-8")
    assert run("previous", "--releases", str(releases)) == "1111111 2222222 3333333 4444444"
    assert run("tag", "--commits", "a" * 40, "b" * 40, "c" * 40, "d" * 40) == "windows-aaaaaaa-brbbbbbbb-cccccccc-rddddddd"
    releases.write_text("[]", encoding="utf-8")
    assert run("previous", "--releases", str(releases)) == ""


def test_the_notes_group_the_pull_requests_by_repository_in_build_order():
    pulls = [_pull(5, "fb-r", repo="fernandoaugusto21/TerrascopeRmsp"),
             _pull(40, "fb-b"),
             _pull(3, "fb-c", repo="fernandoaugusto21/TerrascopeBrCore"),
             _pull(30, "fb-t", repo="fernandoaugusto21/Terrascope")]
    text = release_name.notes(pulls, "0.12")
    headings = [line for line in text.splitlines() if line.startswith("### ")]
    assert headings == ["### Terrascope (core)", "### TerrascopeBrCore (shared layers)", "### terrascope-br (plugin)",
                        "### TerrascopeRmsp (Greater São Paulo)"]
    assert "[#5](https://github.com/fernandoaugusto21/TerrascopeRmsp/pull/5)" in text


def test_only_merge_commits_of_pull_requests_count():
    messages = ["Merge pull request #22 from fernandoaugusto21/fb-cge-region-names\n\nCGE regions",
                "CGE regions: names", "Merge branch 'main' into fb-x", "Merge pull request #23 from x/y",
                "Merge pull request #22 from again"]
    assert release_name.merged_pulls(messages) == [22, 23]


ROADS = [{"name": "Road network roads-20261122-0605", "tagName": "roads-20261122-0605", "createdAt": "2026-11-22T06:05:00Z"},
         {"name": "Road network roads-20261115-0605", "tagName": "roads-20261115-0605", "createdAt": "2026-11-15T06:05:00Z"}]
WINDOWS = [{"name": "0.3 (CGE regions)", "tagName": "windows-179e900-br930998f", "createdAt": "2026-11-20T10:00:00Z"}]


def test_road_releases_do_not_change_the_windows_numbering_or_the_previous_build():
    releases = ROADS + WINDOWS
    assert release_name.next_number([r["name"] for r in releases]) == 4
    assert release_name.previous_commits(releases) == ("179e900", "930998f")
    assert release_name.previous_commits(ROADS) is None


def test_the_windows_prune_step_never_selects_a_road_release():
    """The workflow's prune keeps the newest 10 windows-* releases (its jq filter, in Python)."""
    releases = ROADS + WINDOWS + [
        {"name": f"0.{n}", "tagName": f"windows-{n:07x}-br{n:07x}", "createdAt": f"2026-10-{n:02d}T00:00:00Z"}
        for n in range(1, 13)]
    selected = sorted((r for r in releases if r["tagName"].startswith("windows-")),
                      key=lambda r: r["createdAt"], reverse=True)[10:]
    assert selected and all(r["tagName"].startswith("windows-") for r in selected)
    assert not any(r["tagName"].startswith("roads-") for r in selected)


# ---- hotfixes and notes ---------------------------------------------------------------

NAMES = ["0.8 (a)", "0.9 (b)", "Road network roads-20261122-2247"]


def _pull(number, branch, repo="fernandoaugusto21/terrascope-br", body=""):
    return {"repo": repo, "number": number, "title": f"PR {number}", "branch": branch, "body": body,
            "url": f"https://github.com/{repo}/pull/{number}"}


def test_a_build_of_hotfix_branches_only_is_the_next_patch():
    assert release_name.is_hotfix([_pull(29, "hf-0.9.1")])
    assert release_name.release_name(NAMES, ["Hotfix"], hotfix=True) == "0.9.1 (Hotfix)"
    assert release_name.release_name([*NAMES, "0.9.1 (Hotfix)"], ["Again"], hotfix=True) == "0.9.2 (Again)"


def test_any_other_pull_request_makes_the_next_minor():
    assert not release_name.is_hotfix([_pull(29, "hf-0.9.1"), _pull(30, "fb-feature")])
    assert not release_name.is_hotfix([])                     # a rebuild is not a hotfix
    assert release_name.release_name([*NAMES, "0.9.2 (Again)"], ["Feature"]) == "0.10 (Feature)"


def test_the_previous_release_is_the_highest_version_hotfixes_included():
    releases = [{"name": "0.9 (b)", "tagName": "windows-381ce16-brf53ddb1"},
                {"name": "0.9.1 (Hotfix)", "tagName": "windows-381ce16-br1234567"}]
    assert release_name.previous_commits(releases) == ("381ce16", "1234567")


def test_the_notes_list_each_pull_request_with_its_link_and_first_paragraph():
    pulls = [_pull(26, "fb-x", repo="fernandoaugusto21/Terrascope", body="Core change.\n\nDetails."),
             _pull(28, "fb-y", body="  Plugin   change\r\non two lines.\r\n\r\nMore.")]
    text = release_name.notes(pulls, "0.9", "https://example/terrascope-br.json")
    assert text.startswith("## 0.9: changes")
    core, plugin = text.index("### Terrascope (core)"), text.index("### terrascope-br (plugin)")
    assert core < plugin
    assert "- **PR 26** ([#26](https://github.com/fernandoaugusto21/Terrascope/pull/26))\n  Core change." in text
    assert "  Plugin change on two lines." in text and "More." not in text and "Details." not in text
    assert "scoop install https://example/terrascope-br.json" in text


def test_the_notes_name_the_linux_tarballs_and_omit_them_without_any():
    linux = ["terrascope-br_1.1.0-abc1234-brdef5678_linux_x86_64.tar.gz",
             "terrascope-br_1.1.0-abc1234-brdef5678_linux_arm64.tar.gz"]
    text = release_name.notes([], "0.12", "https://example/terrascope-br.json", linux)
    assert "Linux: download `" + linux[0] + "`, `" + linux[1] + "` from this release" in text
    assert "terrascope/terrascope" in text
    assert "Linux:" not in release_name.notes([], "0.12", "https://example/terrascope-br.json")


def test_the_notes_command_takes_the_linux_assets(tmp_path):
    import subprocess, sys
    pulls = tmp_path / "p.json"
    pulls.write_text("[]", encoding="utf-8")
    out = subprocess.run([sys.executable, str(SCRIPT), "notes", "--pulls", str(pulls), "--version", "0.12",
                          "--linux-asset", "a_linux_x86_64.tar.gz", "--linux-asset", "a_linux_arm64.tar.gz"],
                         capture_output=True, text=True, check=True).stdout
    assert "`a_linux_x86_64.tar.gz`, `a_linux_arm64.tar.gz`" in out


def test_the_notes_of_a_rebuild_say_so():
    assert "No pull request merged" in release_name.notes([], "0.10")


def test_the_name_command_reads_the_pulls(tmp_path):
    import json, subprocess, sys
    releases, pulls = tmp_path / "r.json", tmp_path / "p.json"
    releases.write_text(json.dumps([{"name": n, "tagName": "x"} for n in NAMES]), encoding="utf-8")
    pulls.write_text(json.dumps([_pull(29, "hf-0.9.1")]), encoding="utf-8")
    out = subprocess.run([sys.executable, str(SCRIPT), "name", "--releases", str(releases), "--pulls", str(pulls)],
                         capture_output=True, text=True, check=True).stdout.strip()
    assert out == "0.9.1 (PR 29)"
