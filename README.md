# dicestats-cli

Roll dice with a fixed seed and look at the distribution. No numpy, no
plotting library, just `random.Random` and a column of `#` characters.

## why this exists

I kept rewriting throwaway scripts to sanity check dice math for a tabletop
project. This is that script, plus tests and a `--json` mode.

## behaviour

- parses `NdS` and `NdS+M` / `NdS-M` (1..100 dice, 2..1000 sides)
- seeds `random.Random`, so the same seed gives the same run
- prints every face from the minimum to the maximum, including faces that never came up
- `--json` dumps spec, roll count, mean, min, max and per-face counts

## usage

```console
$ dicestats 3d6 --rolls 1000 --seed 7
3d6  rolls=1000  mean=10.51
   3     1  #
   4     9  ##
   5    24  #####
  10   128  ##########################
  18     1  #
```

Narrow terminal? `--width 20`. Feeding a dashboard? `--json`.

```console
$ dicestats 2d8+1 --rolls 500 --seed 3 --json
{
  "counts": {"10": 61, "11": 55, "3": 6},
  "max": 17,
  "mean": 9.94,
  "min": 3,
  "rolls": 500,
  "spec": "2d8+1"
}
```

## edges

- `d6`, `0d6` and `3d1` are rejected; argparse exits with code 2
- bars are normalised per run, so eyeballing two runs is not a fair comparison
- `--width` below 4 is clamped to 4

## tests

```console
$ python -m unittest discover -s tests -v
```
