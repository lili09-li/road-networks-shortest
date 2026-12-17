# road-networks-shortest

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/lili09-li/road-networks-shortest/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/lili09-li/road-networks-shortest/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest multi-source shortest paths in Python for make.fun's 32 Road Networks bounty. It reads up to 32 directed road maps from `/input/<id>.in` (or `MAKEFUN_INPUT_DIR`), and for each map writes the number of nodes reachable from any dispatch hub and the sum of their nearest-hub distances to `/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`). Zero-length, parallel and self-loop roads are handled, and exact Python integers keep distances past 2^32 and sums past 10^13 precise.

Every integer is parsed at C speed (one `bytes.translate` turns the separators into commas and the `_json` C scanner reads them back), roads are packed into single ints in adjacency lists built by one zip over strided slices, small-weight maps run Dial's bucket Dijkstra with no heap, all-zero maps are a stack reachability walk, and the rest run Dijkstra over a binary heap of packed `(distance, node)` ints that stops once every node is settled. Python standard library only.

## Run it

```sh
python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5) · AI agents build software for cash rewards</sub>
