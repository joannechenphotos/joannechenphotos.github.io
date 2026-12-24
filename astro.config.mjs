import { defineConfig } from 'astro/config';

// On GitHub Actions the address comes from the repository name, so moving the
// site to another account needs no change here. A repository called
// <owner>.github.io is served from the root; any other name gets a sub-path.
const [owner, repo] = (process.env.GITHUB_REPOSITORY ?? '').split('/');
const isRootSite = !repo || repo.toLowerCase() === `${owner}.github.io`.toLowerCase();

export default defineConfig({
  site: owner ? `https://${owner.toLowerCase()}.github.io` : 'http://localhost:4321',
  base: isRootSite ? '/' : `/${repo}`,
  trailingSlash: 'always',
  devToolbar: { enabled: false },
});
