# Forensics Notes

## Triage playbook (easy, ≤1 page)

Fill from drills — each new line must cite the drill that taught it.

- Start with file type, magic bytes, metadata, and embedded files.
- Preserve original artifacts.
- Keep generated outputs only when they prove or explain the solve path.

## Audio

WAV triage order (cheapest → most expensive):

1. **Metadata** — `exiftool file.wav`. Check for hidden comments or custom fields.
2. **Waveform** — open in Audacity. Look for irregular patterns, silence with blips, or suspicious structure.
3. **Spectrogram** — track dropdown → Spectrogram. Flags/images hidden in frequency space are invisible in the waveform. Increase window size (4096–8192) for sharper resolution. Most common audio CTF technique.
4. **LSB steganography** — hidden data in the least significant bit of each sample. Tools: `steghide`, Python script.
5. **Audio-encoded signals** — actually listen. Morse (short/long beeps), DTMF (phone tones), fax handshake. Decode what you hear.

> Example: [Cybersplash Transmission](../events/2026/cybersplash/misc/transmission/README.md) — flag drawn as text in spectrogram.

## File Type Identification

Always run `file` before anything else — extensions are lies, magic bytes are truth.

| Tool | Purpose |
|---|---|
| `file <f>` | Check true type via magic bytes |
| `binwalk <f>` | Scan for embedded file signatures at every byte offset |
| `strings <f> \| grep misc` | Quick plaintext flag hunt |
| `xxd <f> \| tail -20` | Check for data appended after end marker |

> Example: [Cybersplash Mystery Files](../events/2026/cybersplash/misc/mystery-files/README.md) — six files with wrong extensions; only the ASCII text file had the flag.

## Image

- **Appended data (JPEG):** data hidden after `FF D9` end marker. Check with `xxd file.jpg | tail -20`. Renderers stop at `FF D9`; the bytes after are invisible to viewers but still in the file.
- **PNG IHDR tampering:** IHDR width/height can be reduced to hide pixel rows/columns. Check by decompressing IDAT (`zlib.decompress`) and comparing size against declared dimensions. Patch IHDR and recalculate CRC to restore.
- **QR code damage:** QR codes have error correction (up to 30% recoverable). Always try scanning before attempting manual repair.

> Example: [Cybersplash Image Repair](../events/2026/cybersplash/misc/image-repair/README.md)

### Bit-plane stego (LSB / MSB)

A pixel channel (R/G/B) is one byte = 8 bits. Each bit has a place value:

```
bit:          7    6    5    4    3    2    1    0
value:      128   64   32   16    8    4    2    1
          <-- MSB                           LSB -->
```

- **LSB (bit 0, value 1):** flipping it is invisible -> the usual hiding spot, so it's the first thing tested.
- **MSB (bit 7, value 128):** flipping it visibly scars the image. Hiding here *defeats LSB tests* but leaves a visible "artifact".
- **Read any bit in code:** `(value >> n) & 1`. LSB = `& 1`; MSB = `>> 7 & 1`; any plane = `>> n & 1`.

**Method:** save all 8 planes of each channel and eyeball them. The data is in the plane that is **wrong for its position** -- noise in a high bit (should be structure) or flat structure in a low bit (should be noise).

```python
from PIL import Image; import numpy as np
arr = np.array(Image.open('img.png').convert('RGB'))
for ci,cn in enumerate('RGB'):
    for b in range(8):
        Image.fromarray((((arr[:,:,ci]>>b)&1)*255).astype('uint8')).save(f'planes/{cn}_bit{b}.png')
# extract a bitstream from one bit position (try 0 then 7):
raw = np.packbits((arr.flatten()>>7)&1).tobytes()   # MSB stream -> file/text
```

Tools: `zsteg -a img.png` (auto LSB/plane scan, PNG/BMP), `stegsolve.jar` (GUI plane browser), `steghide extract -sf img.jpg` (often password-protected).

> Example: [MSB](../../ctf-training/events/2026-12-20-final-mock/msb/README.md) -- flag hidden in the **MSB**; plane scan shows bit 7 is noise where it should be structure; extract `(arr>>7)&1` -> hidden Don Quixote text with the flag. (private training repo)

## Repo Examples

- [TCP1P Skibidi Format](../events/2024/tcp1p/forensics/skibidi-format/README.md)
- [Cybersplash Mystery Files](../events/2026/cybersplash/misc/mystery-files/README.md)
- [Cybersplash Image Repair](../events/2026/cybersplash/misc/image-repair/README.md)
- [Cybersplash Spectrogram WaveAudio](../events/2026/cybersplash/misc/transmission/README.md)
