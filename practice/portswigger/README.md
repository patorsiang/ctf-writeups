# PortSwigger Web Security Academy

Lab-by-lab practice from the [Web Security Academy](https://portswigger.net/web-security),
worked no-AI as prep for the WTCT 2026 final. Each lab folder holds a `README.md` (my guess +
what I did) and, when solved, a gate-passed `WRITEUP.md`; some keep a `solve.py` / `solve.ipynb`
scripted solve.

## Access control

| Lab | Vulnerability | Status |
| --- | --- | --- |
| [access-control-idor](access-control-idor/WRITEUP.md) | IDOR — user id in a request parameter (horizontal privesc) | Solved |
| [access-control-role](access-control-role/WRITEUP.md) | Forgeable `Admin` cookie (vertical privesc) | Solved |
| [access-control-unpredictable-id](access-control-unpredictable-id/README.md) | IDOR with GUID user ids (info disclosure → IDOR) | In progress |
