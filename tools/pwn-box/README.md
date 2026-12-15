# pwn-box — Linux pwn/RE container for an Apple Silicon Mac

## Why this exists

On an arm64 Mac, `gdb` can't debug natively, and `gdb` under x86 emulation is flaky. This is a
**native arm64 Ubuntu container** where x86-64 binaries run under `qemu-user` and
`gdb-multiarch` / `pwndbg` attach to qemu's gdb stub. It gives you a real Linux pwn
environment without fighting macOS.

## Build (once)

```bash
docker build -t ctf-pwn-box ~/Dev/ctf-writeups/tools/pwn-box
```

Rebuild with the same command after editing the `Dockerfile` (e.g. a new tool was added).

## Run

From the folder holding your challenge files:

```bash
docker run --rm -it -v "$PWD":/work ctf-pwn-box
```

- `-v "$PWD":/work` mounts your current folder into `/work` (the container's working dir), so
  files you edit on the Mac are instantly visible inside, and vice-versa.
- `--rm` throws the container away on exit; your files stay because they live on the host.
- You land in `zsh` (tab completion on) inside `/work`. Run `bash` if you need it.

## Debug an x86-64 binary

Inside the container, two terminals' worth of work in one (background the first):

```bash
qemu-x86_64 -L /usr/x86_64-linux-gnu -g 1234 ./chall &
gdb-multiarch -q ./chall -ex 'target remote :1234'
```

- `qemu-x86_64 -L <sysroot>` runs the x86-64 binary; `-g 1234` opens a gdb stub on port 1234.
- `gdb-multiarch … target remote :1234` attaches pwndbg to it.
- If `./chall` won't execute, make it runnable first: `chmod +x ./chall`.

## What's inside

- **Debug:** `gdb-multiarch` + `pwndbg`, `qemu-user` (run x86-64 on arm64)
- **Exploit:** `pwntools` (in a venv at `/opt/pwn`, already on `PATH` — just `python3`)
- **Inspect:** `file`, `binutils` (+ x86-64 cross), `checksec`, `patchelf`
- **Web/forensics:** `sqlmap`, `steghide`, `netcat-openbsd`, `curl`
- **Edit:** `less`, `vim-tiny`

## Tips

- One image, reuse it — don't rebuild per challenge. Rebuild only after a `Dockerfile` change.
- `pwntools` is ready: `from pwn import *` works out of the box.
- Keep your solver scripts on the Mac side (in the mounted folder); run them inside the box.
  Nothing in the container survives `--rm`, so never save work only inside it.
- This box is for **x86-64** targets. For other arches, add the matching `qemu-user` + cross
  binutils to the `Dockerfile` and rebuild.
