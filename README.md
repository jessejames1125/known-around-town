# Known Around Town

> Open-source kit that makes an ordinary business findable, trusted and buyable by AI agents.

Make an ordinary business's website **findable, trusted and purchasable by AI agents**, by pointing your Claude (or any coding agent) at this repo.

## Use it

1. Open your AI coding agent in a folder that holds your website files, or give it your site address.
2. Paste:

> Read AGENTS.md in this repo (path or link) and make my website known-around-town. My site is https://YOUR-SITE.com. Ask me only for what you cannot find.

3. Answer its one list of questions. Do the numbered steps it gives you (account logins and verification codes are yours to do).

## What you get

- A score from 20-odd concrete checks, before and after (`tools/audit.py`, no installs, Python 3.9+).
- Your facts in one file, then the same facts on your site, in machine-readable data, and on your listings.
- A hosted pay or book link an AI can follow to finish the sale.
- Saved answers from real AI assistants, before and after, so you see what changed.

## What is inside

| Path | What |
|---|---|
| `AGENTS.md` | The agent's instructions. Start here. |
| `playbook/` | Five short steps plus site-builder limits. |
| `tools/audit.py` | The checker. Plain text or `--json`. Exit code 1 if a high-severity check fails. |
| `templates/` | facts file, LocalBusiness and Offer data, robots.txt, llms.txt. |
| `examples/` | A fictional site, broken and fixed. `python tools/audit.py --dir examples/broken`. |
| `tests/` | `python -m unittest discover -s tests` |

## Honest limits

No one can guarantee an AI names your business. This removes the reasons it cannot or will not, and measures the result. `llms.txt` and agent-payment standards are young; the playbook says what is proven and what is not.

## License

MIT.
