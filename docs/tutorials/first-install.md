# First install

Source of truth: [INSTALL.md](../install.md). Reproducible recording: [install-doctor-demo.tape](../assets/install-doctor-demo.tape).

Run the default user-level one-liner from your project root (or `--scope project` for shared team hooks). The installer pins the commit it used. Then run `doctor` to confirm the overlay, host configs, and persistent context stores are healthy.

```mermaid
flowchart LR
    accTitle: Install architecture
    accDescr: The source tree installs an overlay, and hosts read that overlay.
    Source[Source tree] --> Overlay[Overlay and user layer]
    Overlay --> Hosts[8 Host adapters]
    Overlay --> Context[MemPalace, Graphify, Domain Vault]
```

You should see a receipt, configured host hooks, and **zero usage telemetry**. ChaosEngine sends no usage data.

## Next steps

- [Settings reference](../reference/settings.md)
- [Choose a workflow](../how-to/choose-a-workflow.md)
- [Delivery loop](../explanation/delivery-loop.md)
