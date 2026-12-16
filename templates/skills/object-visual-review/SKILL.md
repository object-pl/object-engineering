---
name: object-visual-review
description: Judges the visual quality of a product page or an application view on phone and desktop, when the reader has trouble telling what an image shows, reading the text or finding the next action. Changes one cause at a time and compares frames with identical data.
---

# Visual review

1. **Reader and task.** Name the reader, the one task the view serves and the first element the reader should notice. Look up the UI kits the project already uses, with their versions and examples, in the design system and in the code. Write down the concrete gap before adding a component.
2. **One direction.** Choose one visual direction. Keep the existing tokens, type scale and interaction states. Change one cause of the problem at a time. Put two frames side by side with identical data and identical dimensions.
3. **The image first.** Look at the image at the real size of the screen before reading any measurement. Check what it shows, whether it explains the function, whether the important part sits inside the frame, and whether small labels can be read. Reject an image that is blurred, an element unrelated to the content, and a caption that contradicts the state shown.
4. **Sizes and modes.** Check 390 and 1440 px wide, browser zoom, long labels, keyboard focus, touch, reduced motion and every theme the product offers. For a comment pinned to an image, convert its position to page coordinates (for a pin at x % of an image captured at device pixel ratio r, the CSS position is x / 100 × image width / r) and compare it with the bounding box of the element it refers to.
5. **Measure.** Measure clipping, overlapping elements, unintended empty areas and the size of the details that matter. Record the observation, the hypothesis and the result for each. The absence of overflow does not prove that a view is readable. Mark a comprehension test with a person as done only after a real person took it.
6. **Hand over.** Give the reviewer the frames and the origin of every image (generated, licensed, own photograph). After an independent review, send to [object-ui-review](https://github.com/object-pl/object-engineering/blob/main/templates/skills/object-ui-review/SKILL.md) only the views that need a decision. Views with identical content keep the decisions they already have.

Frames are captured with the project's Playwright setup, or with the capture script of object-ui-review, which fixes viewport, colour scheme and reduced motion, so that two frames differ only in the change under review.

## Provenance

Source: object-rsi, `.agents/skills/object-visual-review/SKILL.md`, commit 09605c2. Version 1. The procedure against drift is in [the skills index](https://github.com/object-pl/object-engineering/blob/main/templates/skills/README.md).
