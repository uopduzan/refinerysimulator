# Domain reference

Facts the simulation will be calibrated against. Page numbers are the printed pages.

- **L** = Leffler, *Petroleum Refining in Nontechnical Language*, 5th ed.: main source
- **P** = *Perry's Chemical Engineers' Handbook*, 8th ed.: equations and equipment limits
- **D** = Devereux, *Drilling Technology in Nontechnical Language*, 2nd ed.: background only

I read the main process, blending, and economics chapters of L. For P I located and sampled
relevant sections; for D I read the contents and searched for refining-related topics. Neither was read in full.

## Crude and distillation

- Typical cuts, °F (L17): butanes and lighter <90, gasoline 90-220, naphtha 220-315,
  kerosene 315-450, gas oil 450-800, residue >800
- API gravity = 141.5 / SG - 131.5 (L20). Higher means lighter
- Sweet is about 0.5% sulfur or less; sour is 1.5% or more (L23)
- Crude furnace outlet is about 750°F (L29). Uncontrolled cracking starts around 900°F (L41-42)
- Vacuum flasher runs at 25-40 mm Hg (L46)
- Raising the naphtha/kerosene cut point makes **both** products heavier (L35)
- High-acid crude corrodes equipment (L24); nickel and vanadium poison cat cracker catalyst (L23)

## Conversion units

| Unit | Typical figures | Source |
|---|---|---|
| Cat cracker | 900-1,100°F; volume out is about 116% of feed, 55% as gasoline | L70, L77 |
| Reformer | Reformate falls from 88% to 84% by weight, octane from 94 to 92, over a long run | L97 |
| Alkylation | 1 butylene + 1.2 isobutane gives about 1.7 alkylate, by volume | L85 |
| Hydrocracker | 550-750°F, 1,200-2,000 psi; 10-20% volume gain; runaway risk | L104-106 |
| Delayed coker | About 1,000°F; about 20% coke by weight; 48-hour paired-drum cycle | L115-117 |
| Claus sulfur plant | Recovers about 95% of the sulfur in H2S | L160 |

Ready-made gameplay details:
- Cat crackers yield better at night, because cold air is denser and burns off more coke (L78)
- The reformer is the first source of hydrogen, and storing hydrogen is impractical (L97, L156)
- Hydrotreating gasoline removes sulfur but lowers octane (L155)

## Blending

| Component | Vapor pressure (RVP, psi) | Octane (R+M)/2 |
|---|---|---|
| Normal butane | 52.0 | 92.5 |
| Reformate | 2.8 | 89 |
| Alkylate | 4.6 | 96.5 |
| Cat cracked gasoline | 4.4 | 85 |
| Hydrocrackate | 2.5 | 74 |

Source: L127, L133-134. Straight-average blending is the book's approximation. US road diesel is limited to
15 ppm sulfur (L154). Winter gasoline allows more butane than summer gasoline (L128).

## Economics

The book's illustrative refining margins, dollars per barrel (L193-194):

| | Medium crude | Heavy crude |
|---|---|---|
| Simple refinery | 4.75 | 0.50 |
| Complex refinery | 11.50 | 16.25 |

This is the campaign's progression in one table. When everyone builds conversion units, the heavy-crude
discount shrinks and the advantage fades (L195-196), which gives a natural late-game market cycle.

## Tests taken from the books

| Test | Expected | Status |
|---|---|---|
| Blend 200 MB/D of two crudes; find the gas oil end point that yields 20 MB/D from 525°F (L38-39) | 658°F | Recalculated; matches the book's answer |
| Butane needed to bring a 19,000 bbl blend to 9 psi (L127-128) | About 2,570 bbl; book prints 2,581 from rounded inputs | Method checked |
| Same blend, meeting 9 psi **and** 87 octane together | 3,573 bbl butane, 9,826 bbl alkylate | My solution; the book poses this but does not solve it |
| Refining margins in the table above | As shown | Arithmetic checked |

## Corrections to the source

Do not copy these from L without correcting them:
- **Reformer temperature.** L96 says about 500°F. Patents describing real units give roughly 850-1,000°F
  (500°**C** is about 930°F, so this is probably a unit slip)
- **Rotten-egg smell.** L158 attributes it to SO2. It belongs to H2S, as D also says
- **Ammonia** is NH3, not NH4 (L105, L152)
- **Tables 20-4 and 20-5** have crude names out of line with their numbers in the extracted text. Check the page before use

## Where to look in Perry's

- Shortcut column design (Fenske-Underwood-Gilliland): 13-25 onward
- Petroleum distillation and boiling curves: section 13, Figs. 13-102 to 13-109
- Tray flooding and weeping, for column limits: section 14
- Process control: section 8
- Process safety, hazard studies, and pressure relief: section 23
