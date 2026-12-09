# Accessibility (WCAG 2.2 AA) Testing

Combine automated AST/DOM scanning with keyboard and focus verification.

## Automated Scan (axe-core / Playwright)
- Run `AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"]).analyze()` on key routes and dialogs.
- Assert zero `critical` and `serious` violations; track legacy waivers with expiration dates rather than disabling rules globally.
- Test both light/dark themes and `320px`–`1440px` viewports for reflow (`1.4.10`) and text spacing (`1.4.12`).

## Manual & Scriptable Keyboard Flows
- Tab order matches visual reading flow; no keyboard traps (`2.1.2`).
- Modals trap focus while open, restore focus to trigger on `Escape` close.
- Interactive elements have visible `:focus-visible` outlines (`2.4.7`, `2.4.11` focus not obscured).
- Accessible names/roles exist for every control (`button`, `link`, form inputs with `<label>`/`aria-label`).
- Color contrast >= `4.5:1` normal text, `3:1` large text and UI components (`1.4.3`, `1.4.11`).
