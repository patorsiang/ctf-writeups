<!--
  OFFICIAL WRITE-UP — write this AFTER solving, from README.md's solve record.
-->

# User role controlled by request parameter — forgeable admin cookie (Web, Apprentice)

**TL;DR:** The site stores your admin status in a cookie, `Admin=false`, and trusts it. Change it to `Admin=true` and the admin panel opens — then delete carlos. Lesson: a cookie is user-editable, so it must never decide who is an admin.

## Words you need

- **Vertical privilege escalation:** gaining *higher* rights than you should — a normal user becoming admin.
- **Cookie:** a small value your browser stores and sends with every request. You can read and edit it.
- **Forgeable:** you can change the value yourself and the server believes it, because nothing protects it (no signature).
- **Admin panel:** the page that lets staff manage users, e.g. delete accounts.

## The setup

You log in as a normal user, `wiener:peter`. The win is to reach the **admin panel** and use it to **delete the user carlos**. A normal user shouldn't see that panel at all.

## Step 1 — Find where "admin" is decided

Log in, then look at your cookies (Burp, or DevTools → Application → Cookies). Among them:

```text
Cookie: Admin=false; session=AsiBH2Uzx0lBkb09FUZjEmHwkCSszAlC
```

`Admin=false` is the tell. The server is reading your admin status straight from a value *you* hold.

## Step 2 — Forge it

Flip the value and request the admin page:

```text
GET /admin HTTP/2
Cookie: Admin=true; session=AsiBH2Uzx0lBkb09FUZjEmHwkCSszAlC
```

The panel loads — the server believed the edited cookie.

## Step 3 — Delete carlos

From the panel, the delete action is a simple GET:

```text
GET /admin/delete?username=carlos HTTP/2
Cookie: Admin=true; session=AsiBH2Uzx0lBkb09FUZjEmHwkCSszAlC
```

carlos is removed. Lab solved.

```mermaid
flowchart LR
    A[Log in as wiener] --> B["Cookie: Admin=false"]
    B --> C{Server: is Admin true?}
    C -->|reads the cookie| D["Edit cookie to Admin=true"]
    D --> E["/admin opens"]
    E --> F["/admin/delete?username=carlos"]
```

## Dead ends (so you don't repeat them)

- **Trusting what the panel shows you.** The delete link looks like normal admin UI, but it's
  just a GET you can send yourself — you don't need the rendered button. Keep `Admin=true` on
  every admin request, not only the first; if a later request slips back to `Admin=false`, the
  server may bounce it.

## What to take away

The server decided authorization from a value the client controls (a cookie), with no
signature to stop tampering. Admin checks must come from server-side state tied to your
session — never from a cookie, header, URL parameter, or form field the user can edit. This is
the same lesson as the `id` IDOR lab, one level up: *horizontal* there (user → user), *vertical*
here (user → admin).

## Flag

```text
No flag string — the lab is marked solved once carlos is deleted via the admin panel.
```
