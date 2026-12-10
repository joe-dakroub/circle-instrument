# Circle Instrument: First Prototype Plan

Dec 9, 2026 · @Joe Dakroub · Updated Dec 10, 2026 for the Android panel

## Goal

The first prototype answers one question: does a nested cycle of circles feel like an instrument you can play and edit by touch, while being fully usable by keyboard, screen reader and trackpad from day one?

It is a single HTML page with no build step and no dependencies. Every feature ships with its accessible path in the same milestone, never as a later pass.

**In scope**

- One root cycle, up to 3 levels of nesting, up to about 40 circles.
- A playhead sweeping each container; a child sounds when the sweep passes its angle.
- Strike, add, remove, resize and move circles.
- Struck-membrane voices built with Web Audio.
- Two colour modes, Activity and Voice, both checked with APCA on the black stage, at normal and increased contrast.
- Runs on three devices:
  - KTC MegPad: 25" touchscreen running Android, Chrome for Android, TalkBack.
  - MacBook Pro: trackpad and keyboard, Safari and Chrome, VoiceOver.
  - iPhone: touch, Safari, VoiceOver.

**Out of scope for now**

- The file-viewer mapping, saving and sharing, recorded samples, multiple players, WebGL.

**Pass or fail**

- Touch-to-sound latency under 20 ms on the MegPad. This is a target. Step 0 measures whether Chrome for Android on the panel can reach it.
- Every action reachable with touch, pointer, keyboard alone, VoiceOver alone and TalkBack alone.
- All text and essential marks meet the APCA targets in the colour section.

## Platforms and input

Every device feeds one set of intents (strike, focus, add, remove, move, resize, zoom, pan, play). Input handlers translate raw events into intents; nothing else in the app knows which device was used.

| Intent | MegPad touch | MacBook Pro trackpad | Keyboard | iPhone touch | VoiceOver / TalkBack |
| --- | --- | --- | --- | --- | --- |
| Strike | Tap circle | Click | Enter or Space on focused circle | Tap | Double-tap focused circle |
| Focus | Tap selects in Edit mode | Click in Edit mode | Down/Up around the ring, Right into children, Left to parent (APG tree keys) | Tap in Edit mode | Swipe through circles |
| Add | Tap empty space in a container (Edit) | Click empty space (Edit) | A adds a child to the focused circle | Tap empty space (Edit) | Add button in the circle's toolbar |
| Remove | Flick out, or Remove button | Remove button or Delete | Delete or Backspace | Flick out, or Remove button | Remove button |
| Move | Long-press, drag, drop | Drag, or select then click target | M, arrows to target, Enter | Long-press, drag, drop | Move to... menu |
| Resize (pitch) | Pitch stepper, or two-finger pinch on circle | Stepper | + and - | Stepper | Pitch slider in the toolbar (VoiceOver: swipe up or down; TalkBack: volume keys) |
| Zoom | Pinch outside the framed circle (one level in or out); tap outside it to zoom out one level | Trackpad pinch, one level at a time | Camera follows focus; Escape zooms out to the whole instrument | Pinch or tap, as on the MegPad | Follows focus; Show all button |
| Pan | Not needed: the view always shows one whole cycle | Not needed; two-finger scroll stays with the page | Camera follows focus | Not needed | Follows focus |
| Play / stop | Transport button | Button | P | Button | Button |

**Rules that keep this honest**

- Every multi-finger or path gesture (pinch, flick, drag) has a single-tap alternative, as [WCAG 2.5.1 Pointer Gestures](https://www.w3.org/WAI/WCAG22/Understanding/pointer-gestures) and [2.5.7 Dragging Movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements) require.
- Play and Edit are an explicit mode toggle. On the MegPad, holding the mode button with one hand gives momentary Edit, so the other hand can add and remove without switching modes.
- Taps resolve to the deepest circle whose on-screen size is at least 24 by 24 CSS px ([WCAG 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum)), raised to 44 px when `(pointer: coarse)` matches.
- A circle is a `treeitem`, and a treeitem cannot be adjustable. Screen readers swipe up and down only on `role="slider"`, so the screen-reader path for pitch is the slider in the toolbar.
- Single-key shortcuts (A, M, P, + and -) work only while focus is in the instrument tree, as [WCAG 2.1.4 Character Key Shortcuts](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts) allows. A global P would also collide with screen-reader quick-navigation keys.

**Platform notes**

- Pointer Events for all pointer input, with `setPointerCapture` for drags and a map of active pointers for pinch, per MDN's [pinch zoom guide](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events/Pinch_zoom_gestures).
- `touch-action: none` on the instrument surface only. The page never disables browser zoom (no `user-scalable=no`), so low-vision users can still magnify everything outside the surface.
- Trackpad pinch arrives as a `wheel` event with `ctrlKey` set in Chrome, Firefox and Safari 15+ ([caniuse](https://caniuse.com/mdn-api_wheelevent_pinch_to_zoom_support)); Safari's `gesturestart`/`gesturechange` is a fallback only.
- The first sound needs a click, a key press or a touch end. A touch `pointerdown` does not give [user activation](https://html.spec.whatwg.org/multipage/interaction.html#activation-triggering-input-event), so it cannot unlock the `AudioContext`. The page shows a "Start sound" button; after that, strikes on `pointerdown` play at once.
- iPhone: Web Audio is muted by the silent switch unless the page sets `navigator.audioSession.type = 'playback'` ([MDN](https://developer.mozilla.org/docs/Web/API/AudioSession/type)). It is a no-op elsewhere, so set it with feature detection.
- MegPad (Android):
  - Read `navigator.maxTouchPoints` at startup and log it, so we know how many simultaneous strikes the panel really supports.
  - Chrome for Android has no forced-colours mode. Android's "Remove animations" setting maps to `prefers-reduced-motion`. Check whether Chrome maps Android's contrast setting to `prefers-contrast`; if not, test the high-Lc tokens with DevTools emulation.
  - Use the panel's built-in speaker or a wired speaker. Bluetooth audio adds 100 ms or more.
  - For kiosk use: install as a web app with `display: fullscreen` or use Android screen pinning, and hold a [Screen Wake Lock](https://developer.mozilla.org/en-US/docs/Web/API/Screen_Wake_Lock_API) while the instrument is open so the panel does not sleep. Both need a secure context: see the kiosk notes in step 9.

## Architecture

Circles are real DOM elements, not canvas pixels. At about 40 circles the DOM is fast enough, and it gives focus, hit testing, the accessibility tree, forced colours and zoom for free. No canvas was needed: step 8 draws the strike glow as a CSS layer on each circle, and step 6 draws each playhead as a line element in its cycle's shadow root, turned by a compositor animation.

This follows the fallback in Modern Web Guidance's [Expose canvas content to browser features](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/expose-canvas-content-to-browser-features): HTML-in-Canvas is volatile and ships in one engine, so interactive content goes in HTML layered over the canvas.

**Layout: rings, not packing.** A child's angle on its parent's ring is its position in time, so children sit at equal angles on a ring inside the parent. Adding or removing a child re-spaces its siblings with an animated transition; nothing outside that parent moves. Child size sets pitch. Circle packing comes back later for the file-viewer mapping.

**The score is HTML.** The starting state is declarative markup that the page upgrades:

```html
<circle-instrument label="Sketch 1" tempo="72">
  <circle-cycle voice="gong" ratio="1/1" beats="4">
    <circle-note voice="bell" ratio="3/2"></circle-note>
    <circle-note voice="bell" ratio="2/1"></circle-note>
    <circle-cycle voice="drum" ratio="4/3" beats="3">
      <circle-note voice="drum" ratio="5/4"></circle-note>
    </circle-cycle>
  </circle-cycle>
</circle-instrument>
```

Editing the instrument edits this markup, so `outerHTML` is always a valid save file, ready for later.

**Custom elements**

| Element | Role (via ElementInternals) | Responsibility |
| --- | --- | --- |
| `circle-instrument` | `tree`, labelled | Owns the camera, input adapters, intent dispatch, layout, roving focus, the effects canvas and the live region |
| `circle-cycle` | `treeitem` with `aria-expanded`; children in a shadow `role="group"` slot | A loop of `beats` length with its own period; places children on its ring |
| `circle-note` | `treeitem` | One strike target: voice, ratio, accessible name such as "Bell, 3 to 2, step 2 of 3" |

Roles and states are set through `ElementInternals` ([Baseline widely available since March 2023](https://developer.mozilla.org/docs/Web/API/ElementInternals)) rather than host attributes, as the [Accessible Web Components](https://developer.chrome.com/docs/modern-web-guidance/guides/html/accessible-web-components) guide recommends.

**Open question:** what does a collapsed cycle look like? `aria-expanded="false"` removes the children from tree navigation. Proposal: collapsing affects navigation only. The children stay on screen and keep sounding, and the camera zooms out to show the whole cycle.

**Plain HTML, no custom element needed**

- Transport, mode toggle (`aria-pressed`), colour mode (radio group), volume (`input type=range`): native controls in a Controls panel: a popover opened by a round button in the bottom-right corner.
- Context toolbar for the focused circle (Add, Remove, Pitch slider, Voice, Move): `role="toolbar"` in a `popover`, anchored with CSS anchor positioning and a `getBoundingClientRect` fallback per [Implement natural interactions](https://developer.chrome.com/docs/modern-web-guidance/guides/user-experience/natural-interactions).
- Settings and help: a native `dialog`.

**Modules inside the one page:** input adapters, intents, model (the element tree), layout, camera, audio scheduler, voices, announcer, theme. One `<script type="module">`, one `<style>`, no build, no dependencies.

**Data flow: 4 input types, 1 model, 4 outputs**

```
touch ─────────┐                        ┌─> DOM layout (circles, focus)
trackpad ──────┤                        ├─> effects canvas (playheads, glow)
keyboard ──────┼─> intents ─> model ────┼─> audio (scheduler, voices, mix)
screen reader ─┘                        └─> live region (announcements)
```

Input adapters only emit intents, so a new device means a new adapter and nothing else. The audio clock also drives the playheads on the effects canvas, keeping picture and sound in step.

**Guidance workflow:** use Modern Web Guidance. Each build step names the guides to consult before writing code. Volatile features stay off unless we opt in explicitly.

## Accessibility

Accessibility is a build gate, not a phase. A feature is done only when it works with keyboard alone, a screen reader alone, a single pointer, reduced motion and increased contrast.

| Area | Requirement | How |
| --- | --- | --- |
| Structure | Screen readers convey nesting and position | [APG Tree View](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/): `tree`/`treeitem`, `aria-level`, `aria-setsize`, `aria-posinset`, `aria-expanded`; one Tab stop with roving tabindex (WCAG 1.3.1, 2.1.1, 4.1.2) |
| Names | Each circle says what it is and where | "Bell, perfect fifth, step 2 of 3, in Gong cycle"; ratios spoken as interval names |
| Gestures | No action needs pinch, flick or drag | Toolbar buttons and tap-to-move (2.5.1, 2.5.7) |
| Shortcuts | Single keys never fire by surprise | Letter and symbol shortcuts work only while focus is in the tree (2.1.4) |
| Targets | Easy to hit | 24 px minimum, 44 px on coarse pointers (2.5.8); circles too small at the current zoom resolve to their parent |
| Focus | Always visible, never hidden | `:focus-visible` ring in `CanvasText`, APCA-checked; the context toolbar never covers the focused circle (2.4.7, 2.4.11) |
| Status | Changes are announced, music is not | Polite live region for add, remove, mode and tempo changes; strike announcements off by default, opt-in in Settings (4.1.3) |
| Motion | Moving content can be stopped | Playheads move only after Play; Stop is always on screen (2.2.2) |
| Reduced motion | No sweeping or flying | With `prefers-reduced-motion`, the sweep becomes a stepped highlight, the camera cuts instead of flying, physics settling is off (2.3.3) |
| Flashing | Strikes never become a strobe | Strike glow fades, with a capped lightness change, at most 3 flashes per second per region, no saturated red (2.3.1) |
| Audio | Sound never surprises | Nothing plays before a user gesture; volume and Stop on screen; a master limiter (1.4.2) |
| Colour | Never the only cue | Each voice also has a shape mark (ring, dot, notch) and a letter in its name (1.4.1) |
| Text and zoom | Scales with the user | `rem` sizing that follows OS text scale (`<meta name="text-scale" content="scale">`), reflow down to 320 CSS px, browser zoom left on (1.4.4, 1.4.10) |
| Contrast modes | Works in forced colours | `forced-colors` maps circles, outlines and focus to system colours; `prefers-contrast: more` swaps to a higher-Lc token set |
| Orientation | Portrait and landscape | The MegPad rotates; layout recomputes on resize (1.3.4) |
| Mistakes | Easy to recover | Remove is undoable (Undo button, Cmd/Ctrl+Z) instead of a confirm dialog |
| Help | Discoverable controls | Help dialog lists every keyboard key and its touch equivalent |

Modern Web Guidance guides for this area: [Accessibility Coding Guidelines](https://developer.chrome.com/docs/modern-web-guidance/guides/accessibility/accessibility), [Accessible generated content](https://developer.chrome.com/docs/modern-web-guidance/guides/accessibility/accessible-generated-content), [Respect Operating System Text Scale](https://developer.chrome.com/docs/modern-web-guidance/guides/accessibility/respect-os-text-scale) and [Motion](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/motion).

**Open question:** playing in rhythm under VoiceOver (iPhone) and TalkBack (MegPad) means double-tapping, which adds delay. Native apps can allow direct touch, but the web has no reliable equivalent. Test early, and consider a keyboard or switch "tap pad" that strikes the focused circle.

## Colour with APCA

APCA lightness contrast (Lc) is the gate for every colour pair. A token ships only after it passes in the base and increased-contrast sets.

| Use | Minimum Lc (absolute) | Basis |
| --- | --- | --- |
| Body text (help, dialogs) | 75, 90 preferred | [APCA Bronze Simple Mode](https://a11yreadtech.github.io/ARC/tests/bronze-simple-mode) |
| Other text at 16 px and up (labels, buttons) | 60 | [ARC Visual Readability Contrast](https://a11yreadtech.github.io/ARC/tests/visual-readability-contrast) |
| Large text over 32 px | 45 | ARC Bronze |
| Essential marks: circle outlines, playheads, focus ring, voice shape marks | 45 | Project target; Bronze defines no non-text level |
| Anything that carries meaning | Never below 30 | [APCA introduction](https://github.com/Myndex/apca-introduction): Lc 30 is the floor for spot text |
| Decorative only (glow, background texture) | No minimum | Lc 15 is invisible to some people, so nothing meaningful lives here |

**How pairs are checked**

- APCA is polarity-sensitive: light on dark gives negative values. Each pair is tested in its real polarity and compared by absolute value.
- Nesting creates extra pairs: a child's outline is checked against its parent's fill, not just the page.
- The focus ring is two-tone (`CanvasText` inside, `Canvas` outside), so one of the two always meets Lc 45 on any fill.

**Tokens**

- CSS custom properties with explicit values per theme. Modern Web Guidance's [Color](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/color) guide warns that lightness shifts with relative colour syntax are unpredictable without gamut mapping, so tints use `color-mix(in oklab, ...)` and every result is measured.
- Decision (Dec 10, 2026): black glass, etched in white. The page is always black (`color-scheme: only dark`, so Chrome on Android cannot re-colour it), whatever the system setting, so there is no light theme. Text is near white (`oklch(0.93 0 0)`; pure white on black glares for some readers). Every other colour is white at a level of transparency: circle fills (4.5%, stacked, so deeper circles are lighter with no extra token), a soft inner frost edge, hairline outlines (58%), control hairlines (62%), hover (8%) and active (18%) fills. The playhead and the stepped ring are the brightest lines. Panels and dialogs are dark glass: black at 80% with a background blur.
- A higher-Lc set under `prefers-contrast: more`; system colours under `forced-colors: active`, where an active button uses `Highlight`.
- The audit composites each transparent token over its real stack (page, circle fills, frost, panel) before it measures.
- The effects canvas reads the same tokens through `getComputedStyle` and re-reads them when a colour-scheme or contrast media query changes.

**Colour modes in this prototype**

- Decision (Dec 10, 2026, at the user's request): patterns instead of colour. Each voice has an etched ring just inside the outline, in the outline's colour: drum, a dotted ring; bell, two thin rings (a double border); gong, one heavy ring. Up to 8 voices can follow with other ring patterns. The marks are border styles, so forced colours keep them in a system colour.
- **Voice** and **Activity** are not separate modes any more: the marks are on the rim and the strike glow is on the fill, so both show at the same time, and the Controls panel has no colour-mode radio group.
- **Activity:** a circle brightens when struck and fades back along a fast-then-slow curve. The resting state alone must pass Lc 45; the peak is decorative glow, and the marks keep at least Lc 30 at the peak.
- Later: Depth, Pitch class (circle-of-fifths hue), Tension.

**Tooling**

- Design: [APCA contrast calculator](https://apcacontrast.com).
- In page: a dev-only audit, turned on with `?audit`, reads the computed tokens and logs Lc for every pair in each theme. Check the licence of the APCA-W3 reference code before including it.
- axe and Lighthouse measure WCAG 2 ratios only, so they don't replace the APCA audit.

**Open question:** Modern Web Guidance's Color guide uses WCAG 2 ratios (4.5:1 and 3:1), and legal conformance today is still WCAG 2. Proposal: APCA is the gate, and the audit logs the WCAG 2 ratio alongside for reference. Decide whether failing WCAG 2 should also block.

## Sound engine

The engine is one `AudioContext`, a lookahead scheduler on the audio clock, and struck-membrane voices built from plain Web Audio nodes. Version one uses no samples and no AudioWorklet.

**Clock and timing**

- One context for the whole app, created or resumed by the "Start sound" button or the first Play, since browsers block audio until a user gesture. Created with `latencyHint: 'interactive'` unless step 0 shows that another value is faster on the MegPad.
- Sequenced notes use the lookahead pattern from web.dev's [A tale of two clocks](https://web.dev/articles/audio-scheduling): a timer wakes about every 25 ms and schedules everything due in the next 100 ms against `currentTime`. Both values get tuned on the MegPad.
- Live strikes skip the scheduler: `pointerdown` or the key press starts the voice at `currentTime` immediately.
- Playheads follow the audio clock, corrected by `outputLatency` where supported, so picture and sound can't drift apart. Step 6 runs them as compositor animations and puts them back in step when they are more than 8 ms out.
- Each `circle-cycle` takes a `beats` attribute for its length; its children fire at equal fractions of it. Nested cycles with different lengths produce polyrhythm.

**Voices**

| Voice | Construction | Character |
| --- | --- | --- |
| Drum | Sine partials at circular-membrane mode ratios (1, 1.59, 2.14, 2.30, 2.65, 2.92), each with its own exponential decay | Short, pitched, woody to metallic |
| Bell | Inharmonic partials or FM at a non-integer ratio such as 1:1.4 | Bright, long ring |
| Gong | Low membrane partials with a slow attack swell | Bed for a cycle, marks the downbeat |

- Pitch: a child's fundamental is its parent's fundamental times its `ratio`, so the geometry is just intonation.
- Strike position: distance from the circle's centre weights the partials, with the centre round and the edge brighter. Keyboard and screen reader strikes use the centre.
- Polyphony cap of about 24 voices with oldest-voice stealing; every node is stopped and disconnected after its decay so nothing leaks.

**Mix**

- Each cycle has a bus: gain, low-pass filter, reverb send. The focused cycle is dry and bright; cycles outside the camera's focus recede.
- `StereoPannerNode` pans each circle by its x position.
- Reverb is a `ConvolverNode` with an impulse response generated in code (decaying noise), keeping the page to one file.
- Master chain: volume (on-screen slider, independent of system volume, WCAG 1.4.2), then a limiter.
- The limiter is a `WaveShaperNode` soft clipper (unity gain up to 0.6, then a `tanh` knee that never passes 1, `oversample: 'none'`). A `DynamicsCompressorNode` was the first choice, but in an offline render in Chrome 158 it delayed an impulse by 6.0 ms, against 0 ms for the WaveShaper (Dec 10, 2026).

**Platform handling**

- iPhone: set `navigator.audioSession.type = 'playback'` when it exists, or the silent switch mutes everything.
- Android: log `AudioContext.baseLatency` and `outputLatency` at startup; avoid Bluetooth output.
- Resume the context on `visibilitychange`, since iOS suspends audio in the background.
- Keep the main thread free so strikes stay immediate: layout and audio scheduling never wait on rendering.

Modern Web Guidance has no Web Audio guide, so this area uses MDN's [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API) docs and the web.dev article above, plus MWG's [Identify causes of poor INP](https://developer.chrome.com/docs/modern-web-guidance/guides/performance/identify-inp-causes) and [Break Up Long Tasks](https://developer.chrome.com/docs/modern-web-guidance/guides/performance/break-up-long-tasks).

## Build steps

There are ten steps, 0 to 9, in order. Each one ships its accessible path in the same step, and starts by reading the named guides. Sound comes after the structure is navigable, so accessibility can't be bolted on later. Step 0 is the exception: it is a throwaway test that checks the biggest risk first.

0. **Latency test** (built: [latency/index.html](latency/index.html))
   - One circle, the drum voice and a click sound on `pointerdown`, a "Start sound" button, volume, the limiter on and off, and a choice of `latencyHint`. The page logs `baseLatency`, `outputLatency`, `maxTouchPoints`, the input delay of each strike and the most simultaneous touches.
   - Done when touch-to-sound latency is measured with a microphone on all three devices, with the limiter on and off. If the MegPad is far above 20 ms, change the target or the platform before step 1.
1. **Page shell and colour tokens** (built: [index.html](index.html); open with `?audit`)
   - Semantic `header`, `main` and `dialog`; light, dark, increased-contrast and forced-colours token sets; the `?audit` APCA check.
   - The `apca-w3` reference package has a "Limited W3 License", so the audit uses an independent implementation of the published APCA 0.0.98G-4g formula. It runs only with `?audit`.
   - Increased-contrast targets are higher: body text 90, labels 75, essential marks 60.
   - Dec 10, 2026: replaced by the black-glass tokens (see Colour with APCA): two sets, base and increased contrast, plus forced colours. The audit passes all 54 pairs. The lowest are the outline of the root circle (Lc 48.7 against 45) and, with increased contrast, the same outline (66.2 against 60).
   - Result in Chrome on the MacBook Pro (Dec 10, 2026): all 108 pairs pass in the four token sets. Every pair also meets WCAG 2 (lowest: playhead on the deepest light fill, 4.39:1, against the 3:1 non-text minimum).
   - Guides: [HTML](https://developer.chrome.com/docs/modern-web-guidance/guides/html/html), [Color](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/color), [Dark mode](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/dark-mode), [Typography](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/typography), [Respect OS Text Scale](https://developer.chrome.com/docs/modern-web-guidance/guides/accessibility/respect-os-text-scale).
   - Done when every token pair passes its APCA target in all four themes.
2. **Custom elements and the tree** (built: [index.html](index.html))
   - Define the three elements, upgrade the starting markup, set roles through `ElementInternals`, roving tabindex, APG tree keys, accessible names, live region. Static ring positions only.
   - Built as follows:
     - Roles, levels, positions in set, names and `aria-expanded` go through `ElementInternals`. If the ARIA mixin is missing, they go on the host as attributes.
     - The instrument recomputes everything (names, levels, ring layout, the tab stop) from one `refresh()`. A `MutationObserver` on `voice`, `ratio`, `beats` and child changes calls it, so step 7 edits need no extra wiring.
     - The live region is a sibling after the instrument, not a child: a tree may hold only tree items and groups.
     - Keys: Down and Up move between siblings and wrap around the ring. Home and End go to the first and last circle on the ring. Right, Left and `*` follow the APG.
     - Collapsing follows the proposal in the open question: the children stay on screen, but their group is `inert`, so they leave the focus order and the accessibility tree. A collapsed cycle has a dashed outline (`:state(collapsed)`).
     - Ring positions are inline `--x`, `--y` and `--d` properties. The save step must remove `style` and `tabindex` from the score.
   - Result in Chrome on the MacBook Pro (Dec 10, 2026): every key gives the expected focus. There is one tab stop. A click focuses the circle under the pointer. Removing the focused circle moves focus to its cycle. Chrome's accessibility tree shows tree > treeitem > group > treeitem with the correct levels, names and expanded states, and a collapsed cycle has no children in it.
   - VoiceOver with Safari on the MacBook Pro and keyboard navigation passed (Dec 10, 2026). VoiceOver on the iPhone and TalkBack on the MegPad are still to test.
   - Guides: [Web Components Orientation](https://developer.chrome.com/docs/modern-web-guidance/guides/html/web-components), [Custom Elements](https://developer.chrome.com/docs/modern-web-guidance/guides/html/custom-elements), [Accessible Web Components](https://developer.chrome.com/docs/modern-web-guidance/guides/html/accessible-web-components), [Shadow DOM, Templates & Slots](https://developer.chrome.com/docs/modern-web-guidance/guides/html/shadow-dom), [Styling Web Components](https://developer.chrome.com/docs/modern-web-guidance/guides/html/styling-web-components); [APG Tree View](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/).
   - Done when the whole instrument can be explored with keyboard alone, with VoiceOver on Mac and with TalkBack on the MegPad, before it makes a sound.
3. **Ring layout and camera** (built: [index.html](index.html))
   - Ring placement, `ResizeObserver`, both orientations, camera as one transform, zoom to focus, Escape out, cuts instead of flights under reduced motion.
   - Built as follows:
     - The instrument fills the page. Inside its shadow root, a square "world" holds the circles. Its size comes from container units (`100cqmin`), so rotation needs no script.
     - The camera is one transform on the world (`translate` and `scale` through the registered properties `--tx`, `--ty` and `--zoom`). Lines and the focus ring divide by `--zoom`, so they keep the same width on screen.
     - Zoom rule: keyboard and screen-reader focus frames the outermost cycle in which the focused circle is at least 72 px across. On the MegPad that is the whole instrument, so the view never moves. A tap or click never moves the camera, so the circle under the finger stays where it is.
     - Escape and a new "Show all" button show the whole instrument. The view zooms in again only when focus moves to a different ring. The button is the path for VoiceOver on the iPhone, which cannot send Escape.
     - `ResizeObserver` measures the world in px and applies the zoom rule again after a resize or rotation.
     - Siblings re-space with a small spring (`linear()`, 4% overshoot, 0.6 s) on the registered `--x`, `--y` and `--d`. The camera flies in 0.45 s with no overshoot. Under reduced motion both cut. Transitions start only after the first layout, so nothing flies in on load.
   - Result in headless Chrome (Dec 10, 2026), at 320 × 568, 844 × 340, 1920 × 1080, 1080 × 1920, and 864 × 500 (the MacBook Pro at 200% zoom): no horizontal scroll. The camera zooms 2.67 times on the small sizes and does not zoom on the MegPad sizes. The focused circle is always inside the view. Escape returns to the whole instrument. With reduced motion, no transition runs. At 844 × 340 (iPhone landscape) the page scrolls vertically, because the instrument keeps a minimum height of 18rem.
   - Did not use the Two-Dimensional Panning guide: Modern Web Guidance gates it behind a volatile feature (scroll-axis-lock), and the camera does not scroll.
   - Guides: [Two-Dimensional Panning](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/2d-panning), [Size Aware Styling](https://developer.chrome.com/docs/modern-web-guidance/guides/css/size-aware-styling), [Motion](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/motion), [Physics Based Easing](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/physics-based-easing), [Smoothly rearrange on add, remove, or reorder](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/group-element-transitions).
   - Done when it works from a 320 px iPhone to the 25" MegPad, both orientations, at 200% zoom.
4. **Input adapters** (built: [index.html](index.html); open with `?log`)
   - Pointer Events, pinch, trackpad `wheel` with `ctrlKey`, Safari gesture fallback, target resolution at 24 and 44 px, `touch-action` on the surface only.
   - Built as follows:
     - Adapters for pointer, wheel and gesture, keyboard and assistive tech produce intents only. The instrument applies focus and zoom, and sends every intent out as a `circle-intent` event with its source. Step 5 plays the strikes from these events.
     - Intents now: strike (with the strike position, 0 at the centre to 1 at the edge), focus, and zoom. Add, remove, move and resize come with editing in step 7.
     - "You play what is in the frame": a press on the framed circle or inside it strikes. A press outside it is a camera press. Two camera fingers pinch. A finger added while a camera finger is down does not strike. A tap outside the frame zooms out one level.
     - Pinch zooms one level at a time. The view follows the fingers, and on release it snaps into the child cycle nearest the middle of the view, or out to the parent. Trackpad pinch (`ctrlKey` wheel) and Safari's `gesturechange` take the same steps. Plain wheel scrolling stays with the page.
     - A touch or click strikes on `pointerdown` and moves focus (primary pointer only), but never moves the camera. Enter and Space strike the focused circle (key repeat is ignored). A click with no press or key in the 500 ms before it is assistive tech, and strikes the centre.
     - Target resolution: the deepest circle under the point whose on-screen diameter is at least 24 px (44 px for touch or a coarse pointer). The test uses the real circle shape, not the box.
     - `touch-action: none`, no text selection and no iOS callout on the instrument only.
     - `?log` shows every intent with its source, and the device's `maxTouchPoints` against the most pointers seen at once.
     - Fixed a step 2 bug: a cycle with `tabindex="-1"` is a shadow host, and the browser then leaves its whole subtree out of the Tab order. After focus moved into a cycle, Tab skipped the tree. Cycles that are not the tab stop now have no `tabindex`.
   - Result in headless Chrome (Dec 10, 2026), with real input events: mouse, Tab and Enter or Space, a script click (as assistive tech), ctrl+wheel, one-finger and two-finger touch, and a two-finger pinch at 320 × 568. Each gave the expected intents, with no duplicates. A 37 px circle resolves to its cycle for touch, but not for the mouse. A two-finger chord gives two strikes and one focus. The pinch zooms in to the drum cycle, and a tap in the corner zooms back out.
   - Open: touch-only users without a screen reader have no single-tap way to zoom in until Edit mode's tap-to-select in step 7.
   - Guides: [Implement natural interactions](https://developer.chrome.com/docs/modern-web-guidance/guides/user-experience/natural-interactions), [Build a Draggable Element](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/drag), [Rearrange Items with Drag and Drop](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/drag-and-drop); WCAG 2.5.1, 2.5.7, 2.5.8.
   - Done when touch, trackpad and keyboard produce identical intents, with logs to prove it.
5. **First sound** (built: [index.html](index.html); open with `?log` for latency)
   - Context unlock with the "Start sound" button, drum voice, live strikes, master volume and the limiter chosen in step 0, iOS audio session.
   - Built as follows:
     - A "Start sound" button (the label changes to "Stop sound") and a Volume slider. They are in the Controls panel with Show all and Help (see "Controls panel" below). Before Start sound, a strike makes no sound, and the live region says "Sound is off" at most every 5 s.
     - The sound engine listens to `circle-intent` strikes and starts a drum voice at `currentTime` in the same task as the input event. Every circle uses the drum voice until step 8.
     - Pitch: the root plays 110 Hz, and each child plays its parent's pitch times its ratio (the bells play 165 and 220 Hz, the drum cycle 146.7 Hz, its note 183.3 Hz).
     - Strike position weights the partials: the centre is round, the edge is brighter. Keyboard and assistive-tech strikes use the centre.
     - 24 voices at most, oldest stolen first; every node is disconnected when its voice ends.
     - `navigator.audioSession.type = 'playback'` before the context is made. The context resumes when the page comes back, and on the next tap or key if iOS suspended it.
     - With `?log`, each strike shows its input delay and the sound output (`baseLatency` + `outputLatency`), and the summary shows the medians, as in step 0.
   - Result in headless Chrome (Dec 10, 2026): no sound and one reminder before Start sound; after it, mouse and Enter strikes play. 40 fast strikes stay at 24 voices, and all voices are cleaned up 1.5 s later. Stop sound suspends the context. Headless Chrome has no real input device, so its input delay (0.1 ms) does not count: the device tests decide the done condition.
   - Result on the MacBook Pro with `?log`, mouse, built-in speakers (Dec 10, 2026):
     - Chrome 158: input delay 5.3 ms, sound output 21.8 ms, software total 27.1 ms (step 0: 33.9 ms).
     - Safari 27.2: input delay 8.5 ms, sound output 3.9 ms, software total 12.4 ms (step 0: 26.3 ms). Safari gave 18.3 ms of output in step 0, so 3.9 ms is probably an incomplete `outputLatency` value. Only a microphone measurement can confirm it.
     - Both totals are at or below step 0. The WaveShaper adds no delay, as expected. The iPhone and the KTC are still to test.
   - Controls panel (Dec 10, 2026): Start sound, Volume, Show all and Help moved from the header into a popover. A round 48 px button with the name "Controls" opens it, fixed in the bottom-right corner inside the safe area. The panel sits above the button.
     - It is a group of native controls, not an ARIA menu, because a range input cannot be a menu item. The button uses `popovertarget`, so the browser gives it `aria-expanded`, light dismiss, Escape and focus return.
     - Show all closes the panel. Help opens the modal dialog, which closes the panel; when the dialog closes, focus goes to the Controls button. Start sound and Volume keep the panel open.
     - Without the Popover API, the panel stays open in the corner and the button is hidden.
     - The readout has side padding, so it never goes under the button. The "Sound is off" reminder now says "Open Controls and select Start sound."
     - Result in headless Chrome: open and close by click, Enter, Escape and light dismiss; focus returns to the button; Tab goes from the button into the panel. At 320×568, 390×844, 844×340, 1000×700, 1280×900 and 1920×1080 the panel is fully on screen, there is no horizontal scroll, and the button is at least 132 px from the root circle.
   - Guides: web.dev [A tale of two clocks](https://web.dev/articles/audio-scheduling), MDN [Web Audio API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Audio_API), MWG [Identify causes of poor INP](https://developer.chrome.com/docs/modern-web-guidance/guides/performance/identify-inp-causes).
   - Done when latency in the real instrument matches the step 0 results on every device and the iPhone plays with the silent switch on.
6. **Transport and playheads** (built: [index.html](index.html))
   - Lookahead scheduler, `beats`, sweeps drawn from the audio clock, stepped highlight under reduced motion, flash limits, Play and Stop.
   - Built as follows:
     - Timing: each cycle loops on its own. Its period is `beats` beats at the instrument's `tempo` (72 now: the root loops in 3.33 s, the drum cycle in 2.5 s). Its children sound at equal steps, clockwise from the top. All cycles start together, so the sketch plays 4 against 3. The root cycle also sounds on its own downbeat (decision: it has no parent sweep to sound it). Collapsed cycles keep sounding.
     - Scheduler: every 25 ms, it queues each note due in the next 120 ms at its exact audio time. Times come from the audio clock only (loop start plus step), so they cannot drift. A note that is already late, for example after the page was frozen, is skipped and not played late. A cycle added during playback starts on its next whole period. Stop cancels the notes that are queued but not started.
     - Playheads: a 2 px line from the centre to the top of each cycle, in the playhead colour, under the child circles and with no pointer events. A compositor animation turns it once per period. Each tick compares it with the audio time that is coming out of the speaker (`getOutputTimestamp` in Chrome; `currentTime` minus `baseLatency` and `outputLatency` in Safari), at the frame time, and corrects it when it is more than 8 ms out.
     - Reduced motion: no playheads. The circle that sounds gets a playhead-coloured ring (`:state(lit)`). The ring moves at most every 400 ms in one cycle, so faster steps are not shown (WCAG 2.3.1: under 3 a second). The ring is thin, so it is never a large flashing area. The mode changes live when the setting changes.
     - Play and Stop: a round button in the bottom-left corner, always on screen (WCAG 2.2.2). Its name changes between "Play" and "Stop", with no `aria-pressed`. Play also starts the sound, because it is a user gesture. P plays or stops while focus is in the tree. Each change is announced ("Playing", "Stopped"). Stop sound in Controls also stops playback. Play is a `play` intent, so `?log` shows it with its source.
     - Background: the instrument has `content-visibility: auto`. When it is off screen (with `?log` or `?audit`), or the page is hidden, the playheads pause and the sound goes on. They are put back in step when they show again.
   - Result in headless Chrome (Dec 10, 2026):
     - Play starts the sound and the playheads (periods 3333 ms and 2500 ms). In 20 s, 35 notes, all exactly on the expected grid (error 0 ms), none late; the smallest margin was the 50 ms start margin. The playhead phase error was 7 ms, with 4 corrections in 20 s.
     - P stops: no note after Stop, no voices left, playheads hidden. P plays again. Stop sound stops playback.
     - Reduced motion: no playhead animations; the ring moves with the steps. At tempo 300 with 6 steps in 0.2 s, the ring moved at most 3 times in any second.
     - Off screen: playheads paused while the notes went on, and ran again when back on screen.
     - Steps 3 to 5 and the Controls checks still pass, with no errors.
     - A 10-minute run: 963 notes, none late or skipped, largest grid error 0.000006 ms. The playheads needed 4 corrections in 10 minutes (all at the start) and ended 0.1 ms from the audio time. Headless Chrome has no real audio device, so this proves the scheduler, not the speaker.
   - Still to test: no audible drift over 10 minutes on the MegPad, the iPhone and the Mac; playhead sync by eye and ear in Safari, where the output time is an estimate.
   - Guides: [Motion](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/motion), [Efficient Background Processing](https://developer.chrome.com/docs/modern-web-guidance/guides/performance/efficient-background-processing); WCAG 2.2.2 and 2.3.1.
   - Done when timing holds with no audible drift over 10 minutes.
7. **Editing** (built: [index.html](index.html))
   - Play/Edit toggle with momentary hold, add, remove, move, resize, context toolbar popover with anchor positioning, undo, announcements.
   - Built as follows:
     - Mode: a round Edit button above Play (`aria-pressed`). A tap changes the mode; a hold of 400 ms gives Edit mode until release (momentary). E changes the mode while focus is in the tree. The mode is a `mode` intent, and "Edit mode" and "Play mode" are announced. In Edit mode the focused circle is the selected circle (`:state(selected)`: a bright outline that stays when focus is in the tools).
     - Limits: 40 circles, 12 on one ring, 4 levels (the root and 3 levels inside it). Beats 1 to 16. Pitch steps: 1/1, 16/15, 9/8, 6/5, 5/4, 4/3, 45/32, 3/2, 8/5, 5/3, 16/9, 15/8, 2/1. The root cycle sets the base pitch, and it cannot be removed or moved.
     - Add: a new note on the selected cycle's ring, with the voice of its last circle and the first free ratio of 3/2, 5/4, 4/3, 2/1 and others. Add on a note makes it a cycle with the same voice and ratio (decision). The selection stays on the cycle, so you can add several circles in a row.
     - Remove: the selection moves first, to the next circle, else the previous, else the cycle, so focus never falls to the page. The announcement says how to undo.
     - Move: one `move` intent for every device. Keyboard: M, then Down and Up around the ring, Left out of the cycle, Right into the next cycle, Enter or Space to drop, Escape to put it back; Tab or a click also drops. The circle moves in the DOM at each step, so the screen reader says the new place. Mouse: drag after 6 px. Touch: long press of 450 ms, then drag. The drop target is the deepest cycle under the point that can take the circle; the place on its ring comes from the angle. Screen readers and one tap: the Move menu ("Earlier on the ring", "Into Drum cycle", "Out to …", "Choose a place…", which starts a move that a tap on a cycle ends).
     - Moves use `moveBefore()`, so focus and the playhead animations survive the move; without it, `insertBefore()` and focus is put back.
     - Touch gestures: a fast flick (over 0.6 px/ms and 48 px) removes the circle. Two fingers on a circle change its pitch, one step for each 18% of scale; spread is lower (a bigger circle). Each gesture is one undo step, and each has a one-tap way in the tools (WCAG 2.5.1, 2.5.7).
     - Tap in Edit mode: on a circle, selects it; on the empty space of the selected cycle, adds a circle at that angle (decision: the first tap selects, so tapping a cycle never adds by surprise). A second tap on a selected note strikes it.
     - Undo: every edit is a transaction of small operations, each with its inverse, so undo puts back the same elements (a cycle keeps its playhead and expanded state). 100 steps. Command Z or Control Z anywhere except in a dialog, and the Undo tool. "Undone: …" is announced.
     - Edit tools: a `popover="manual"` with `role="toolbar"` and `focusgroup="toolbar wrap"`, right after the instrument in the DOM, so Tab goes from the tree into it. Groups: Circle (Add, Remove, Move menu, Voice menu), Pitch (−, a native range input, +), Beats (−, value, +; cycles only), History (Undo, Done). The pitch slider is the screen-reader path: VoiceOver swipes up or down, TalkBack uses the volume keys; Left and Right on it move along the toolbar. Unavailable tools use `aria-disabled` and say why. Escape goes back to the circle; Done (Dec 10, 2026, after your report that it did nothing) also goes back to Play mode and closes the tools. With a screen reader in Edit mode, a double-tap on a circle opens the tools and focuses the first one.
     - Menus: popovers with `focusgroup="menu nomemory"` and `menuitemradio` for Voice, with a check mark that has empty alternative text. Without focusgroup, the script adds roving focus and menu roles; without invoker commands, a script toggles the popovers.
     - Placing the tools: two fixed proxy boxes follow the selected circle and the framed circle, because the camera transform would mislead anchor positioning. First choice: beside the instrument, level with the selected circle. Then below, above, after or before the selected circle, then inside it at the bottom. Under 40rem wide, the tools dock above the round buttons. Without anchor positioning, a script makes the same choices. The tools never cover the selected circle (WCAG 2.4.11).
     - Playback during edits: when a ring or its beats change, the scheduler keeps the downbeat and goes on from the first step after the notes already queued, so no note plays twice or late.
   - Result in headless Chrome (Dec 10, 2026):
     - Keyboard: E, A, Delete, + and −, M with Down, Right, Escape and Enter, and Command Z all work, with the expected announcements. The root refuses Delete and M with a reason.
     - Tools: Tab enters them; arrows move along them; the Voice menu opens with Down, sets the voice with Enter, and returns focus to its trigger. A slider drag of 3 steps is one undo step. The Move menu moves the circle into the drum cycle.
     - Mouse: click selects, drag moves into the drum cycle, a click on the empty space of the selected root adds a circle, a 600 ms hold on Edit gives Edit mode until release.
     - Touch: long press and drag moves, a fast flick removes, a slow drag does not, a pinch changes the pitch and is one undo step.
     - Limits: the 13th circle on a ring and a 5th level are refused with a reason. A screen-reader click in Edit mode focuses the Add tool.
     - Placement: at 1280×900, 1920×1080 and 390×844 the tools cover no circle; at 1000×700 and 844×340 there is no free space, so they cover some circles but never the selected one. They are always fully on screen and never cover the round buttons.
     - Playback with 6 edits while playing: no notes skipped. Steps 3 to 6, the Controls checks and the colour audit still pass, with no errors.
   - Still to test: every edit with VoiceOver on the iPhone and on the Mac, and with TalkBack on the KTC; the hold on the Edit button and the two-finger pitch pinch on the KTC; Safari without `moveBefore()`.
   - Guides: [Build a popup menu](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-components/menu), [Context Menu](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-components/context-menu), [Declarative Dialog and Popover Control](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/declarative-dialog-popover-control), [Persistent Top Layer UI](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/persistent-top-layer-ui), [Swipe to remove](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/swipe-to-remove), [Accessible generated content](https://developer.chrome.com/docs/modern-web-guidance/guides/accessibility/accessible-generated-content).
   - Done when every edit works by touch, by keyboard, with VoiceOver on iPhone and with TalkBack on the MegPad.
8. **Voice marks, voices and mix** (built: [index.html](index.html))
   - Voice and Activity modes with shape marks, bell and gong voices, cycle buses tied to the camera.
   - Built as follows:
     - Voice marks: a `::before` ring 3 px inside each circle's outline, with a border style per voice (drum `dotted` 2.5 px, bell `double` 4.5 px, gong `solid` 3 px), in `--circle-line`. Widths are divided by the zoom, so they stay the same on screen.
     - Strike glow: a registered `--glow` number (not inherited, so the circles inside do not glow) drives a white layer over the fill, at most 16% white (12% at increased contrast, none in forced colours). WAAPI runs it from 1 to 0 in 700 ms. A strike changes the luminance by about 3%, below the 10% that counts as a flash (WCAG 2.3.1), so fast strikes never strobe. Live strikes glow at once; transport notes glow when they come out of the speaker (the animation delay is the audio time ahead plus the output latency). Under reduced motion, playback keeps the stepped ring and does not glow; live strikes still glow, because a glow does not move.
     - Voices: one additive engine with a spec per voice: [ratio, level, decay, attack] for each sine partial. Drum: the membrane modes as before. Bell: hum (0.5), prime, tierce (1.183), quint, nominal (2) and three upper partials, decays 0.9 to 4 s. Gong: 7 inharmonic partials whose attack grows from 20 to 380 ms (the swell), decays 1.2 to 5 s, and a second fundamental 0.6 Hz sharp for a slow beat. Strike position still weights the partials.
     - Mix: each cycle has a bus (low-pass filter, dry gain, reverb send). A circle sounds in the bus of the cycle that holds it; the root in its own. The framed cycle and the cycles in it: gain 1, cut-off 16 kHz, send 0.12. Cycles that contain the framed cycle: 0.7, 3 kHz, 0.35. All others: 0.45, 1.5 kHz, 0.5. The buses glide to new values in about 0.5 s when the camera moves, and a removed cycle's bus is freed 6 s later.
     - Pan: a `StereoPannerNode` per voice, from the circle's place across the view (the view edges are 70% left or right).
     - Reverb: one `ConvolverNode` with a 2.4 s impulse response of decaying stereo noise, made in code. Only the sends go through it, so the dry path has no added delay (filters and panners add none).
   - Result in headless Chrome (Dec 10, 2026):
     - Marks: the gong root has a solid ring, the bells a double ring, the drums a dotted ring. Forced colours keep them, in the system text colour.
     - A strike runs its glow on the struck circle only; it is gone after 700 ms. The handler took 1.5 ms for the first strike (the gong, which also makes the context's first buses) and 0.2 ms after that.
     - Zoom into the drum cycle: the drum cycle's bus stays at gain 1 and 16 kHz, the root's goes to 0.7 and 3 kHz. Show all puts both back to 1.
     - Playback: notes glow at their time, none skipped. Reduced motion: no glow in playback.
     - Colour audit: 62 pairs in 2 themes pass. Lowest: marks at the strike peak on depth 4, Lc 46.8 (floor 30).
     - Steps 3 to 7 and the Controls checks still pass, with no errors.
   - Result on the MacBook Pro with `?log`, mouse (Dec 10, 2026): Chrome 158, input 6.2 ms + output 21.8 ms = 28.0 ms; Safari 27.2, input 7.0 ms + output 3.9 ms = 10.9 ms. Step 5 gave 27.1 ms and 12.4 ms, so the buses add no measurable delay.
   - Still to test: how the bell and gong sound on real speakers, and whether the KTC keeps up with long bell and gong tails (24 voices of up to 8 oscillators); latency of a strike with the buses in the path (they add no delay by design).
   - Guides: [Color](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/color), [Ensure text readability with dynamic background colors](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/contrast-color), MWG Visual effects and Motion.
   - Done when the APCA audit passes in every mode and theme.
9. **Settings, help and kiosk install** (built: [index.html](index.html), [manifest.webmanifest](manifest.webmanifest))
   - Settings dialog (strike announcements, reduced motion override, volume), help dialog with every key and gesture, install for running fullscreen on the MegPad (`display: fullscreen`), Screen Wake Lock while open.
   - Built as follows:
     - Settings: a modal `dialog` (`closedby="any"`, named by its heading, focus on Close), opened by a Settings button in Controls with `command="show-modal"`. When it closes, focus goes to the Controls button, as for Help. Settings stay in `localStorage`.
     - Motion: three choices, "Same as the system (now: full)", "Reduce motion" and "Full motion", as the MWG three-state override pattern says. One switch serves CSS and script: `--motion` on `:root` is set by the media query and overridden by `data-motion`; every rule that moves is inside `@container style(--motion: full)`, so a browser without style queries gets no motion. A small inline script in the head applies the stored choice before the first paint. Scripts use one `reduceMotion` object (`matches`, `change` event) in place of the media query, so playheads, the stepped ring and the strike glow follow the setting too.
     - Strike announcements: off by default. When on, each strike says the circle's short name ("Bell, perfect fifth") in the live region. Transport notes are never announced.
     - Keep the screen on: a Screen Wake Lock while the page shows, taken again when the page comes back (the browser releases it when hidden). On by default when the page runs installed or in full screen, off in a browser tab, and kept when changed. Where the API is missing, the switch is disabled and says why.
     - Full screen: a button where `document.fullscreenEnabled` (not on iPhone), with `navigationUI: "hide"`.
     - Volume stays in Controls, not in Settings (decision: it is used while playing and must stay one tap away, WCAG 1.4.2).
     - Install: `manifest.webmanifest` with `display: fullscreen`, black background and theme, and an etched icon (SVG, plus 192 and 512 px PNGs made from it; the 512 px icon also serves as the maskable icon, because its circles are inside the safe zone). `serve.py` serves the manifest as `application/manifest+json`. No service worker: Chrome does not need one to install, and the prototype must always load the latest version.
     - Help: now names Settings, and lists the keys of the Move and Voice menus.
     - Dialogs keep their padding inside the maximum width (`box-sizing: border-box`); before, Help was 10 px wider than a 390 px screen.
   - Result in headless Chrome (Dec 10, 2026):
     - Chrome reports no manifest errors and no installability errors at `http://127.0.0.1:8000/`.
     - Settings opens from Controls with focus on Close; Escape closes it and focus goes to the Controls button.
     - Reduce motion: the camera has no transition, Play hides the playheads and steps the ring. The choice stays after a reload and applies before the scripts run. With the system set to reduce, Full motion brings the camera flight back. "Same as the system" removes the stored value.
     - A strike with announcements on puts "Bell, perfect fifth" in the live region.
     - On 127.0.0.1 the wake lock is taken. On `http://192.168.0.185:8000/` the page is not a secure context, so the switch is disabled with its reason.
     - Settings and Help fit a 390 px screen. Steps 3 to 8, the Controls checks and the colour audit still pass, with no errors.
   - Kiosk on the KTC: install and the wake lock need a secure context, and `http://<Mac address>:8000` is not one. Three ways:
     1. USB: turn on USB debugging on the KTC, run `adb reverse tcp:8000 tcp:8000` on the Mac, and open `http://localhost:8000/` on the KTC (localhost is secure). Then Chrome menu > Install app.
     2. On the KTC, open `chrome://flags/#unsafely-treat-insecure-origin-as-secure`, add `http://<Mac address>:8000`, and restart Chrome. For testing only.
     3. Without a secure context: Settings > Full screen, Android screen pinning, and the display's sleep set to never in Android settings.
   - Guides: [Dialog](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-components/dialog), [Light-Dismiss a Dialog](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/light-dismiss-a-dialog), [Installing web applications](https://developer.chrome.com/docs/modern-web-guidance/guides/pwa/install-web-app).
   - Done when the full test pass below is complete.

## Testing

Every device is tested with its own assistive tech and accessibility settings, not just in a default setup.

| Device | Browser | Assistive tech and settings | Focus of the test |
| --- | --- | --- | --- |
| KTC MegPad 25" (Android) | Chrome for Android, installed fullscreen | TalkBack, Remove animations, font size and display size, high-contrast text | Simultaneous touch points, two-handed editing, latency, portrait and landscape |
| MacBook Pro | Safari and Chrome | VoiceOver, keyboard only, trackpad, 200% zoom, Increase Contrast, Reduce Motion | Tree navigation, trackpad pinch, APCA audit at normal and increased contrast |
| iPhone | Safari | VoiceOver, silent switch on, Larger Text, Reduce Motion | Reflow at 320 px, audio session, strikes under VoiceOver |
| Any Chromium | DevTools rendering emulation | Forced colours, `prefers-*` emulation | Forced-colours mapping, contrast token swap |

**Measuring latency**

- A finger on glass makes almost no sound, so give the microphone a clear tap: tap with a fingernail or a stylus, or tape a contact microphone to the glass.
- Put the microphone between the screen and the speaker. Use the "Click" sound in the step 0 page: its onset is sharper than the drum's.
- Record 10 taps per device and per setting. In an audio editor, measure from each tap's onset to the sound's onset. Report the median.
- The step 0 page also logs the software part of the delay (input handling plus audio output). The difference between the microphone result and the software part is the touch panel's own delay.

**Pass checklist**

- [ ] Touch-to-sound median under 20 ms on the MegPad
- [ ] Every intent completed with keyboard alone
- [ ] Every intent completed with VoiceOver on Mac and on iPhone, and with TalkBack on the MegPad
- [ ] Every gesture has a working single-tap alternative
- [ ] APCA audit passes at normal and increased contrast and in every colour mode
- [ ] Forced colours: every circle, outline and focus ring visible
- [ ] Reduced motion: no sweeps, flights or wobble
- [ ] No strike flashes faster than 3 per second in any region
- [ ] Nothing sounds before a user gesture; Stop and volume always reachable
- [ ] No audible drift after 10 minutes of playback

## Sources

- [Modern Web Guidance overview](https://developer.chrome.com/docs/modern-web-guidance) and [guide catalog](https://developer.chrome.com/docs/modern-web-guidance/guides), Chrome for Developers
- [Expose canvas content to browser features](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/expose-canvas-content-to-browser-features), [Color](https://developer.chrome.com/docs/modern-web-guidance/guides/visual-design/color), [Implement natural interactions](https://developer.chrome.com/docs/modern-web-guidance/guides/user-experience/natural-interactions), [Accessible Web Components](https://developer.chrome.com/docs/modern-web-guidance/guides/html/accessible-web-components), Modern Web Guidance
- [APCA Bronze Simple Mode](https://a11yreadtech.github.io/ARC/tests/bronze-simple-mode) and [Visual Readability Contrast](https://a11yreadtech.github.io/ARC/tests/visual-readability-contrast), Accessible Readability Consortium
- [APCA introduction](https://github.com/Myndex/apca-introduction), Myndex
- [Understanding 2.1.4 Character Key Shortcuts](https://www.w3.org/WAI/WCAG22/Understanding/character-key-shortcuts), [2.5.1 Pointer Gestures](https://www.w3.org/WAI/WCAG22/Understanding/pointer-gestures), [2.5.7 Dragging Movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements), [2.5.8 Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum), W3C WAI
- [APG Tree View pattern](https://www.w3.org/WAI/ARIA/apg/patterns/treeview/), W3C WAI
- [Activation-triggering input events](https://html.spec.whatwg.org/multipage/interaction.html#activation-triggering-input-event), HTML Standard
- [Pinch zoom gestures](https://developer.mozilla.org/en-US/docs/Web/API/Pointer_events/Pinch_zoom_gestures), [touch-action](https://developer.mozilla.org/Web/CSS/touch-action), [ElementInternals](https://developer.mozilla.org/docs/Web/API/ElementInternals), [AudioSession.type](https://developer.mozilla.org/docs/Web/API/AudioSession/type), [AudioContext.baseLatency](https://developer.mozilla.org/en-US/docs/Web/API/AudioContext/baseLatency), [Screen Wake Lock API](https://developer.mozilla.org/en-US/docs/Web/API/Screen_Wake_Lock_API), MDN
- [Wheel event pinch-to-zoom support](https://caniuse.com/mdn-api_wheelevent_pinch_to_zoom_support), caniuse
- [A tale of two clocks](https://web.dev/articles/audio-scheduling), web.dev
