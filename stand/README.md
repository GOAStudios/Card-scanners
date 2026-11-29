# GOA Card Scanner Stand

A printable light box for the Card Scanner app. Load up to 50 cards in the hopper at the top of the ramp. Push the top card off with a finger; it slides down onto a felt-lined stage, and the phone (lying face-up on top) photographs it.

![Section view](section_preview.png)

## How it avoids glare (holos, chromes, refractors)
- **The LEDs are low and to the sides.** Each strip is behind a translucent diffuser, under a roof. Light that bounces off the card at the mirror angle lands 8–11 mm *outside* the card's edge, so it can't hit the lens. This holds even when the lens is 20 mm off-center.
- **Overhead light is blocked.** Glare comes from light sources directly above the card. The hood blocks room light, and the phone plus two sliding shutters close off the camera window around the lens.
- **Dark ceiling.** The underside of the top deck sits right where any reflection would come from, so it must be black. Use matte black filament, or stick on black felt or paper.

## How it protects cards
- **Hopper:** holds up to 50 cards (about 20 mm sleeved) on a level floor with a 2 mm front lip, so the stack can't slide on its own. Always take the top card, so front/back order is kept. Finger gaps in the sides make loading easy.
- **Gentle drop:** the ramp is 22° with a 60 mm drop, and the bottom is rounded so the card eases onto the stage instead of nosing in.
- **Self-braking:** the felt on the stage slows the card down, so it should come to rest at or near the front bumper. A strip of foam or felt on the bumper catches anything that gets there.
- **Smooth ramp:** print the ramp on its side so the layer lines run in the direction the card travels. Don't put felt on the ramp, or cards won't slide.
- The channel is 70 mm wide, which fits raw and penny-sleeved cards. Toploaders won't fit.

## Parts
| File | Qty | Print notes |
|---|---|---|
| 1_base | 1 | Flat. White is fine. |
| 2_hood_170mm **or** 2_hood_130mm | 1 | Upright, no supports. Use 170 mm for most phones. Use 130 mm if your phone focuses close (bigger card in the frame = more detail). |
| 3_top_deck | 1 | Flat. Line the underside with black felt or paper unless printed in black. |
| 4_shutter | 2 | Flat. Dark colour. |
| 5_diffuser | 2 | Flat. **Translucent white**, 100% infill. |
| 6_ramp | 1 | On its side (outer wall face down), 10–15% infill. Needs a 256 mm bed (X2D or H2S), not the A1 Mini. Turn on ironing if your printer has it. |
| 8_hopper | 1 | On its side. Its tongue sits on the ramp's top landing, over two pegs. |
| 7_riser_30mm | 0–2 | Optional. Adds height if photos look blurry (phone can't focus that close). |

## Hardware (about $15)
- Black self-adhesive felt sheet: cut to about 69 × 109 mm for the stage, plus pieces for the deck underside.
- Thin foam or felt strip, about 3 mm, for the front face of the bumper.
- 5 V USB COB LED strip, 8 mm wide, neutral white (4000–5000 K), CRI 90+. Two pieces about 105 mm long, stuck to the inside of each housing's outer wall, about 20–30 mm up. Run the wires out the back of each housing and through the notches in the hood's back wall.
- Optional: four silicone bumper dots on the deck rails so the phone doesn't slide.

## Setup
1. Stick felt on the stage and foam on the bumper. Mount the LEDs and slide in the diffusers.
2. Set the hood on the base (the light housings locate it), then add the top deck. Push the ramp's tongue through the back slot onto the two pegs.
3. Lay the phone face-up with its main camera over the window. Slide the shutters in until they touch the camera bump.
4. Open the app, turn the LEDs on, and tap **Calibrate** with the stage empty. Keep the phone's flashlight **off**.

## Editing
`make_stand.py` generates every STL from the parameters at the top: heights, channel width, ramp angle, and so on. Run `python3 make_stand.py` to rebuild the files.
