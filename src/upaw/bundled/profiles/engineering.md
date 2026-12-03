# Engineering profile — detailed operation
**Inputs:** user specification, bounded source paths, environmental constraints, known version. **Outputs:** scoped changes, test artifacts, change log, known issues, deployment decision where applicable.

1. Inspect target workspace and existing changes before mutation; do not assume it is a repository.
2. Create criteria for behavior, security and failure handling; distinguish local unit checks from integrated or deployed outcomes.
3. Isolate parallel changes, inspect diffs and protect unrelated modifications.
4. Run actual checks, attach logs and reports as artifacts. A JSON `passed=true` may describe a test report but cannot independently prove those tests ran.
5. Require appropriate independent review and explicitly authorize any deploy, commit, publication or data migration.
6. Save a checkpoint after verification and before handoff. State unverified scenarios and scope restrictions.
