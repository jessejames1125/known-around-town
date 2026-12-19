# Known Around Town

> Open-source kit that makes an ordinary business findable, trusted and buyable by AI agents.

This kit makes an ordinary business's website **findable, trusted and purchasable by AI agents**. You point your Claude (or any coding agent) at this repo.

## Use it

1. Open your AI coding agent in a folder that holds your website files, or give it your site address.
2. Paste this:

> Read AGENTS.md in this repo (path or link) and make my website known-around-town. My site is https://YOUR-SITE.com. Ask me only for what you cannot find.

3. Answer its single list of questions. Then do the numbered steps it gives you. Account logins and verification codes are yours to do.

## What you get

- A score from about 20 concrete checks, before and after (`tools/audit.py`, no installs, Python 3.9+).
- Your facts in one file. The same facts then go on your site, into machine-readable data, and onto your listings.
- A hosted pay or book link that an AI can follow to finish the sale.
- Saved answers from real AI assistants, before and after, so you can see what changed.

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

No one can guarantee that an AI names your business. This kit removes the reasons an AI cannot or will not name it, and it measures the result. `llms.txt` and agent-payment standards are young, and the playbook says which parts are proven and which are not.

## License

MIT.
