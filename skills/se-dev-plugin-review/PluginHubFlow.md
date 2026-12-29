# Pulsar Hub and Magnetar Hub Flow

Use this shared flow only for PRs in `CometWorks/se1-pulsar-hub` or `CometWorks/magnetar-hub`.

## Deterministic preparation

Run:

```bash
python3 scripts/prepare_plugin_review.py <PR-URL>
```

Use `--output <directory>` only when the default `~/.se-dev/reviews/<hub>-pr-<number>` location is unsuitable. The script:

1. Validates the PR belongs to one of these two exact hubs.
2. Fetches PR base/head SHAs and changed `Plugins/*.xml` files through GitHub.
3. Parses complete base/head XML manifests and checks the `xsi:type`: `GitHubPlugin`, or `ModPlugin` beneath `Plugins/Mods/` with a numeric Workshop `<Id>`. A `ModPlugin` gets `review_type: workshop_mod` with its `workshop_id`, `hidden` and `dependencies`, and no source checkout; the remaining steps apply to `GitHubPlugin` manifests only.
4. Reads the target repository from `<RepoId>`, or from `<Id>` when `<RepoId>` is missing and `<Id>` has `Owner/Repo` form (legacy Pulsar Hub manifests), and the authoritative old/new `<Commit>` pins.
5. Resolves pins to full target-repository SHAs.
6. Checks out the exact new source SHA.
7. Selects the audit gate from the manifest change in the hub PR. A first registration or a changed target repository (`<RepoId>`, or the `<Id>` fallback) writes `source-tree.txt` for the complete tracked repository at `new_source_sha`; only a real `<Commit>` bump writes `source.diff` from the direct `old-source-SHA..new-source-SHA` comparison.
8. Records package, build, binary, native-file, submodule, and static MSBuild-reference inventory in `review.json`.

Read the generated root and per-plugin `review.json` files before reviewing. Do not substitute the target repository's default branch or hub PR SHAs for manifest pins.
Require `source.audit_scope` to match `review_type`: `full_repository_tree` for `new_registration`, `direct_commit_diff` for `version_bump`. Stop if it does not. Never synthesize a new-registration diff against the target's parent, empty tree, default branch, or latest commit.
Treat `msbuild_references` as an audit index, not proof of the evaluated build graph: imports, conditions, SDK defaults, and generated files can add or remove references.

## Registry checks

Run the validator from the hub PR head, then inspect the manifest yourself. Verify its location and plugin type (including `Plugins/Mods` and `ModPlugin` where applicable), required identity fields, current `Id`/`RepoId` convention, commit syntax, source selection, dependencies, alternate versions, runtime/platform restrictions, and hidden/dependency-only behavior against the hub's current schema. Do not hard-code a historical identity convention when the checked-out validator/schema says otherwise.

A `ModPlugin` names a Steam Workshop item, not a GitHub revision, so there is nothing to pin, compile or diff. Review it with the `workshop_mod` checks in [ReviewPaths.md](ReviewPaths.md).

Trace loader semantics, not just XML presence:

- Omitted `SourceDirectories` means the whole repository is selected for compilation; when present, ensure required source is included and tests, samples, and tooling are excluded.
- `NuGetReferences` are restored for loader compilation; project-file package/reference declarations are not a substitute.
- `AssetFolder` is handed to the plugin asset-loading callback; audit that asset closure and path.
- Resolve `DependencyIds`, `AlternateVersions`, `Hidden`, `Runtimes`, and `Platforms` far enough to establish what is installed and loaded together. Check every `Runtimes` and `Platforms` restriction against the code, as [Platform and runtime restrictions](ReviewPolicy.md#platform-and-runtime-restrictions) says.

The hub manifest is authoritative. Do not report a target repository's backup manifest `<Commit>` as stale. If a backup manifest exists, ignore its commit value but compare other loader-relevant fields such as source directories, NuGet references, assets, and dependencies for meaningful drift.

Then follow [ReviewPaths.md](ReviewPaths.md) and [ReviewPolicy.md](ReviewPolicy.md).
