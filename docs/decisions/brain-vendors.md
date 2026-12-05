# Brain vendor decision

Issue 536. Hindsight, Obsidian Sync, Hermes, Muse, and Tailscale are not required ChaosEngine dependencies.

Architecture lessons for the central node, documented in docs/guides/brain-node.md:

- one node
- one bank
- recall-first
- private listener only
- short facts plus deep docs

Issue 535 owns the node. This note does not add a package.
