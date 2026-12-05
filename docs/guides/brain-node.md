# Brain node

One node serves many project clients. Each user machine has one fact bank. Project directories are clients of that bank. They do not each keep a bank.

Hits are labelled with `scope` and `project`. A `user` fact is visible to every project on the node. A retrieve with scope `project` returns only facts saved for that project, so a fact saved for project A is not returned to project B.

When `~/.config/chaos-engine/brain.json` is absent, `brain status` prints `off` and does not open a socket. Each project then keeps its own stores.

Graphify stays a per-repository graph. An edge written for one repository is invisible from another. A shared fact is not a Graphify edge.

Issue 536 and `docs/decisions/brain-vendors.md` record that Hindsight, Obsidian, Hermes, Muse, and Tailscale are not required dependencies.
