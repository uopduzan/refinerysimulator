# Refinery Simulator

A factory-building game about running an oil refinery. Design the plant on a blueprint, then walk
through it at full size. Buy crude, pipe units together, and blend fuels that meet the specification.
Planned for Steam.

![The blueprint view](docs/images/complex-refinery.png)

![The same plant on site](docs/images/on-site-day.png)

## Play the prototype

You need Node.js 22 or newer.

```bash
npm install
```

```bash
npm run dev
```

Open the address it prints. `npm run build` makes one file, `dist/index.html`, that opens in any
browser with WebGL2.

| Control | Action |
|---|---|
| Click an orange arrow, then a blue one | Connect an output to an input |
| Drag, or W A S D | Move the view |
| Wheel | Zoom |
| R | Rotate a unit before placing it |
| Right-click or Esc | Cancel |
| Shift-click | Keep placing the same unit, or keep connecting from the same output |
| Del | Remove the selected unit or pipe |
| V | X-ray view |
| Space | Pause |
| F | Finances |
| Tab | Switch between the blueprint and the site |

On site: W A S D to walk, Shift to run, Space to jump, E to climb or open controls, C for first or third person.
Hold E beside a leak or a stuck valve to fix it. Picture quality and sound are in the menu.

## Test

```bash
npm test
```

```bash
npm run build && npm run test:browser
```

The browser test needs Playwright with Chromium, which is not in `package.json`.

## Documents

- [Design and technical plan](docs/DESIGN.md)
- [Unreal test plan](docs/UNREAL-TEST.md)
- [Prototype notes and playtest questions](docs/PROTOTYPE.md)
- [The first blueprint model, frozen](prototypes/blueprint-v1/README.md)
- [Refining facts and numbers](docs/DOMAIN.md)
