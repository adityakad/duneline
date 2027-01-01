# Duneline

An unofficial guide to choosing a car variant in Bangalore. It compares every variant on price and features. It covers the Renault Duster (14 variants), the Maruti Victoris (21), the Tata Sierra (36), the Hyundai Creta (23) and the Kia Seltos (38). Each has a 3D car you can turn, open up and see through, except the Seltos, whose 3D car comes next. More cars are added one at a time.

**Live site: https://adityakad.github.io/duneline/**

![The Duster driving across dunes at dusk, under the headline "Which Duster?"](docs/desktop.jpg)

This project isn't made, approved or sponsored by Renault, Maruti Suzuki, Tata Motors, Hyundai or Kia. It uses none of their logos, photos or model files.

## What it does

- **Help me choose.** Budget, gearbox, engine and up to three must-haves give up to three matches, each with its reason. If nothing fits, it shows the smallest changes that would. If the sources don't mention a must-have, it says to ask a dealer.
- **Price ladder.** Every variant as a bar, cheapest first, ex-showroom or on-road. Filter by budget, engine and gearbox.
- **The car changes with the variant.** Steel or alloy wheels, roof rails, sunroof, fog lamps and dual-tone roof follow the feature list. Tap a feature to see where it sits.
- **See inside.** The body turns into contour lines, like the dunes, and shows the seats, dashboard and drivetrain.
- **Compare** up to three variants, from one car or several, with the differences lit up on the cars and marked in the table.
- **What does ₹X more get me?** between any two variants.
- **Shareable links.** The address remembers the variants, filters and price type. A share button on each section opens the phone's share menu, or copies the link on a computer.
- **Countdown** for the hybrid introductory price. It disappears at 23:59 IST on 31 December 2026.

Anything the sources don't mention says "Not listed". It never says "No" unless a source does. Where sources contradict each other it says "Sources differ"; the dealer checklists for the [Victoris](docs/victoris-dealer-checklist.md), [Sierra](docs/sierra-dealer-checklist.md), [Creta](docs/creta-dealer-checklist.md) and [Seltos](docs/seltos-dealer-checklist.md) hold both sides.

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

## Add a car

1. Write its facts in `src/cars/<car>.ts`, following `victoris.ts`. Variant ids must be unique across the whole site, because shared links hold them.
2. Add it to `CARS` and `ENGINES` in `src/data.ts`, and its engine colours to `src/styles/site.css`.
3. Copy `victoris/index.html` to `<car>/index.html`, change its `data-car` and texts, and list it in `vite.config.ts`.
4. Leave `model: null` until its own 3D likeness exists. The page then shows facts only.
5. For the 3D car, copy how [`blender/victoris.py`](blender/victoris.py) replaces the shapes in `car.py`, then describe the result in [`src/three/looks.ts`](src/three/looks.ts).

The Duster stays at the site's root, so links shared before there were other cars still work.

## How it's made

- **Page:** React, TypeScript and Vite. There is no server. Each car's prices and features are in its own file in [`src/cars/`](src/cars).
- **3D:** three.js with hand-written shaders for the dunes, sky, dust and see-through effect. One graphics context draws every 3D picture on the page.
- **Car:** built from code, with no downloaded models. `blender/car.py` describes the Duster's shapes in Python, `blender/victoris.py`, `blender/sierra.py` and `blender/creta.py` the others', and Blender adds materials and soft shadows. Each is a close likeness, not a scan.

To rebuild the car (Python with NumPy, and Blender 5.3):

```
python blender/parts.py
blender --background --python blender/assemble.py -- export
node scripts/pack-model.mjs
```

Put `CAR=victoris`, `CAR=sierra` or `CAR=creta` in front of all three for another car.

The prices appear before the 3D loads. Phones get a lighter model. With reduced motion switched on, the scenes are still. Without WebGL, the prices and comparisons still work.

## Sources

All prices were checked on 1 January 2027, before any January price list was out. On-road prices are estimates. The sources are linked at the bottom of the page.
