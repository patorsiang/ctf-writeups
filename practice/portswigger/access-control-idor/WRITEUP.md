<!--
  OFFICIAL WRITE-UP — write this AFTER solving, from README.md's solve record.
-->

# User ID controlled by request parameter — IDOR (Web, Apprentice)

**TL;DR:** The account page picks whose data to show from an `id` in the URL, and never checks that the `id` is yours. Change `id=wiener` to `id=carlos` and the site hands you carlos's API key. Lesson: never trust the client to say who it is.

## Words you need

- **Access control:** the rule that says *you may see this, but not that*.
- **IDOR (Insecure Direct Object Reference):** a bug where you reach someone else's data just by changing an id in the request.
- **Horizontal privilege escalation:** taking over another account at the *same* level as yours (user → user), not a higher one.
- **Session cookie:** the token in your browser that proves you are logged in.
- **API key:** a secret string that stands in for a password when a program calls the site.

## The setup

You get a normal account: log in with `wiener:peter`. Your goal is to read a *different* user's secret — carlos's API key. The site has a user account page, and the page is where the weakness lives.

## Step 1 — Log in and watch the URL

Log in as `wiener:peter`, then open "My account". Look at the address bar:

```text
GET /my-account?id=wiener
```

The page decides what to show from `id=wiener`. That is a red flag: the user's identity is sitting in a value *you* control.

## Step 2 — Change the id to the victim

Swap `wiener` for `carlos` in that same request:

```text
GET /my-account?id=carlos
```

You can do this straight in the browser address bar, or send the request to Burp Repeater and edit it there. Keep your own session cookie — you stay logged in as wiener, you just *ask* for carlos.

## Step 3 — Read the key

The response is carlos's account page, API key and all. Copy the key and paste it into the lab's "Submit solution" box. Lab solved.

```mermaid
flowchart LR
    A[Log in as wiener] --> B["GET /my-account?id=wiener"]
    B --> C{Server checks:<br/>is this id yours?}
    C -->|No check!| D["Change id to carlos"]
    D --> E["Server returns<br/>carlos's API key"]
```

## Dead ends (so you don't repeat them)

- **Replaying the login in Repeater.** The login form needs a CSRF token that is tied to one session. Reuse an old cookie and you get `Invalid CSRF token`. You never needed to replay login — the browser is already logged in, so reuse that session for the `id` swap.

## What to take away

The server trusted a value the user can edit (`id`) to decide who you are. Authorization must be checked on the server against *your* session — "does the logged-in user own this record?" — never read from a parameter the client sends. This same swap-the-id move works on numeric ids (`id=123` → `id=124`), usernames, order numbers, and document ids across countless real apps.

## Flag

```text
carlos's API key (per-instance; the lab resets it each time)
```
