# Releases

How a change reaches a release of terrascope-br, and the rule that protects `main`.

## Four packages, one build

A release is one build of four packages, made together by `.github/workflows/build-windows.yml` here:

| Package | Repository | Distribution / module | Gives |
|---|---|---|---|
| Terrascope (core) | `fernandoaugusto21/Terrascope` | `terrascope` | the app |
| TerrascopeBrCore | `fernandoaugusto21/TerrascopeBrCore` | `terrascope-br-core` / `terrascope_br_core` | the shared layers (`br_global_rain`, `br_global_temp`, `br_ufs`, `br_municipios`, `br_inmet_alerts`) and the `br` weather provider; no tab |
| terrascope-br (this repository) | `fernandoaugusto21/terrascope-br` | `terrascope-br` / `terrascope_br` | the BRASIL tab, `br_fires`, `br_quakes` |
| TerrascopeRmsp | `fernandoaugusto21/TerrascopeRmsp` | `terrascope-rmsp` / `terrascope_rmsp` | the GRANDE SP tab, `br_viario`, `br_radar`, `br_inundation_cge` (`br_gauges` is inactive and not registered), the `rmsp` weather provider |

The workflow's `names` job resolves the commit of each package: this repository's own commit, and for the three others
the commit a dispatch sent, the ref given by hand (Actions, "Windows build": `core_ref`, `brcore_ref`, `rmsp_ref`) or
their `main`. The build installs them in dependency order (`packaging/windows/install_bundle.sh`: core, TerrascopeBrCore,
TerrascopeRmsp, then this repository), runs each package's own check (`python -m terrascope_br_core`,
`python -m terrascope_br`, `python -m terrascope_rmsp`), builds the PyInstaller `--onedir` folder with the metadata of
all four (`build_bundle.sh`), and checks the executable (`check_bundle.sh`: both tabs and every layer with the package
that registers it, and no `br_gauges`). Windows and Linux use the same three scripts.

**Tag.** `windows-<core>-br<terrascope-br>-c<TerrascopeBrCore>-r<TerrascopeRmsp>`, 7 characters per commit
(`release_name.py tag`). A commit that moves in any of the four makes a new tag, so the build runs again; when the tag
is already published, the build is skipped. Releases made before the split have `windows-<core>-br<terrascope-br>`:
the numbering, the prune (newest ten `windows-*` releases) and the wiki page still read them. The release notes list the
pull requests merged since the previous release in each of the four repositories; a package the previous tag does not
name (its first release) lists every pull request merged into its `main`.

**Latest.** Only a build of the `main` of all three other packages is marked latest; any other is a pre-release.

**Signals.** Each other package tells this repository that its `main` moved, with a `repository_dispatch`:

| From | Event type | Payload | Workflow there | Secret there |
|---|---|---|---|---|
| Terrascope (core) | `core-main` | `client_payload.core` | `notify-plugin.yml` | `PLUGIN_DISPATCH_TOKEN` |
| TerrascopeBrCore | `brcore-main` | `client_payload.brcore` | `notify-bundle.yml` | `BUNDLE_DISPATCH_TOKEN` |
| TerrascopeRmsp | `rmsp-main` | `client_payload.rmsp` | `notify-bundle.yml` | `BUNDLE_DISPATCH_TOKEN` |

Each secret is a fine-grained token with "Contents: read and write" on this repository. `notify-bundle.yml` is kept in
`packaging/notify/` here and copied as is to the two repositories (it finds its package from the repository name).
Without a secret the workflow does nothing, and the daily schedule (06:17 UTC) builds when any `main` has moved.

## The rule: no merge before the checks

`main` is protected. A pull request can be merged only when its checks have run and passed:

- `build`: the Windows build check (`.github/workflows/build-windows.yml`, job "build"; keep this id, the rule names
  it);
- `build-linux (x86_64)` and `build-linux (arm64)`: the Linux build checks (same workflow), to be added to the
  protection rule once they have run on a pull request;
- `test (ubuntu-latest)` and `test (windows-latest)`: the tests (`.github/workflows/ci.yml`).

`names` runs first and is not required on its own (the builds need it). `publish` is skipped on pull requests and is not
required. TerrascopeBrCore and TerrascopeRmsp protect their own `main` with their own tests; a change there reaches a
release through the signal above, and this repository's build checks the four together.

Never merge a pull request on "no checks reported". That message means the runs have not been created yet, not that
they passed. Wait for the checks to exist, then for them to pass, then merge. Protection also refuses the merge while a
required check is missing, but the wait is what keeps a script from trying.

The owner can still merge in an emergency, because admins are not held to the rule. Such a merge should say why in the
pull request.

## How a change reaches a release

1. Cut a branch from `main`: `hf-<version>` for a hotfix (for example `hf-0.9.3`), or `fb-<topic>` for a feature. The
   branch name matters for the release name.
2. Open a pull request into `main`. Its first paragraph is the changelog line of the release: write it in plain words,
   because the release notes repeat it.
3. The checks above run on the pull request. They must pass before the merge.
4. Merge with a merge commit (`Merge pull request #n`). Squash and rebase are not used here.
5. The merge starts the Windows build on `main`: a standalone `terrascope.exe` (PyInstaller `--onedir`) with its Scoop
   manifest, and the Linux `--onedir` builds for x86_64 and arm64 as `tar.gz` files, published together as one GitHub
   release (a `names` job names it; `publish` waits for every build). The release is named `0.<N> (<pull request titles>)`. When every pull
   request in the build comes from an `hf-*` branch, the release is the next patch instead, `0.<N>.<M>`. The notes list
   each pull request with its first paragraph and its link.
6. Scoop users get the newest build with `releases/latest/download/terrascope-br.json`; Linux users download the
   `tar.gz` of their machine from the release. Only a build of the `main` of the core, TerrascopeBrCore and
   TerrascopeRmsp is marked latest.

The weekly road file (`.github/workflows/build-roads.yml`) also runs on pushes to `main` that change its inputs. It
publishes its own `roads-<time>` release and is not an app release.

## The wiki's Changelog page

The [wiki's Changelog page](https://github.com/fernandoaugusto21/terrascope-br/wiki/Changelog) is regenerated after each Windows release: the last step of the `publish` job in `build-windows.yml` runs `packaging/windows/wiki_changelog.py` on the windows-* releases (their names and notes), and commits the page to the wiki when it changed. The page keeps a version's section after the workflow prunes that build, because it reads the page already in the wiki (`--previous`). A failure of that step is a warning on the run and does not fail the release. To regenerate it by hand, make a `releases.json` with a `{name, tagName, publishedAt, body}` object per windows-* release (`gh release list --json name,tagName,publishedAt`, then `gh release view <tag> --json body` for each body), then run `python packaging/windows/wiki_changelog.py --releases releases.json --previous Changelog.md --out DIR` from a clone of the wiki (`https://github.com/fernandoaugusto21/terrascope-br.wiki.git`) and copy `DIR/Changelog.md` over its `Changelog.md`, commit and push.

## Merge procedure (for scripts and agents)

Run from a checkout with `gh` logged in to an account that can merge. Replace `31` with the pull request number:

    PR=31
    count=0
    while [ "${count:-0}" -eq 0 ]; do                  # 1. wait until the checks exist
      sleep 10
      count=$(gh pr checks "$PR" --json name --jq 'length' 2>/dev/null)
    done
    gh pr checks "$PR" --watch                         # 2. wait until they finish; non-zero exit if one fails
    gh pr merge "$PR" --merge                          # 3. merge, only after every check passed

Do not merge on the output of the first `gh pr checks` call alone, and do not treat "no checks reported" as a pass.
