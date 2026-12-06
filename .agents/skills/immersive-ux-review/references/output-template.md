# Review output template

Return this as the review's output (in the reply, or appended to the ticket's notes in `docs/BACKLOG.md`; a review is not
a separate document unless the ticket asks for one).

~~~markdown
## Immersive UX review · <change or ticket id> · <YYYY-MM-DD>

**Scope.** <what was reviewed: files, builder, flow, platform(s)>
**Evidence.** <code/builder read · editor capture · desktop run · headset run (link the run file)>
**Verdict.** Blocked / Changes needed / OK with notes — <one line why>

| Id | Sev | Area | Seen | Rule (number) | Evidence | Suggested fix | Track |
|---|---|---|---|---|---|---|---|
| UX-1 | S2 | Text | Card caption 18 px on the shell canvas = 13.9 mm = 0.8° at 1 m | ≥ 1.0° (spec §2, FX-UI-02) | code | 23 px minimum in `Ui2ExploreBuilder` | [CC] |
| UX-2 | S1 | Comfort | Place switch animates the rig forward | no camera motion without input (spec §8) | desktop run | fade instead; honour reduced motion | [CC] |
| UX-3 | S3 | Feedback | Compare button has no hover sound | pressed = click sound (spec §7) | desktop run | add the shared click | [CC] |

**Passes worth noting.** <checks that were explicitly verified, with evidence type>

**Not checked.** <areas skipped and why>

**To close on the headset ([TERM]).**
- <run sheet row or fixture> — <what to look at>, e.g. "C1 + R5-P6-02: measure caption height from a 2048 px screenshot"
- FX-STEREO-01 if the change touched shaders or canvases that render per eye
~~~

The examples in the table are illustrations of the format, not findings about the current app.

Severity counts go in the first line of any summary message: `S1: 0 · S2: 2 · S3: 1 · S4: 0`.

---
*Modified from meta-quest/agentic-tools (Apache-2.0) for Cosmic Simulation XR, 6 Dec 2026; see ../LICENSE-APACHE-2.0.txt.*
