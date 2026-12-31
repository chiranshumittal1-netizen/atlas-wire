# Atlas Wire · international edition

Node 22, Python 3.11+ and curl. Run node build.mjs from this folder. The output is public/index.html. The public directory is rebuilt each run. Scheduled jobs request a new edition twice an hour. A saved local preview cannot refresh itself.

## Newsroom
desk.py reads seven RSS feeds, checks source hosts, date and article length, then selects up to four candidates per feed. It uses the full content field or fetches primary pages for US government sources. Global Voices selections include a credit and licence link. BBC, ECB and GitHub are link sources except for separately prepared launch coverage. Articles in features.json are the four launch features and appear while matched or cached. Other eligible items use labelled excerpts ranked by paragraph overlap. artwork.py renders a unique SVG for each story using its topic and stable ID. Earth runs separately with NASA EONET, USGS and Natural Earth. The Earth module may drop out during upstream outages. The other articles roll off after 30 days or earlier if the Actions cache is evicted. If all feeds fail the build stops. Monitor the Newsroom page and Actions failures.

## AI writing
The scheduled job starts Ollama with qwen2.5:1.5b on the runner. It attempts up to four new summaries from government and Global Voices sources per build. Local testing requires the model running in Ollama on localhost port 11434. This adds substantial download and processing time. The runner caches model weights. Set LOCAL_WRITER to no to disable model downloads and inference. Missing models and drafts that fail length, number or overlap checks fall back to labelled excerpts. These rules cannot verify every claim. Review model output in a private test before public use. No secrets required. Review each publisher’s reuse terms and rights for individual stories before commercial use. Remove unsuitable sources from the sources list and purge archive caches when retiring a source. Add your actual contact and privacy details. A scheduled preview does not guarantee uninterrupted service or ad eligibility.

## Launch a Pages preview
1. Create an empty public GitHub repository named atlas-wire. Leave the README checkbox off. Unzip the source package and open Terminal inside Atlas. With GitHub authentication configured, replace YOUR-USER and run
```
git init -b main
git add .github .gitignore README.md build.mjs earth.mjs desk.py writer.py features.json style.css paper.css artwork.py land.json
git commit -m "Launch Atlas Wire"
git remote add origin https://github.com/YOUR-USER/atlas-wire.git
git push -u origin main
```
2. In the repository choose Settings → Pages → Source → GitHub Actions. The initial push may fail until this is selected. Under Settings → Secrets and variables → Actions → Variables add CONTACT with your public corrections email.
3. Open Actions → Atlas Wire → Run workflow on main. Open the deployment URL and check the snapshot and reports. The schedule requests builds at minutes 17 and 47 of each UTC hour. GitHub can delay or drop runs and disable schedules after 60 days of public repository inactivity. Monitor Actions failures and snapshot age. https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule
4. To test locally run node build.mjs and open public/index.html. The generated public directory is replaced on each successful build. Set SITE_URL to the full production URL without trailing slash to generate canonical links, feed.xml, robots.txt and sitemap.xml. Project Pages paths cannot control the host's root robots.txt or ads.txt.

## Google
Add the exact live URL including the repository path as a URL-prefix property in Search Console. Choose HTML tag verification. Save only the content value as GOOGLE_VERIFY in Actions variables. Run the workflow again, verify ownership and submit the full URL of sitemap.xml. Repeat verification after changing domains. https://support.google.com/webmasters/answer/9008080

## Commercial deployment
GitHub Pages limits business use. Use a host permitting commercial publishing for monetization. https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
On that host schedule node build.mjs every 30 minutes with SITE_URL set to your HTTPS domain root and CONTACT set. Publish public/ only on success. Set GOOGLE_VERIFY for that domain. Keep commercial settings separate from GitHub Pages.
Set ADSENSE_CLIENT to your ca-pub- followed by 16 digits to generate the account tag and ads.txt. Check /ads.txt. Add the site in AdSense and request review. Before enabling Auto ads add original editorial coverage, a full privacy notice and appropriate consent management for your audience. The included footer is only a starting point. Configure Auto ads in AdSense and set ENABLE_ADS=yes only after approval and consent setup. No CMP is bundled. Do not put credentials in source. Review and indexing are not guaranteed.
https://support.google.com/adsense/answer/7584263
https://support.google.com/adsense/answer/13554116
