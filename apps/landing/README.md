# Vault Node – Landing Page

A premium, production-quality static landing page for the Vault Node product.

## Local preview

```bash
# Option 1: Open directly
open apps/landing/index.html

# Option 2: Serve via Python (from repo root)
make landing
# → http://localhost:3000
```

## Build

The landing page is pure static HTML/CSS/JS — no build step required.
All assets are self-contained in this directory.

## GitHub Pages deployment

The included GitHub Actions workflow (`.github/workflows/pages.yml`) automatically
deploys to GitHub Pages on every push to `main`.

### Manual steps (one-time)

1. Push the repository to GitHub.
2. Go to **Settings → Pages**.
3. Set *Source* to **GitHub Actions**.
4. The site will be live at `https://<your-username>.github.io/<repo-name>/`.

### To deploy just the landing page at the root

The workflow deploys the `apps/landing/` directory to the Pages root.
If you want a different path, edit the `pages.yml` workflow.

## File structure

```
apps/landing/
├── index.html      # Main landing page
├── demo.html       # Local demo instructions page
├── style.css       # All styles
├── app.js          # Nav, tabs, ROI calculator
└── README.md       # This file
```

## Customisation

- **Brand colours**: edit the CSS variables at the top of `style.css`.
- **Content**: all copy is inline in `index.html`.
- **Contact email**: search for `hello@vaultnode.io` and replace with your own.
- **OG image**: add an `og-image.svg` (1200×630) and reference it in the `<head>`.
