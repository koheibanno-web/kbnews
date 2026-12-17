# KB News
A small SmartNews-style site: GitHub Actions reads RSS feeds about every 30 minutes and publishes to GitHub Pages.

## Go live
1. Create a **public** repository on github.com named `kb-news`.
2. Upload everything in this folder, including the hidden `.github` folder (on a Mac press Cmd+Shift+. to see it).
3. Repository Settings → Pages → Source: **GitHub Actions**.
4. Actions tab → "Publish news site" → Run workflow.
5. Your address: `https://<your-username>.github.io/kb-news/`

## Install on your phone
iPhone: open the address in Safari → Share → Add to Home Screen. Android: Chrome menu → Add to Home screen.

## Notes
- Feeds are listed at the top of `fetch.py`. A feed that fails is skipped with a warning in the Actions log.
- Only headline, short excerpt and link are shown. Check each publisher's RSS terms before promoting the site.
- GitHub can delay scheduled runs, and pauses them after 60 days without repository activity.
