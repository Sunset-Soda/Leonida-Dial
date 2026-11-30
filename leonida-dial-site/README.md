# Leonida Dial

A website with every GTA VI radio station and song. Songs play on the page through YouTube's embedded player.

## Put it online

1. Get a free YouTube Data API key: in Google Cloud Console create a project, enable **YouTube Data API v3**, then create an API key.
2. Restrict the key to your site's address under "Website restrictions" (HTTP referrers), because visitors can see it.
3. Paste the key into `config.js`.
4. Upload this whole folder to a static host, for example Netlify Drop (app.netlify.com/drop), GitHub Pages or Cloudflare Pages. The host gives you a public link.

## The daily limit (read this)

Finding a video for a song uses 100 of the key's 10,000 free daily units, so about 100 new songs a day across all visitors. Two ways to deal with it:

- **Pre-fill the lookups (recommended).** On your own computer, run `python3 resolve_ids.py` in this folder. It saves each song's video to `ids.json`, stops when the quota runs out, and carries on where it left off the next day. About 8 days covers all ~800 songs. Upload the updated `ids.json` each time. Songs found there cost no quota.
- **Request more quota** from Google for the key's project.

Visitors' browsers also remember songs they have already played.

## Notes

- Without a key, or when the limit is hit, the Play buttons show a message and a link that opens the song on YouTube Music instead.
- A few songs may match a cover or live version, and a few videos block embedding. The player skips those.
- On iPhones, the first song may need a second tap on the video's play button.
- Open the site through a host, not by double-clicking `index.html`, so `ids.json` can load.
