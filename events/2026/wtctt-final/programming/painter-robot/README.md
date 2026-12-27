# Painter Robot

> **Practice version.** The code is new: Claude (AI) wrote it after the competition. It is not the code used in the final.

## Metadata

- Event: Women Thailand Cyber Top Talent 2026, final
- Category: Programming
- Status: Practice version, written after the event
- Files: [`solve.py`](solve.py), [`sample.txt`](sample.txt) (a small drawing to try)

## Problem Summary

You get a text file with 10,217 commands for a drawing robot, and the finished drawing shows the flag.

| Command | What it does |
| --- | --- |
| `PEN DOWN` | Fill the current square and every square the robot passes |
| `PEN UP` | Move without filling any squares |
| `PEN ERASE` | Clear the current square and every square the robot passes |
| `U 3`, `D 3`, `L 3`, `R 3` | Move 3 squares up, down, left, or right |

## TL;DR

Follow the commands and remember which squares have ink. The most important command is `PEN ERASE`, because extra lines hide the flag if you ignore it. At the end, print `#` for every square that still has ink.

## Words You Need

- **Coordinates:** two numbers that describe a position. Here, `x` counts to the right and `y` counts down.
- **Set:** a Python collection that keeps each item only once, which makes it a good way to store the squares that have ink.

## Steps

### 1. Start at (0, 0) with the pen up

The script remembers three things: the position of the robot, the pen mode, and an empty set called `ink`.

### 2. Visit every square on the way

`R 3` passes over three squares, not one. The script lists all of them, because each individual square can receive ink or lose it. The square under the robot counts too, so it is filled or cleared as soon as the pen changes, before the robot moves.

### 3. Do what the pen says

With `DOWN`, the script adds the squares to `ink`, and with `ERASE`, it removes them. With `UP`, nothing changes. The order is important, because the robot can draw, erase, and draw again in the same place.

Here is a small example. The robot draws ten squares, then goes back and clears five of them: the current square and four more.

```text
PEN DOWN,  R 9    ##########
PEN ERASE, L 4    #####
```

The real drawing works the same way. In the first half, the robot draws the letters and many extra lines that hide them. In the second half, it only erases, so the extra lines disappear and the letters stay. The drawing has about 2,000 squares at its fullest, and only 469 at the end.

### 4. Print the drawing

Find the smallest and largest values of `x` and `y`. Then go through the drawing row by row, and print `#` for ink and a space for everything else.

### 5. Run it on the competition file

Put the competition file, `commands.txt`, next to the script and run it:

```text
$ python3 solve.py commands.txt
#   #  #####   ####  #####  #####   ###    ###    ###    ###     ##
#   #    #    #        #      #    #   #  #   #  #   #  #       #
#   #    #    #        #      #        #  #  ##      #  #       #
# # #    #    #        #      #      ##   # # #    ##   ####   #
# # #    #    #        #      #     #     ##  #   #     #   #   #
## ##    #    #        #      #    #      #   #  #      #   #   #
#   #    #     ####    #      #    #####   ###   #####   ###     ##



       ####                     #            #
           #                    #           ##
####       #  ####           ####  # ##    # #   #   #   ####
#   #   ###   #   #         #   #  ##  #  #  #   #   #  #
#   #      #  #   #         #   #  #      #####  # # #   ###
#   #      #  #   #         #   #  #         #   # # #      #
####   ####   #   #  #####   ####  #         #    # #   ####   #####
#
#

       #         #    #
       #        ##    #
#   #  ####    # #   ####
#   #  #   #  #  #    #
# # #  #   #  #####   #
# # #  #   #     #    #  #
 # #   #   #     #     ##   #####



####             #          ####
    #           ##              #
    #  # ##    # #    ####      #  # ##
 ###   ##  #  #  #   #       ###   ##  #
    #  #      #####   ###       #  #
    #  #         #       #      #  #
####   #         #   ####   ####   #      #####



#        #        #  ####           ##
#       ##        #      #            #
####     #     ####      #   ####     #
#   #    #    #   #   ###   #          #
#   #    #    #   #      #   ###      #
#   #    #    #   #      #      #     #
#   #   ###    ####  ####   ####    ##
```

## Try It

`sample.txt` is a small drawing made for this page. The robot draws a line that is too long, then erases the extra part:

```text
$ python3 solve.py sample.txt
#   #  ###
#   #   #
#####   #
#   #   #
#   #  ###
```

## Flag

`WTCTT2026{p3n_dr4ws_wh4t_3r4s3r_h1d3s}`

The new script draws this flag from the competition file, which belongs to the organizers and is not included here.

## Takeaway

Read every type of command before you write any code. In this challenge, everything depends on one small command, `ERASE`.
