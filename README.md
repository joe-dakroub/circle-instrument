# Circle instrument

A prototype touch-screen instrument made of nested circles. Each circle is a sound. A circle that holds other circles is a cycle: it loops, and its circles sound in turn, clockwise from the top. Cycles with different numbers of beats make polyrhythms. A smaller circle has a higher pitch, and the sizes follow just intonation.

It is one HTML page with no build step and no dependencies. Accessibility is a build requirement: every action works by touch, mouse, keyboard and screen reader.

## Run it

```sh
python3 serve.py        # or: python3 serve.py 8080
```

Then open `http://localhost:8000/`. `serve.py` prints the address for other devices on the same network, and turns caching off so that every device loads the latest version.

Select **Controls** (bottom right), then **Start sound**: browsers play no sound before you select a control. **Play** (bottom left) also starts the sound.

## What it does

- **Strike:** tap, click, or press Enter or Space on a circle. Each finger strikes its own circle.
- **Navigate:** the circles are a tree. Down and Up go around a ring, Right goes into a cycle, Left goes out. The view zooms to follow focus, and you can pinch outside the framed circle to zoom.
- **Play:** each cycle loops at its own length, with a playhead line. With reduced motion, a ring steps from circle to circle.
- **Edit:** the Edit button above Play changes the mode (hold it for Edit mode until you let go). Add, remove, move and retune circles, and set beats and voice, with the edit tools, keys (A, Delete, M, + and −), drag, flick and pinch. Undo with Command Z or Control Z.
- **Voices:** drum, bell and gong, made from sine partials with Web Audio. Each voice has an etched mark inside its outline: a dotted ring (drum), two thin rings (bell) or one heavy ring (gong). The mark is a pattern, not a colour.
- **Mix:** the cycle that fills the view sounds near and clear, and the cycles around it sound further away. Each circle is panned to its place in the view.
- **Settings:** motion (same as the system, reduced or full), strike announcements for screen readers, keep the screen on, and full screen.

Help, in Controls, lists every key and gesture.

## Accessibility

- An ARIA tree with roving focus. Each circle has a name such as "Bell, perfect fifth, step 1 of 3, in Gong cycle".
- Every gesture (pinch, flick, drag) has a one-tap or keyboard alternative.
- A black-glass look: near-white lines and text on black, with contrast checked by APCA at normal and increased contrast. Forced colours use system colours.
- Reduced motion and a motion setting; nothing flashes more than three times a second.
- Changes are announced in a live region. Music is not.

## Checks in the page

- `?log` shows each input as an intent with its source device, and measures strike latency (input delay plus audio output).
- `?audit` measures the APCA contrast of every colour pair in each theme. It uses an independent implementation of the published APCA 0.0.98G-4g formula, not the `apca-w3` package.

## Files

| File | What it is |
| --- | --- |
| `index.html` | The instrument: markup, styles and scripts in one file |
| `latency/` | Step 0: a touch-to-sound latency test, and the results on each device |
| `PLAN.md` | The plan: goals, design decisions, the build steps and their test results |
| `manifest.webmanifest`, `icon*` | Web app manifest and icons, to install it full screen as a kiosk |
| `serve.py` | Local server for testing on other devices |

## Install as a kiosk

Installing and keeping the screen on need a secure address: `https://`, or `localhost`. An address such as `http://192.168.0.10:8000` is not secure. On an Android panel, connect it by USB and run `adb reverse tcp:8000 tcp:8000`, then open `http://localhost:8000/` on the panel and install it from the Chrome menu. `PLAN.md` (step 9) gives other ways.

## Status

All nine build steps in `PLAN.md` are built and checked in headless Chrome. The tests on real devices (an Android touch panel, an iPhone and a Mac, with TalkBack and VoiceOver) are still in progress. It is tested in current Chrome and Safari only.
