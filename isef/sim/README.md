# The Dome simulator

**Everything in this folder is SIMULATED or MODELED. None of it is a measurement.** The one measured file is `data/sparrow_discharge_tail.csv`: the end of Adi's SPARROW battery drain, read off his dashboard screenshot to about 0.01 V.

## Run it
```
pip install numpy matplotlib
python self_test.py       # is the arithmetic right?
python sparrow_life.py    # how long a SPARROW lasts with no sun
python dome_sim.py        # every mode, every battery setup, no sun
python year_sim.py        # the whole Dome for a year, then with one idea removed at a time
python year_sim.py storm  # a week without sun
python predict_deployment.py  # the first four weeks in Salonga and the Amazon, saved with a date and a fingerprint
python year_sim.py stripes    # one example year per version, for the picture
python explore.py         # the hard questions, about 4 minutes (or: python explore.py storm)
python ../visuals/build.py  # the pictures (needs Google Chrome)
```
Results go to `out/`, except the deployment prediction, which goes to `../field/`. When the Domes report, `python ../field/score.py` checks it. Change numbers in `params.json`, never in the code.

## How it works
It moves through time one minute at a time and follows the battery, the computer, the dish, the satellite link and every single recording. Nobody knows the exact value of many numbers yet, so it builds 200 possible Domes, each with its own believable values, and runs all of them. That is where the spread in each answer comes from. Every mode gets the same recordings and the same 200 Domes.

## The three modes
| Mode | What it does |
|---|---|
| continuous | computer and dish on all the time |
| scheduled | wakes every 2 hours, dish on for a fixed 20 minutes |
| energy-aware, battery steps | wakes less often as the battery drops, turns the dish off as soon as the queue is empty, stops using the dish at 10 % |
| energy-aware, daily budget | if the battery gained over the last day, sends often; if it lost, stretches what is left over 7 days |

Both energy-aware rules in `params.json` are **placeholders**. The 20 % and 10 % steps come from your own `SPEC.md`. The hours are a starting point for you to change.

## Two simulators
- `year_sim.py` is the whole Dome: four separate packs, box heat, breakdowns, repair trips, weather, the link. **Use this one.** Its extra inputs are in `year_params.json`.
- `dome_sim.py` and `explore.py` are the close-up of one power question with no sun. They treat the four packs as one, so their storm result is too kind. The old charts from `plots.py` are retired.

## Words to be careful with
- **Delivers for:** hours until the last recording gets out. This is the honest number.
- **Alive:** hours until the battery is empty. An energy-aware Dome stays switched on for days after it stops sending, so this number flatters it. Don't quote it.

## Replace guesses with tests
`out/SIMULATED_what_matters.csv` ranks which unknown number moves the answer most. Measure from the top. Then put your value in `params.json`, change the tag to MEASURED and name the raw file.

## What it leaves out
- A dish that is blocked for days, not hours.
- Four packs from one bad batch failing together.
- Recordings come evenly, one every 10 minutes. Animals don't.
- Updates that start at power-up, and failed dish starts.

`AUDIT_PROMPT.md` is there to hunt these down.
