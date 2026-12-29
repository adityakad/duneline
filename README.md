# Duneline

An unofficial guide to the new Renault Duster for buyers in Bangalore. It compares all 14 variants on price and features, and shows each one on a 3D car you can turn, open up and see through.

**Live site: https://adityakad.github.io/duneline/**

![The Duster driving across dunes at dusk, under the headline "Which Duster?"](docs/desktop.jpg)

This project isn't made, approved or sponsored by Renault. It uses no Renault logo, photos or model files.

## What it does

- **Help me choose.** Budget, gearbox, engine and up to three must-haves give up to three matches, each with its reason. If nothing fits, it shows the smallest changes that would. If the sources don't mention a must-have, it says to ask a dealer.
- **Price ladder.** Every variant as a bar, cheapest first, ex-showroom or on-road. Filter by budget, engine and gearbox.
- **The car changes with the variant.** Steel or alloy wheels, roof rails, sunroof, fog lamps and dual-tone roof follow the feature list. Tap a feature to see where it sits.
- **See inside.** The body turns into contour lines, like the dunes, and shows the seats, dashboard and drivetrain.
- **Compare** up to three variants, with the differences lit up on the cars and marked in the table.
- **What does ₹X more get me?** between any two variants.
- **Shareable links.** The address remembers the variants, filters and price type. A share button on each section opens the phone's share menu, or copies the link on a computer.
- **Countdown** for the hybrid introductory price. It disappears at 23:59 IST on 31 December 2026.

Anything the sources don't mention says "Not listed". It never says "No" unless a source does.

## Run it

You need Node 20 or newer.

```
npm install
npm run dev      # http://localhost:5178
npm test         # checks prices, features and the offer's end
npm run build    # writes the finished site to dist/
```

Every push to `main` runs the tests, then builds and publishes the site to GitHub Pages.

To see the page on another date while developing, open `http://localhost:5178/?now=2027-01-01T00:00`.

## How it's made

- **Page:** React, TypeScript and Vite. There is no server. All prices and features are in [`src/data.ts`](src/data.ts).
- **3D:** three.js with hand-written shaders for the dunes, sky, dust and see-through effect. One graphics context draws every 3D picture on the page.
- **Car:** built from code, with no downloaded models. `blender/car.py` describes its shapes in Python, and Blender adds materials and soft shadows. It is a close likeness, not a scan.

To rebuild the car (Python with NumPy, and Blender 5.3):

```
python blender/parts.py
blender --background --python blender/assemble.py -- export
node scripts/pack-model.mjs
```

The prices appear before the 3D loads. Phones get a lighter model. With reduced motion switched on, the scenes are still. Without WebGL, the prices and comparisons still work.

## Sources

Prices were checked on 24 December 2026, and on-road prices are estimates. The sources are linked at the bottom of the page.
