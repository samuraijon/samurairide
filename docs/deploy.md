# Deploy to Cloudflare Pages

Phase 7 uses Cloudflare Pages for the static Astro build. GitHub Pages is not used because its
terms do not allow a site that generates ad revenue, and this handbook plans to carry ads later.

Cloudflare Pages fits the build: 211 MB and 10,231 files are inside the Free plan limits of
20,000 files and 25 MiB per file. Bandwidth for static assets is not charged.

## What the repository does

`.github/workflows/deploy.yml` runs only when a maintainer starts it. It installs from the
lockfile, recomputes the chart records, builds `dist/`, runs the quality gate, and uploads `dist/`
to the `samurairide-handbook` Pages project. It never deploys when the gate fails.

## Owner steps

Do these once. They change an external account and DNS, so they are the owner's, not the agent's.

1. Create a Cloudflare account.
2. In **Workers & Pages**, create a Pages project named `samurairide-handbook`.
   Choose **Direct Upload**, not Git integration. Set the production branch to `handbook-main`.
3. Create an API token with **Account → Cloudflare Pages → Edit** for the account.
4. Copy the Cloudflare **Account ID** from the dashboard.
5. In GitHub, open **Settings → Secrets and variables → Actions** and add:
   - `CLOUDFLARE_API_TOKEN`
   - `CLOUDFLARE_ACCOUNT_ID`
6. In GitHub, open **Actions → deploy → Run workflow**, select `handbook/main`, and run it.
7. In Cloudflare Pages, open the project, add the custom domain `samurairide.com`, and create the
   DNS records that Cloudflare shows at the domain registrar.
8. Wait for the certificate, then open `https://samurairide.com/` and check the home page, a chart
   page, and `/method/`.

The workflow has not run yet. No public URL exists until the owner completes steps 1–7.

## What stays off

- No DNS, hosting, repository visibility, default branch or deploy-key change happens before the
  owner gives a later yes.
- Ads stay off. Rule 23 blocks ads until the trust pages and a consent platform are ready.
