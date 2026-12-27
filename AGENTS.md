# CleavOS repository guidance

See [CLAUDE.md](CLAUDE.md) for the build structure and local validation commands.

## Keep the image diagram current

When changing the Bazzite base, build order, packages, copied files or their destinations, repositories, services, or post-boot setup, compare the change with [the CleavOS image diagram](docs/cleavos-image-architecture.html). If anything it shows changes, update the diagram in the same change. Keep the left-hand build order and the matching script details on the right in sync with the Containerfile and numbered scripts.

Do not change the diagram for internal refactors or version bumps that leave its claims accurate. For image-related PRs without a diagram change, use the review checkbox in the PR description if CI requests it. The PR check automatically skips the known Proton Pass, Moonshine, and System Bridge Renovate version pins when nothing else relevant changes. It checks for a diagram edit or review acknowledgment, not whether the diagram is correct.
