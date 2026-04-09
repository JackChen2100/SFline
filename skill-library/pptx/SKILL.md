---
name: pptx
description: Create, review, edit, rebuild, and present PowerPoint decks (`.pptx`, `.ppt`) by combining story structure, slide design, accessibility, and delivery practice. Use when Codex needs to plan a presentation narrative, audit slide quality, revise an existing deck, generate editable slides, fix layouts, improve charts or diagrams, prepare speaker notes, or help rehearse delivery.
---

# PPTX

## Overview

Use this skill for general PowerPoint work, not just slide generation. Cover the full workflow: clarify the decision and audience, shape the story, improve slide design, preserve editability, and verify the deck is usable in presentation mode.

## Workflow Decision Tree

- If the user needs an outline, storyline, or slide review, start with narrative structure before touching layout.
- If the user provides an existing `.pptx` or `.ppt`, inspect aspect ratio, theme, slide master usage, fonts, notes, charts, and dense slides before editing.
- If the user needs a newly generated editable deck and code-driven output is appropriate, prefer JavaScript plus PptxGenJS rather than `python-pptx`.
- If the user needs visual polish only, simplify the message first, then clean alignment, spacing, and repetition.
- If the user is preparing to present, improve speaker notes, rehearsal flow, and presentation controls rather than over-animating slides.

## Core Workflow

### 1. Clarify The Job

Determine:
- audience
- decision or takeaway
- presentation length
- delivery mode: live talk, async review, sales pitch, defense, status update, or training
- whether the output must remain editable in PowerPoint

Do not redesign slides before the communication goal is clear.

### 2. Build The Story

Structure the narrative with SCQA:
- Situation: establish context
- Complication: define the tension, change, or problem
- Question: state the decision or core issue
- Answer: give the recommendation or conclusion

Apply the Pyramid Principle:
- lead with the conclusion
- group supporting points into logical buckets
- order the argument so the audience can follow it quickly
- make slide titles carry the takeaway, not just the topic

Prefer one core message per slide. Split overloaded slides instead of shrinking text to make them fit.

### 3. Design The Slides

Use CRAP principles on every dense or messy slide.

| Principle | What to do in practice |
| :--- | :--- |
| Contrast | Emphasize key numbers, headlines, and calls to action with size, weight, and color contrast. |
| Repetition | Reuse the same font logic, title pattern, grid, spacing, and chart styling across the deck. |
| Alignment | Snap objects to a deliberate grid; do not position by eye. |
| Proximity | Keep related text, labels, and visuals together so the relationship is obvious. |

Working rules:
- prefer short declarative headlines over generic titles
- use whitespace to separate ideas
- keep visual hierarchy obvious within three seconds of viewing a slide
- do not rely on color alone to encode meaning
- use animation only when it clarifies sequence, comparison, or focus

### 4. Use PowerPoint Features Deliberately

Use native PowerPoint features when they improve editability and maintenance:
- use slide masters and layouts for repeated structure
- keep simple charts native and editable instead of flattening them to images
- use the Selection Pane (`Alt + F10`) to rename, hide, reorder, and group overlapping objects
- use Morph by duplicating a slide, moving shared objects, and applying `Morph` to the second slide
- remember that Morph works on shared objects across slides, but charts do not morph reliably as charts
- use Merge Shapes for simple custom icons and diagram pieces instead of drawing everything manually

If the task is code-generated slide creation:
- prefer PptxGenJS for deck generation
- keep both the source `.js` and the generated `.pptx`
- preserve editable text, tables, and charts where practical

### 5. Accessibility And Delivery

Before delivery:
- run PowerPoint Accessibility Checker when available
- verify reading order for complex slides
- add or review alt text for meaningful non-text objects
- ensure the deck still works if printed or viewed without narration

For presenting:
- use Presenter View to keep current slide, next slide, and speaker notes visible to the presenter
- use Speaker Coach when rehearsal quality matters
- use `B` during slide show to black out the audience screen and return focus to the speaker

### 6. Final Review

Check these before finishing:
- every slide title communicates a takeaway
- fonts, colors, and spacing are consistent
- no text boxes overflow or collide
- charts match the stated data and units
- speaker notes match the final slide content
- transitions and animations are intentional rather than decorative

## Common Fix Patterns

- Too much text: split the slide, convert prose into grouped bullets, or move detail into notes.
- Weak title: rewrite the title as a conclusion or recommendation.
- Busy layout: align to a grid, remove low-value shapes, and reduce style variety.
- Hard-to-edit slide: replace rasterized text or screenshots with native text and shapes when feasible.
- Confusing build sequence: use simple appear animations or a Morph pair instead of many independent effects.

## Boundaries

- Do not use heavy animation as a substitute for weak story logic.
- Do not sacrifice editability unless the user explicitly wants a flattened visual artifact.
- Do not rebuild the entire deck if a targeted structure or layout fix will solve the problem.
