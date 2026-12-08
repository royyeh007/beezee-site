# BeeZee website

The public BeeZee site: landing page, help, privacy policy, terms and the
account-deletion page. No app code lives here, so the app repo can stay private.

- `content/` is what you edit: the two pages in HTML, the legal texts in
  Markdown (copied from `docs/legal/` in the app repo, PR #1).
- `public/` is the finished site that gets hosted. Do not edit its HTML by
  hand; run the build.
- `build.py` fills in the details in `SETTINGS` (support email, legal name,
  address, date) on every page and lists any `[BLANK]` still left.

```bash
pip install markdown
python build.py
```

## Hosting on Cloudflare Pages (free, works with a private repo)

1. Sign up at https://dash.cloudflare.com/sign-up (free plan).
2. Workers & Pages, Create, Pages, Connect to Git. Allow access to this repo only.
3. Build command: leave empty. Build output directory: `public`.
4. Save and deploy.

The site is live at https://getbeezee.app (the domain is attached by `routes` in `wrangler.jsonc`).

Every push to `main` redeploys the site.

The pages to give the stores:

| Store field | Page |
|---|---|
| Privacy policy URL | `/privacy.html` |
| Support URL | `/support.html` |
| Terms (EULA) link | `/terms.html` |
| Google Play account deletion URL | `/delete-account.html` |
| Marketing URL | `https://getbeezee.app/` |

## On launch day

Set `APP_STORE_URL` in `build.py`, and swap the button for Apple's official
"Download on the App Store" badge from https://developer.apple.com/app-store/marketing/guidelines/
(Apple's rules don't allow a homemade badge).
