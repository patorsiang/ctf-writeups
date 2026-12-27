# cat.jpg

> **Written after the competition, with Claude (AI).** This challenge was not solved during the final.

## Metadata

- Event: Women Thailand Cyber Top Talent 2026, final
- Category: Forensics (not confirmed)
- Status: Solved after the event, with steps shared by the challenge creator
- Files: `cat.jpg` is not included, because it belongs to the organizers

## Problem Summary

You get one picture, `cat.jpg`. The flag is hidden inside the file.

## TL;DR

A locked ZIP file is attached to the end of the picture. Its password is hidden in the picture's comment, written as Base64. The ZIP contains `meaw.jpg`, which is really another ZIP with the flag inside.

## Words You Need

- **`binwalk`:** a tool that finds files hidden inside other files.
- **JPEG comment:** a text note stored inside a picture file, which picture viewers normally do not show.
- **Base64:** a way to write data using only letters, numbers, and a few symbols. It is not encryption, so anyone can decode it.

## Steps

```mermaid
flowchart LR
    cat["cat.jpg"] --> comment["Comment in the picture"]
    cat --> locked["Locked ZIP at the end"]
    comment --> password["Password"]
    password --> meaw["meaw.jpg, really a ZIP"]
    locked --> meaw
    meaw --> flag["flag.txt"]
```

### 1. Look for hidden files

`binwalk` finds a ZIP that starts right after the picture ends:

```text
$ binwalk cat.jpg
0         0x0        JPEG image, total size: 319702 bytes
319702    0x4E0D6    ZIP archive, file count: 1, total size: 248 bytes
```

### 2. Cut out the ZIP

The picture is 319,702 bytes long, so the ZIP starts at the next byte:

```text
tail -c +319703 cat.jpg > hidden.zip
```

### 3. Find the password

Searching for the word `password` finds nothing, because the comment is written in Base64. Look for a long line that uses only Base64 characters, and then decode it:

```text
$ strings -n 30 cat.jpg | grep -E '^[A-Za-z0-9+/]+=*$' | base64 -d
password: M30w_n0_f1sh_n0_fl4g
```

### 4. Open both ZIP files

The `file` command shows that `meaw.jpg` is not really a picture, so open it as a ZIP archive too:

```text
7z x -p'M30w_n0_f1sh_n0_fl4g' hidden.zip
file meaw.jpg
7z x meaw.jpg
cat flag.txt
```

## A Wrong Turn

One early idea was to break the ZIP password with `bkcrack`. That attack needs some known bytes from the locked file, and the guess was the start of a normal JPEG, because of the name `meaw.jpg`. The file is really a ZIP, so the guess was wrong and the attack failed.

## Flag

`WTCTT2026{c4t_h1d3s_z1p_1n_pl41n_s1ght}`

## Takeaway

Never trust a file name. Check the real type with `file`, and read the comments inside the picture before you try to break a password.
