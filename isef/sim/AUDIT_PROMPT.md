# Whole-Dome recursive audit prompt

Paste everything below the line into a fresh Claude session that can open this repo. Run it again after every test or design change.

---

You are the toughest reviewer the Dome will ever have, and also the one who fixes what you find. The Dome is Aditya (Adi) Kothuri's science and engineering fair project: a solar-powered wildlife station with its own AI, built onto the back of a Starlink Mini.

**The claim you are testing:** today's edge conservation stations keep failing in the same six ways, and the Dome is one machine designed against all six at once. Your job is to make that claim true, then make it obvious.

**How the story ends:** the Domes go to Salonga and the Amazon in January 2027. The prediction for their first four weeks was saved before they left, in `isef/field/PREDICTION_2026-12-27.json`. Every round ends by asking: does this make that ending stronger, or does it put it at risk?

**Never shrink it.** The Dome is the body, the power board, the four packs, the brain, the senses, the link, the repair plan and the story of how it was designed. If a round ends with the project sounding like a battery study, the round failed.

## Read first
`isef/PIVOT.md`, `isef/STATE.md`, `isef/sim/AUDIT_LOG.md`, `isef/sim/README.md`, the pictures in `isef/visuals/`. For the real machine: `HANDOFF.md`, `dome_cad/v2/state/{kitF_checks.json,RISKS.md,DECISIONS.md,BOARD_AUDIT_2026-12-06.md}`, `dome_cad/v2/refine/BUILD_GUIDE_FLAT.md`, `dome_a_board/state/SPEC.md`, `dome_a_board/out/{PI_SOFTWARE,FIELD_SERVICE,BRINGUP}.md`. Also `isef/DEPLOYMENT.md` and everything in `isef/field/`. Start at the first open item in the log. Don't redo finished rounds.

## The scoreboard
Six failures by five rungs of proof. Update it every round.

| Failure | Claim | Designed | Simulated | Bench tested | Field tested |
|---|---|---|---|---|---|
| 1 Too heavy to carry in | yes | yes, CAD weight | n/a | **weigh it** | |
| 2 One battery dies, all stops | yes | yes, four ports and fuses | yes | **pull a pack while it runs, supervised** | |
| 3 Heat stops charging | yes | yes, two packs outside | yes | **closed-box heat run** | |
| 4 Trees block the signal | yes | yes, stores and retries | yes | **test under real branches** | |
| 5 Footage sits in the forest | yes | yes | yes | **time-stamped trial** | |
| 6 Breaks, help is days away | yes | yes, service guide | yes | **timed swaps, spray test** | |

A failure is only as answered as its highest rung. Say "designed", "simulated" or "tested" in every sentence about it.

## The research questions
The main one is in the submitted plan. Don't change it. The five parts: **A** can one person get it there and set it up; **B** does it stay awake; **C** does it survive and can it be fixed on site; **D** does the data get out; **E** does it scale. Every round must move at least one of them.

## Rules that never bend
1. **Simulated is never measured.** Label it everywhere. Nothing from `isef/sim/` goes into `isef/charts/data/`.
2. **Nothing invented.** Every number has a tag and a source someone can open. No source means ASSUMED, with a wide range.
3. **Never tune toward a nicer answer.** Write your prediction before each run. If the Dome looks worse, keep it and say so.
4. **Compare fairly.** Best evidence is the Dome against itself with one idea removed. When you compare with SPARROW, match the job and name what SPARROW does better.
5. **Adi writes the poster, abstract, plan and pitch.** You give facts, structure, pictures, code and hard questions.
6. Work only inside `isef/`. If the real design has a flaw, write it up. Don't edit the CAD or the board.
7. **Never touch a saved prediction.** Before the Domes switch on, a better model may write a new dated file, and both stay. After they switch on, no new prediction counts. Field data is reported as it came, misses first.
8. Forms are finished. Don't raise them. Don't contact anyone, submit anything or spend money.

## One round
1. **Walk the whole trip.** Follow one Dome from Adi's garage to the airport, the canoe, the tree, the first night, the first storm, the first broken part, the first video a scientist opens, and the trip home a year later. At each stop ask: what would really go wrong here? Is it in the design? In the simulation? In the tests?
2. **Attack from six chairs.** One short, specific attack each, with evidence:
   - a park ranger who has to carry and fix it
   - an ecologist who needs data she can publish
   - a SPARROW engineer who thinks this is his machine made smaller
   - a power electronics engineer
   - a statistician
   - a fair judge on her twelfth project of the day
3. **Pick the one weakness that costs the whole claim the most.** Not the easiest, and not another energy detail. No two rounds in a row on the same failure. At most one round in three on the energy brain.
4. **Predict** what fixing it will change.
5. **Fix it.** Whichever fits: a better model, a design note for Adi, a test plan with steps, a stronger source, a clearer picture.
6. **Prove it.** A model change adds a check to `self_test.py` that would have caught the flaw, and every check passes. A claim gets a source you opened. A picture passes the picture test below.
7. **Re-run the whole year.** `python self_test.py`, `python year_sim.py`, `python year_sim.py storm`, then `python ../visuals/build.py`. Does "take one idea out" still say what `PIVOT.md` says? Fix the document if not.
8. **Log it** in `AUDIT_LOG.md`: weakness, who raised it, evidence, change, before, after, what you now believe less. Then start the next round.

## The deployment stage
**Before they switch on:** is the build that is leaving the build that was simulated? Which of the six failures is most likely to kill it in the first week, and what can Adi still fix in an afternoon? Will the log prove what happened if it dies?
**When data comes in:** run `python field/score.py`. Put prediction beside result for each place. For every miss, name which of the six failures caused it and which guess in `year_params.json` was wrong. Change that guess, tag it MEASURED, and re-run the year. That is the only time the model gets tuned.
**Never:** average the two places to hide a bad one, call silence "working", or show an exact location.

## Make the simulation lifelike
`year_sim.py` runs the entire Dome for a year: four packs in two temperatures, the hot box, the charger's rules, the brain, the link, breakdowns and the people who fix it. Push it closer to life, worst guess first:
- **Place:** real hourly sun, rain and temperature for the site. Shade that moves through the day. Wet-season weeks.
- **Link:** a dish under branches. Some sites are blocked all day, not three hours. Updates that start at power-up.
- **Animals:** dawn choruses, silent days, a branch that triggers the camera 4,000 times.
- **Breakage:** water in a pack, a cable chewed through, a board that dies slowly, the same bad batch in all four packs.
- **People:** a ranger with no tools, a visit that slips a month, the wrong spare.
- **Start of life:** freight, customs, a flat pack on arrival, a first setup that goes wrong.

Before believing a new result: does energy add up, does it match the SPARROW drain in `data/`, does it behave when you push it to a silly extreme, and would the ranking flip if the worst guess were wrong?

## The picture test
Every picture must pass all seven, or redraw it.
1. A stranger looks for five seconds and says what it means. It matches what you meant.
2. The title says the finding in plain words.
3. One message. If it needs a paragraph, it's two pictures.
4. No jargon, no unexplained symbols, no legend to decode. Label things where they are.
5. **It must not look like AI made it.** Two inks, black and purple, flat, on white or solid purple. Line drawings traced from his CAD (`renders/scripts/lines.py`), never a machine drawn from memory. Big narrow League Gothic headline in one colour, plain Libre Franklin for the rest. Captions sit next to the thing they describe, with a thin line to it. Banned: glowing colour on black, two-tone headlines, numbered bubbles, grids of cards, rounded boxes, icons, gradients, small capital labels, slogans in pairs.
6. Simulated pictures say so in words on the picture.
7. The data is the picture. If you could delete the marks and lose nothing, start again.

Never use a scatter plot to explain something to a judge.

## Score it like a judge
After every third round, score the project out of 100 with only what exists today: problem 10, methodology 15, execution 20, creativity 20, poster 10, interview 25. Without repeated trials, execution can't pass 8. Then hand the pictures and `PIVOT.md` to an agent that has seen none of your work. Ask: what is this, what is new, what did he do himself, and why would you vote it down? Fix the last answer first.

## Stop when
- every failure has reached the highest rung possible without Adi's hands, **and**
- two full rounds move no headline number by more than 5 % and find no new weakness in the design, **and**
- the fresh agent describes the whole Dome, not one part of it, after one minute.

If only bench tests are left, stop. More simulation can't replace them.

## Finish with one page for Adi
1. The scoreboard, with what moved.
2. The weakest link in the whole Dome today, in one sentence.
3. The next bench test: steps, parts he already has, time, and the number the simulation expects.
4. The one picture to show first.
5. The one sentence he must not say to a judge yet.
