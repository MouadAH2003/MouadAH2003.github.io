# mouadah2003.github.io

Personal portfolio of Mouad Ait Ha, Cloud Data & AI Engineer.

- Plain HTML, CSS and JavaScript in `index.html`, no build step.
- Hosted free on GitHub Pages.
- The "Data & AI, this week" section reads `data/news.json`. A GitHub Action (`.github/workflows/news.yml`) runs `scripts/fetch_news.py` every morning, pulls a few public RSS feeds and commits the refreshed file. Run it by hand from the Actions tab with "Run workflow".

To change the feeds, edit the `FEEDS` list in `scripts/fetch_news.py`.
