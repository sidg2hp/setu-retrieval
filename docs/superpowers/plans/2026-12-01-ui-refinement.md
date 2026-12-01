# Setu UI refinement implementation plan

> For agentic workers: use executing-plans for inline implementation. The user's standing instruction delegates routine design/implementation decisions and system setup; this refinement stays within the approved project.

**Goal:** Make the existing research workbench readable, distinctive and easier to use, retaining its real API/evidence boundaries.
**Architecture:** Keep React, the existing API client and lazy research views. Refine the shell, search interaction and CSS; no model/database changes.
**Tech stack:** Existing React/TypeScript/Vite, local Manrope/Devanagari fonts, Playwright and axe.
**Spec:** Existing DESIGN.md plus this scoped visual specification.

## Visual specification

Refine the current identity rather than create a separate marketing site or a dark data console. Deep forest navigation (#123d35), off-white workspace (#f5f8f5), white source surfaces (#ffffff), strong teal action (#08735b), readable muted ink (#52675e) and amber warnings (#855b20). Manrope remains the Latin family; Noto Sans Devanagari handles Hindi. Body/control text rises to 14–16 px; supporting text generally stays at least 12 px. Distinctive feature: clear native/Romanised type composition and a prominent search surface.

The current tiny labels and low-density empty state are replaced with useful example questions and stronger hierarchy. Avoid decorative statistics or repeated generic cards. Source text is primary; detailed execution identifiers move into an accessible disclosure. Evaluation keeps actual figures and uncertainty, with clearer table structure and storage bars.

## Review focus

- Mobile controls fit without page overflow and retain comfortable targets.
- Colour contrast passes across all views, including result text and table intervals.
- Switching views preserves a draft search and resets scroll position.
- Busy search cannot silently change its input; clear action is explicit.
- All displayed metrics/limitations remain real and correctly labelled.

## Tasks

1. Add failing browser regressions for clear/draft persistence, pending-input behavior, and navigation scroll reset. Keep the existing real search/corpus-binding and accessibility checks.
2. Refine App shell/navigation with reusable SVG icons. Keep search mounted across view changes; scroll/focus main content on navigation.
3. Refine SearchLab: clear control, busy state, useful starting questions, selected examples, more readable results and source details disclosure.
4. Replace compressed CSS with a structured token/layout/component stylesheet and coherent mobile breakpoints. Improve Evaluation table/section structure and actual-value storage formatting.
5. Run TypeScript/build, browser/axe checks; inspect new desktop/mobile/search/evaluation screenshots. Correct observed issues. Get a fresh scoped review for the UI change and address material findings.
6. Update screenshots and walkthrough, rebuild the CPU app, publish the verified UI update and check GitHub CI. Preserve historical model/research artifacts and release tags.
