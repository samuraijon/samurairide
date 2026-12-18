# Deploy to GitHub Pages

Phase 7 publishes the static Astro build with GitHub Pages, through GitHub Actions.

**Live URL:** <https://samuraijon.github.io/samurairide/>

First publish: run [`49027250021`](https://github.com/samuraijon/samurairide/actions/runs/49027250021)
on `3b596db`. The home page, `/charts/course-speed/`, `/method/`, `/races/all/` and the CSS asset all
answered 200, an unknown path answered 404, and `404.html` is served.

The URL ends in the repository name because a project site is served from a sub-path. The build
therefore carries the base path `/samurairide`: `astro.config.mjs` sets it, and
`scripts/pages-base.mjs` adds it to the hard-coded links in `dist/` after the build. If the
repository is renamed or a custom domain is connected, change both places together.

## What the repository does

`.github/workflows/pages.yml` runs on every push to `handbook/main`, and by hand from
**Actions → pages → Run workflow**. It installs from the lockfile, recomputes the chart records,
runs the quality gate, builds `dist/`, runs the gate again, uploads `dist/` as the Pages artifact
and deploys it. A failing gate stops the job, so a bad build never reaches the live site.

The Pages source is **GitHub Actions**, not a branch. No build output is committed.

## What the owner adds

Nothing is needed for the site to publish; it publishes on the next push or manual run. The host
choice is final for this build: GitHub Pages, with ads off and `/ads.txt` comment-only in the
built output. PLAN §31 records the exact owner input for the optional custom domain and for ads
if the site ever moves to an ad-capable host.

Still open, and the owner's call:

1. **Custom domain.** `samurairide.com` is not connected. That needs a DNS change at the registrar
   plus the custom domain in **Settings → Pages**, and it removes the `/samurairide` base path.
2. **Ad revenue.** GitHub's terms say Pages is not a host for a site run to make money, so ads stay
   off here. AdSense is wired in `src/lib/ads.ts` and waits for an ad-capable host and the
   conditions in `docs/WORKLOG.md`.

## What stays off

- No DNS, hosting, repository visibility, default branch or deploy-key change happens before the
  owner gives a later yes.
- Ads stay off. Rule 23 blocks ads until the trust pages and a consent platform are ready, and
  GitHub Pages is not the host for ad revenue.
