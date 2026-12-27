# Audit log

Rounds follow `AUDIT_PROMPT.md`. Newest at the bottom. All numbers are SIMULATED, full kit, no sun, unless said.

| Round | Flaw found | Change | Before | After |
|---|---|---|---|---|
| 1, 27 Dec 2026 | "Alive" counted days when the battery was too low to use the dish, so nothing was sent | The headline is now the hour of the last delivery. A self-test guards it | energy-aware: 144 h alive | 90 h delivering |
| 2, 27 Dec 2026 | A Dome that went dark and later sent an old pile got full credit | Sun and storm runs count recordings that arrive the same day | always-on with 5 % sun: 94 % delivered | 47 % the same day |
| 3, 27 Dec 2026 | The fixed schedule was a weak opponent: one setting, picked by us | Compared with 42 schedules | battery-step rule looked twice as good | it ties with a 3 h timer that stops when the queue is empty (95 against 93 h) |
| 4, 27 Dec 2026 | A steady battery can't show what being energy-aware is for | Added a storm and a daily-budget rule. Its values (7 days, 1.5 h) were set before the first run | battery-step rule: 77 % go dark | budget rule: 0 of 60 go dark |
| 5, 27 Dec 2026 | The dish search time is a guess from reviews | Pushed from 2 to 15 min | 2 h clock: 107 h | 32 h. Budget rule: 197 to 170 h. **Biggest unknown. Needs the bench** |
| 6, 27 Dec 2026 | Would three real runs per mode show anything? | 20,000 random picks of three | | Energy per recording: ranking right every time. Delay between the two timed modes: never clear |

| 7, 27 Dec 2026, whole Dome | The audit had shrunk to the battery. It said nothing about carrying, heat, breakage or repair | New `year_sim.py`: the entire Dome for a year, then the same year with one idea removed | | Whole Dome: 5 dark days, 97 % same day. With none of its ideas: 287 and 17 % |
| 8, 27 Dec 2026, packs | Four packs were treated as one. On the real board the side packs charge only while the computer is awake, and the inside packs stop at 45 C | Four separate packs, two temperatures, the board's real charging rules | storm: 0 of 60 went dark | **14 of 100 do. The earlier claim was too rosy. Don't use it** |
| 9, 27 Dec 2026, bookkeeping | A self-test found energy going missing right after a repair | Fixed the order of steps | up to 96 Wh off | under 0.001 Wh |
| 10, 27 Dec 2026, sources | Gabon and Salonga numbers came second-hand | Opened the preprint, the park's page, the Mongabay interview and the tracker study | UNVERIFIED | Confirmed. The insect-station number is still second-hand |
| 11, 27 Dec 2026, pictures | Adi said the pictures looked AI-made. He was right: glow on black, numbered bubbles, a grid of cards, two-tone titles | Redrawn as two-ink line drawings traced from the CAD. Rule 5 of the picture test rewritten | five pictures | six, with the deployment last |
| 12, 27 Dec 2026, ending | The story stopped at a simulation | Four-week predictions for Salonga and the Amazon, saved with a fingerprint before they leave, a field log format and a scorer | no ending | same day 96 % or more, 12 % chance something breaks. **Untested** |

**Still open, worst first**
0. Is the build that leaves the one that was simulated? On file, the main box wasn't printed and the board wasn't ordered.
1. The dish under trees. A reviewer could not connect one under any tree. The model may be far too kind.
2. Dish search time and power. Bench test.
3. Box heat was never measured. The repo's own estimates range from 0.32 to 0.56 W per degree.
4. Real shade and sun at a site.
5. One board and one computer: no backup.
6. All four packs from the same batch could fail together. The model treats them as independent.
7. SPARROW battery: 50 or 100 Ah?
8. Weight, setup time, cost and water sealing have no measurement at all.
9. The fresh-eyes critic has not run yet.
