# Step 0 latency results

Target: touch-to-sound median under 20 ms on the KTC MegPad (see [PLAN.md](../PLAN.md)).

"Software total" is input delay + `baseLatency` + `outputLatency`, as the test page reports it. It does not include the touch screen's scan delay. Only the microphone column is the full delay.

| Date | Device | Browser | Output | Input | Hint | Limiter | Input delay (median) | Audio output | Software total (median) | Output timestamp | Microphone (median) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10 | MacBook Pro | Chrome 158 | Built-in speakers | Mouse | interactive | On | 4.6 ms | 29.3 ms (5.3 + 24.0) | 33.9 ms | 27.7–32.2 ms | Not measured |
| 2026-12-10 | MacBook Pro | Safari 27.2 | Built-in speakers | Mouse | interactive | On | 8.0 ms | 18.3 ms (2.7 + 15.6) | 26.3 ms | Not valid in Safari | Not measured |
| | KTC MegPad 25" | Chrome for Android | Built-in speaker | Touch | | | | | | | |
| 2026-12-10 | iPhone | Safari (iOS) | Built-in speaker | Touch | interactive | On | 21.0 ms (13–28) | 20.6 ms | 41.6 ms | Not valid in Safari | Not measured |

## Notes

- Safari 27.2 reports `outputLatency`. Its `getOutputTimestamp()` leaves out the device delay and reads 0 or less, so the Output timestamp column is valid only in Chrome.
- Safari rounds event times to whole milliseconds, so its input delay has about 1 ms of error.
- On the iPhone, sound plays with the silent switch on, over plain http on the local network (2026-12-10). HTTPS is not needed for the audio session.
- On the iPhone, touch input delay (13–28 ms) is as large as the audio output (20.6 ms). iOS delivers touch events in step with the display frames, so the page cannot make this part shorter.
- On the Mac, the audio output alone is 18 to 29 ms on built-in speakers. The 20 ms target is for the MegPad, but the Mac cannot reach it in either browser.

## Step 5: the instrument

Measured with `index.html?log`. The columns have the same meaning as in step 0. The limiter is now a WaveShaperNode soft clipper.

| Date | Device | Browser | Output | Input | Input delay (median) | Audio output | Software total (median) | Step 0 total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-10 | MacBook Pro | Chrome 158 | Built-in speakers | Mouse | 5.3 ms | 21.8 ms | 27.1 ms | 33.9 ms |
| 2026-12-10 | MacBook Pro | Safari 27.2 | Built-in speakers | Mouse | 8.5 ms | 3.9 ms | 12.4 ms | 26.3 ms |
| | iPhone | Safari (iOS) | Built-in speaker | Touch | | | | 41.6 ms |
| | KTC MegPad 25" | Chrome for Android | Built-in speaker | Touch | | | | |

| 2026-12-10 | MacBook Pro | Chrome 158 | Built-in speakers | Mouse | 6.2 ms | 21.8 ms | 28.0 ms | 33.9 ms |
| 2026-12-10 | MacBook Pro | Safari 27.2 | Built-in speakers | Mouse | 7.0 ms | 3.9 ms | 10.9 ms | 26.3 ms |

The two rows above are step 8 (bell and gong voices, cycle buses with filter, panner and reverb send in the path). They are within 1.6 ms of the step 5 rows, so the mix adds no measurable delay.

- Chrome: 6.8 ms less than step 0. Most of the difference is the DynamicsCompressorNode delay (6.0 ms) that the WaveShaper removes.
- Safari: the audio output reads 3.9 ms, against 18.3 ms (2.7 + 15.6) in step 0. The real output delay is probably not 15 ms shorter, so this `outputLatency` value is probably incomplete. A microphone measurement is necessary to confirm it.
