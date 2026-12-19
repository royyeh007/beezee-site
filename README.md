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

## App Store link

BeeZee is live at https://apps.apple.com/app/id6844780230 (`APP_ID` and
`APP_STORE_URL` in `build.py`). The link has no country in it, so Apple opens
each visitor's own App Store. Every page also carries Apple's Smart App Banner.

The buttons are Apple's official "Download on the App Store" badges, one per
language, saved in `public/badges/` (Apple's rules don't allow a homemade
badge). To refresh them, download each locale in `BADGE_LOCALE` from
`https://toolbox.marketingtools.apple.com/api/badges/download-on-the-app-store/black/<locale>`
into `public/badges/app-store-<locale>.svg`. Apple has no Hindi badge, so the
Hindi page shows the English one.
