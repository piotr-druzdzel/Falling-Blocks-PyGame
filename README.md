# Falling Blocks

**A small arcade game in Python: blue blocks fall, faster and faster, and you dodge them. If you get tired, the autopilot takes over.**

![The autopilot moves the orange block left and right between falling blue blocks while the score rises.](images/autopilot.gif)

## Play

```bash
pip install -r requirements.txt
python falling_blocks.py            # arrow keys to move, Esc to quit
python falling_blocks.py --demo     # watch the autopilot
```

Every block that leaves the screen is worth a point. The speed starts at 10 pixels per frame and rises by 2 for every 20 points, up to 30.

## How good is the autopilot?

It looks at three columns, its own and the two next to it, and moves to the one whose next block is farthest away. That simple rule goes a long way: 500 games of up to 5,000 frames each (just under three minutes at 30 frames per second), without a screen.

| Player | Median score | Best score | Still alive after 5,000 frames |
|:--|--:|--:|--:|
| Random moves | 1 | 30 | 0 of 500 |
| Standing still | 8.5 | 110 | 0 of 500 |
| **Autopilot** | **497** | **570** | **481 of 500** |

## How it is built

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 260, "minNodeWidth": 50, "rankSpacing": 30, "nodeSpacing": 30, "diagramPadding": 10}}}%%
flowchart LR
    K["Keyboard"] --> M["move"]
    A["Autopilot"] --> M
    M --> G["Game<br/>rules only, no drawing"]
    G --> D["draw<br/>pygame window"]
    G --> T["tests and<br/>simulated games"]
    D & T ~~~ pad["...................."]:::pad
    classDef pad fill:none,stroke:none,color:transparent
```

The rules live in one small class that knows nothing about the screen. The same class runs the game window, the autopilot, the 500 simulated games and the tests (`python -m pytest`).
