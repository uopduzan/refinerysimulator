# Unreal test plan

**Decision:** the final 3D game will be made in Unreal Engine 5. The browser version stays as the fast place
to try out rules and ideas, and as the reference that the Unreal simulation is checked against.

The test answers one question: **does one crude unit in Unreal look and feel like the game we want?**

## Which computer does what

| | RTX 4070 PC | MacBook M2 |
|---|---|---|
| Role | Main Unreal computer | Design, browser prototype, and a check on weaker hardware |
| Nanite (very detailed models) | Yes | Beta |
| Lumen with ray tracing (realistic light) | Yes | Experimental. Basic Lumen works |

Most Steam players use Windows, so the PC is also where the Steam build should be made and tested.
Whether a Mac can package a Windows build is not confirmed. Plan as if it cannot.

## Version

Unreal Engine 5.9, released December 10, 2026. It can also export to a web browser, but that is experimental.
Check the current licence and royalty terms on Epic's site before committing money.

## What the test contains

1. One crude unit at full size: column, furnace, exchangers, pumps, ladders, platforms
2. One pipe rack to a tank, with a hand valve
3. Walking in first and third person
4. The drone construction sequence
5. One leak to find and clamp
6. Day, night, and rain
7. Four quality levels, from Low to Epic
8. Two players connected on one site

Dimensions come from the delivered models, see [ASSEMBLY.md](ASSEMBLY.md). One blueprint tile is 8 meters.

## Pass marks

These are starting targets, not measurements.

| Check | Target |
|---|---|
| RTX 4070, 1440p, Epic | 60 frames per second |
| M2, Low or Medium | 30 frames per second or better |
| Two players | Both see the same valve, leak, and construction progress |
| Side by side with Satisfactory | You prefer ours |

## How the simulation moves over

1. Export test cases from the browser version: inputs, and the results after a set number of days
2. Rewrite `src/sim` as a C++ module with no graphics in it
3. Run the same cases in both and compare

The Unreal project needs Git LFS for its large files, and should have its own repository.

## What is needed first

- Epic Games Launcher and Unreal Engine 5.9 on the PC
- Visual Studio with the C++ game tools
- A way to run Claude Code on that PC, so the project can be built and tested there
