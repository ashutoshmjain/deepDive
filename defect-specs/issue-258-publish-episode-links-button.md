# Issue 258 Publish episode links (221+257 correction)
Context Issue221 Listen buttons generic show links replaced episode URLs; Issue257 listen artifact wrongly SUMMARY/deploy.
Where Cockpit Podcast tab, Episode254 onward.
Fix button exactly "Publish episode links": enabled when dd_hub/episodes/<N>/podcast_urls.json has verified URLs; disabled/no URLs persistent copyable message. Click builds GitHub listen artifact src/listen/<N>.md NOT SUMMARY/deploy, embeds exact Spotify/Apple/Fountain/YouTube Music episode URLs into research page replacing generic show links, missing=no button, commits/pushes deepDive (mirror code mdIngest), persistent copyable success/failure with commit. GitHub Action deploys research only. Distribution agent picks listen artifact from GitHub. Manual trigger now, automation later.
Verify 254 button, research buttons episode URLs, no Listen nav/live page required, artifact on GitHub, repeat idempotent, tests/smoke/mirror/Build Summary/residue.
Screenshot 2026-12-18 16:53 PST Windows Screenshots reference only.
