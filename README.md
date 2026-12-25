# Refinery Simulator

A factory-building game about running an oil refinery, seen from above. Buy crude, place units,
pipe them together, and blend fuels that meet the specification. Planned for Steam.

![A complex refinery in the prototype](docs/images/complex-refinery.png)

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

## Test

```bash
npm test
```

```bash
npm run build && npm run test:browser
```

The browser test needs Playwright with Chromium, which is not in `package.json`.

## Look at the detailed units

```bash
npm run viewer
```

## Documents

- [Design and technical plan](docs/DESIGN.md)
- [Prototype notes and playtest questions](docs/PROTOTYPE.md)
- [How the 3D units are made](docs/MODELS.md)
- [Refining facts and numbers](docs/DOMAIN.md)
