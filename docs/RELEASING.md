# Release process

UPAW uses semantic versions and Git tags of the form `vMAJOR.MINOR.PATCH`.
Existing v4.0.0, v4.1.0, and v4.2.0 history is preserved in `CHANGELOG.md`;
the source bundle did not contain Git history, so no earlier commits or tags
are reconstructed.

## Maintainer checklist

1. Choose the version from the actual compatibility and behavior changes.
2. Update version metadata in the Python package, root skill, portable docs,
   component skills, catalog, Gemini extension manifest, plugin manifests, and
   changelog.
3. Add release notes under `docs/releases/` and update user-facing docs,
   including the version-pinned install commands in `site/index.html`.
4. Run unit tests, routing/evaluation fixtures, validator, and platform CI.
5. Build with `--refresh-manifest`; review every path added or removed from the
   inventory and inspect `MANIFEST.json`.
6. Rebuild without refreshing and confirm generated resources are clean.
7. Build wheel, source archive, full source ZIP, single-skill ZIP, and the
   root-layout skills-only Agent Plugin ZIP. Inspect each archive, its license
   metadata and its SHA-256 values.
8. Push the reviewed commit and tag. The tag workflow creates a **draft** release
   with `SHA256SUMS`; review its assets and notes before publishing.
9. Verify the published release, install examples, and CI on the remote repo.
   For Gemini CLI releases, confirm the repository has the
   `gemini-cli-extension` topic and matching root manifest; the Gallery crawler may need
   24–48 hours or longer to index a new tagged repository.

The release workflow does not publish to PyPI or a skills marketplace. Do not
describe a registry listing until a separate submission is accepted and live.
