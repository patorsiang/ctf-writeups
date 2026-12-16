# DISKO 1

## Metadata

- Platform: CyLab Academy (Challenge Library)
- Category: Forensics
- Difficulty: Easy
- Status: Solved (F-track, no AI solving, hint level 0); accepted on CyLab
- Started: 2026-12-16 16:04
- Completed: 2026-12-16 16:14 (10 min, inside the 30 min box)
- Re-solve: not required (hint level 0)
- Files: `download/disko-1.dd.gz` (20 MB, not in git, so download it from the challenge page)
- Skills Learned: checking a file's type, reading a disk image without mounting it, searching every byte with `strings`

## Problem Summary

The challenge asks: "Can you find the flag in this disk image?" It gives one file, `disko-1.dd.gz`.

Source: [CyLab Academy: DISKO 1](https://learn.cylabacademy.org/library/505).

## First Observations

- `disko-1.dd.gz` is a gzip file that unpacks to a 50 MB `disko-1.dd`, which was first saved as `disko-1.dd.webp` until `file` showed that it is really a disk image, so the name can't be trusted.

```text
$ file disko-1.dd
disko-1.dd: DOS/MBR boot sector, code offset 0x58+2, OEM-ID "mkfs.fat", ...
            FAT (32 bit), sectors/FAT 788, serial number 0x241a4420, unlabeled
```

- It is a whole FAT32 disk, the kind of filesystem a USB stick uses, not one single file.

## Solve Log

1. Unpack the gzip, then run `file` to learn that it is a FAT32 disk image.
2. Don't mount it, because a downloaded disk image is untrusted. Read it with The Sleuth Kit instead.
3. `fls -r disko-1.dd` lists about 300 programs from a Linux `bin` folder (`bash`, `curl`, `grep` and so on), and none of the names looks like a flag.
4. That means the flag is not in a file **name**, so it must be in the **contents** somewhere on the disk.
5. A disk image is just one big file of bytes, so search all of it at once: `strings disko-1.dd | grep academy`.
6. My first search used `picoCTF`, but CyLab flags start with `academy`, so I searched for that instead.

```sh
strings disko-1.dd | grep academy
# academy{1t5_ju5t_4_5tr1n9_19d7626c}
```

The flag text itself says why this works: "it's just a string".

## Commands Explained

| Command | What it does |
| --- | --- |
| `file disko-1.dd` | Reads the first bytes and names the real file type, whatever the file name says. |
| `fls -r disko-1.dd` | Lists every file and folder in the disk image by name, going into every folder (`-r`). |
| `fls -r -d disko-1.dd` | Lists only the deleted files (`-d`). |
| `icat disko-1.dd <inode>` | Prints the contents of one file, picked by its inode number from `fls`. |
| `strings disko-1.dd` | Prints every run of readable characters anywhere in the file. |
| `\| grep academy` | Keeps only the lines that contain `academy`. |

`fls` reads the filesystem, which is the "table of contents" of the disk. `strings` ignores the filesystem and reads the raw bytes, so it also finds text in deleted files and in empty space.

## Which File Was the Flag In?

After the solve, I worked backwards from the `strings` hit to find the file that holds the flag. There are three ways to choose an inode for `icat`:

1. **By name:** `fls -r disko-1.dd | grep -i -E 'flag|secret|\.txt|\.png'` searches the names, but nothing matched here because the disk only holds normal Linux programs.
2. **Deleted files:** `fls -r -d disko-1.dd` lists them, and each line has an inode.
3. **Work back from `strings`**, which is the way that found it here:

```sh
strings -t d disko-1.dd | grep academy   # 29779344 academy{...}  (-t d = byte position)
echo $((29779344 / 512))                 # 58162  (sector size is 512, from fsstat)
ifind -d 58162 disko-1.dd                # 899665  (the inode that owns that sector)
ffind disko-1.dd 899665                  # /bin/kali-treecd
```

| Tool | What it does |
| --- | --- |
| `strings -t d` | Prints each string with its position in the image, counted in bytes. |
| `fsstat` | Shows the filesystem layout, such as the sector size (512 bytes here). |
| `ifind -d <sector>` | Finds the inode that owns a sector. |
| `ffind <inode>` | Turns an inode back into a file name. |
| `istat <inode>` | Shows a file's size and the sectors it uses. |

### The Flag Was in Slack Space

```sh
icat disko-1.dd 899665 | strings | grep academy      # nothing
icat -s disko-1.dd 899665 | strings | grep academy   # academy{...}
```

`istat disko-1.dd 899665` explains why plain `icat` misses it:

- The file is 1832 bytes long, but it uses 4 sectors on the disk (58159 to 58162), which is 2048 bytes of space.
- The last 216 bytes of that space are **slack space**, which is room the file owns but does not use, and the flag sits there.

Plain `icat` stops at the end of the file, while `icat -s` also prints the slack. `strings` on the whole image ignores files completely, which is why it found the flag straight away. I can't tell if the author put it there on purpose, or if that is just where the bytes landed.

## The Forensics Loop

Start with the cheapest and widest tool, and only move to slower and more targeted tools when it finds nothing.

```mermaid
flowchart TD
    A["file<br/>what is it?"] --> B{"packed?<br/>gzip / zip / tar"}
    B -- yes --> C["unpack it"] --> A
    B -- no --> D["strings | grep &lt;flag format&gt;"]
    D -- "found" --> F["flag"]
    D -- "nothing" --> E["fls -r / fls -r -d<br/>(mmls first if there are partitions)"]
    E --> G["icat &lt;inode&gt; &gt; out.bin"]
    G --> A
```

| Step | Use it when | Why it can fail |
| --- | --- | --- |
| `file` | Always first, on every file. | It never fails, but it may only say `data` when the file is damaged or encrypted. |
| `strings \| grep` | Second, on anything. | The flag is compressed (zip, docx), encoded (Base64, hex), stored as 2-byte text (use `strings -el`), drawn in an image, or split up. |
| `fls` and `icat` | When `strings` finds nothing, or the challenge mentions files, folders or deleted data. | The file was overwritten, so it needs a carving tool. |

Every file you pull out with `icat` goes back to `file` at the top of the loop, because most forensics challenges are made of layers.

## Hints Used

| Level | What Claude said | Counts? |
| --- | --- | --- |
| — | How to open a disk image without mounting it: `fls`, `fls -d` and `icat`. | No, tool help |
| — | The `!` commands run from `~/Dev/ctf-training`, so use the full path to the image. | No, tool help |
| — | The flag could be inside a file's contents rather than in a name, so search the whole image at once. | Borderline, recorded as 0 |

## Flag

```text
academy{1t5_ju5t_4_5tr1n9_19d7626c}
```

## Lessons Learned

- Run `file` first, because the file name or extension can be wrong.
- On a disk image, try `strings | grep <flag format>` before any filesystem tool.
- `fls` only shows names, and the flag can be in the contents, in a deleted file, or in empty space.
- Use the platform's own flag format when searching, which is `academy{` on CyLab.
- If `strings` finds a flag but `icat` does not, try `icat -s`, because the flag may be in slack space.
- Anything in `<angle brackets>` in a command is a placeholder, so replace the whole thing, brackets included.
- `cd` into the drill folder first, or use full paths, because a wrong folder cost two failed tries.
