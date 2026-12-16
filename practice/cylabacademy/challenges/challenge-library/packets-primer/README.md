# Packets Primer

## Metadata

- Platform: CyLab Academy (Challenge Library)
- Category: Forensics (network capture)
- Difficulty: Medium on CyLab, but an introduction to packet captures
- Status: Solved (F-track, no AI solving, hint level 0); accepted on CyLab
- Started: 2026-12-16 17:50
- Completed: 2026-12-16 17:54 (4 min, inside the 30 min box)
- Re-solve: not required (hint level 0)
- Files: [`download/network-dump.flag.pcap`](download/network-dump.flag.pcap), [`wireshark-packet-4.png`](wireshark-packet-4.png)
- Skills Learned: opening a capture in Wireshark, spotting the packet that carries data, reading the hex and ASCII panes

## Problem Summary

The challenge gives one file, `network-dump.flag.pcap`, which is a recording of network traffic. The flag was sent across the network inside it.

Source: [CyLab Academy: Packets Primer](https://learn.cylabacademy.org/library/286) (picoCTF 2022).

## First Observations

- `file` says it is a `pcap capture file` with Ethernet traffic.
- It is tiny, only 778 bytes, so there can only be a few packets.

## Solve Log

1. Open the capture in Wireshark: `open -a Wireshark network-dump.flag.pcap`.
2. Look at the packet list, which has only 9 packets.
3. Find the one packet that carries data: packet 4 is the only one with `Len=60`, and every other packet has `Len=0` or is ARP.
4. Click packet 4 and read the bottom panes, where the `Data (60 bytes)` field shows the flag in the ASCII column on the right.
5. The letters are sent with spaces between them, so remove the spaces to get the flag.

![Wireshark with packet 4 selected, showing the flag in the ASCII pane](wireshark-packet-4.png)

## What the 9 Packets Are

| No. | What it is | Carries data? |
| --- | --- | --- |
| 1 | `SYN`: 10.0.2.15 asks to open a TCP connection to port 9000. | No |
| 2 | `SYN, ACK`: 10.0.2.4 agrees. | No |
| 3 | `ACK`: the connection is now open, which ends the three-way handshake. | No |
| 4 | `PSH, ACK` with `Len=60`: the client sends 60 bytes of data. | **Yes, the flag** |
| 5 | `ACK`: the server confirms it got the 60 bytes. | No |
| 6 to 9 | ARP: each computer asks for the other's hardware (MAC) address. | No |

`PSH` means "deliver this data to the program now", and `Len` is how many bytes of real content the packet carries, so `Len=60` is the quickest way to spot it.

```mermaid
sequenceDiagram
    participant C as 10.0.2.15 (client)
    participant S as 10.0.2.4 (server, port 9000)
    C->>S: 1 SYN
    S->>C: 2 SYN, ACK
    C->>S: 3 ACK
    C->>S: 4 PSH, ACK (60 bytes: the flag)
    S->>C: 5 ACK
```

## Why `strings | grep academy` Fails Here

```sh
strings network-dump.flag.pcap | grep academy   # nothing
strings network-dump.flag.pcap | grep 'a c a'   # a c a d e m y { p 4 c k 3 7 ... }
```

The flag is sent with a space after every character, so the word `academy` never appears in one piece. This trick worked in DISKO 1 but not here, which is why looking at the real data beats searching for one fixed word. When a search finds nothing, try a looser pattern such as `'a c a'` or `'{'`.

## Faster Ways for Bigger Captures

| Tool | How | What it gives |
| --- | --- | --- |
| Wireshark | Right-click a packet, then **Follow → TCP Stream**. | The whole conversation as text. |
| Wireshark | Type `tcp.len > 0` in the filter bar. | Only the packets that carry data. |
| Wireshark | **Statistics → Conversations**. | Who talked to whom, and how much. |
| Terminal | `tshark -r file.pcap` | The packet list, without opening the app. |
| Terminal | `tshark -r file.pcap -qz follow,tcp,ascii,0` | TCP stream 0 as text. |

## Hints Used

None.

## Flag

```text
academy{p4ck37_5h4rk_7ff5a1b3}
```

## Lessons Learned

- In a capture, skip the handshakes and look for packets where `Len` is above 0, because those carry the data.
- The bottom panes in Wireshark show the raw bytes as hex on the left and as text on the right.
- A flag can be spaced out or split, so if `grep` finds nothing, loosen the search before giving up.
- Data sent over plain TCP, like this message to port 9000, can be read by anyone who records the traffic, which is why encryption such as HTTPS matters.
