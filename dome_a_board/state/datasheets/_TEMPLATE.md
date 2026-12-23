# <PART> (<manufacturer>) : block <Bn>, <job on this board>

Source: `refs/datasheets/<file>.pdf`, document <number / revision / date> (text: `refs/datasheets/txt/<file>.txt`)
Every fact below carries its datasheet page as (p.N). Nothing here is from memory.

## 1. Package and ordering
Package name, package code, body size, pitch, pin count, exposed pad yes/no (p.N). Orderable part numbers and temperature grade (p.N).

## 2. Pin table (every pin, no gaps)
| Pin | Name | Type | Datasheet function (short, p.N) | Datasheet requirement (cap / resistor / pull / "do not float" / NC rule) | Planned connection on Dome A |
|---|---|---|---|---|---|

## 3. Absolute maximum ratings (p.N)
## 4. Recommended operating conditions (p.N)
## 5. Key electrical values we design with
Thresholds, references, K-factors, current limits, quiescent currents, RDS(on), default pin/register states at power-up. Each with min/typ/max and (p.N).

## 6. Default state at power-up / with enable low or floating
What the output does with EN low, EN floating, host absent (p.N). Internal pull-up/pull-down on EN and its value (p.N).

## 7. I2C (if any)
Address(es) and how selected (p.N). Registers Dome A must touch (p.N).

## 8. Reference schematic and design procedure
Which figure is the typical application (p.N), the component values TI/the maker uses, and the design equations with their numbers (p.N).

## 9. Layout guidelines (in the maker's priority order) (p.N)

## 10. Thermal (p.N)
RθJA etc., and power dissipation at our operating point if the datasheet gives the formula.

## 11. CONCERNS for Dome A
Numbered. Any rating our use gets close to or exceeds, any requirement that conflicts with section 1 of the SPEC, anything the datasheet leaves unclear. State the numbers. If none, say "none found" and what you checked.

## 12. NOT FOUND
Anything this template asks for that the datasheet does not state.
