# LemonVault Landing Page

Enterprise-focused static landing page for LemonVault, built with plain HTML/CSS/JS.

## Local preview

From the repository root:

```bash
make landing
# http://localhost:3000
```

Alternative:

```bash
python3 -m http.server 3000 --directory apps/landing
```

## Build/test

No build step is required for `apps/landing`.
The page is fully static and self-contained.

## Where to edit copy and pricing

- **All page copy and section content:** `apps/landing/index.html`
- **Pricing tiers and add-ons:** `apps/landing/index.html` in the `#pricing` section
- **Demo request email destination:** `hello@lemonvault.io` occurrences in `index.html` and `main.js`
- **Design system (colors, spacing, type scale, components):** `apps/landing/styles.css`
- **Interactions (mobile nav, modal form, ROI calculator):** `apps/landing/main.js`

## Deploy

### GitHub Pages

The repository workflow in `.github/workflows/pages.yml` deploys `apps/landing/` to Pages.

One-time setup:

1. Go to **Settings → Pages**.
2. Set **Source** to **GitHub Actions**.
3. Push changes to `main`.

### Vercel

The root `vercel.json` rewrites all routes to `apps/landing/*`, so this folder is deployable as-is.

## Assets

- Favicon: `apps/landing/assets/Favi.png`
- Responsive logo assets: `apps/landing/assets/logo-280.png`, `logo-560.png`, `logo-960.png`
- Social preview image: `apps/landing/assets/og-image.svg`
