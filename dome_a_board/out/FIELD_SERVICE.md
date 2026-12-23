# Dome A field service (rewritten 15 Dec 2026, field audit M7)

For whoever opens a station on site. You need a multimeter, spare fuses and a screwdriver. The board has no status lights: check the station through the Pi's dashboard and Starlink.

## What plugs where
Every cable has a printed tag and a coloured band, and the board has the same words printed beside each socket. **Plug like to like. Never plug an untagged cable.** The A1 / A2 plugs fit each other's sockets, and so do the two dock plugs, so the tag is the only thing that stops a swap.

| Socket | Cable tag | Band | Fuse |
|---|---|---|---|
| J301 + J101 | A1 PACK + A1 NTC | blue | F301 |
| J321 + J102 | A2 PACK + A2 NTC | yellow | F321 |
| J401 + J402 | DOCK R + DOCK R NTC | green | F401 |
| J431 + J432 | DOCK L + DOCK L NTC | white | F431 |
| J201 | PV IN | none | F201 (soldered, not replaceable) |
| J1201 | STARLINK | none | none |
| J1001 | PI | none | none |
| J1401, J1402, J1701 | AUDIOMOTH, PI USB, BUTTON | none | none |

A pack whose NTC (temperature) plug is out never charges. Always plug both of its cables.

## Solar: never unplug in daylight
There is no solar switch. Unplug or plug the solar cable (J201 or the MC4 plugs) **only at dusk or at night, or with both panels fully covered.** A DC spark in sunlight burns the contacts.

## Unplug order, and plug-in order
- **Unplugging:** solar (dark or covered) first, then the docks, then A2, then A1.
- **Plugging in:** A1 first, then A2, then the docks, and solar last.

## Fuses (F301, F321, F401, F431)
- Each is a **10 A MINI blade fuse, Littelfuse 0297010.WXNV** (any 10 A MINI / ATM blade fuse fits the holder). It pushes into its holder by hand. Carry spares.
- **Symptom:** a pack or wing that never charges or discharges while the others do.
- **Check:** unplug that pack, pull its fuse and test it on the meter's beep. No beep means the fuse is blown: push in a spare.
- **A fuse that blows again:** the pack or its cable is faulty. Leave that pack out and run on the others.
- **F201 (solar input)** is soldered on. If the station gets no solar at all while the panels and the cable test good, swap the board.

## Station dead or Pi off
1. Press the panel power button (it reaches the Pi's J2 through the PI cable and a small 2-pin plug on the Pi; if pressing does nothing, check that plug is seated).
2. If nothing happens, unplug every pack and wing, wait 30 seconds and plug them back in (order above). The Pi starts by itself when the battery is above about 11.9 V.
3. If it still does not start, the battery is flat. Leave the station in sun: the A packs recharge first, and the Pi starts once they reach about 11.9 V. Wings charge only once the Pi is running.

## Swapping the board
1. Unplug everything in the order above.
2. Undo the board screws and lift the board out.
3. Move the four fuses to the new board.
4. Fit the new board and plug in, A1 first.
5. Check each cable tag against the printed word beside its socket before plugging it in.
