# Playground

Small Python experiments that live alongside the extension. They have no
dependencies beyond the standard library and are unrelated to the extension
itself.

## `maze.py` — animated terminal maze

Watch a maze get carved by depth-first search, then solved by breadth-first
search with a rainbow wavefront.

```bash
python3 playground/maze.py                 # fill the terminal
python3 playground/maze.py -W 20 -H 10     # a small maze
python3 playground/maze.py --seed 42       # the same maze every time
python3 playground/maze.py --instant       # skip the animation
```

Shows off: DFS with an explicit stack, BFS with a deque, generators to step
through an algorithm, and ANSI escape codes for in-place redraws.

## `practices.py` — Python practice functions

Bite-sized exercises (palindromes, primes, Fibonacci, word frequency,
flattening nested lists, and more). Run it to see each function's output:

```bash
python3 playground/practices.py
```
