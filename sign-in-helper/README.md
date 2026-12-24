# Sign-in helper

This folder is the small service that lets the photographer sign in to the upload page (`/admin`) with a username and password, without a GitHub account.

It is [Sveltia CMS Additions](https://sveltiacms.app/en/docs/additions), a free, MIT-licensed service. It runs as one Cloudflare Worker named `portfolio-sign-in`, on the Workers Free plan. Its address is the `base_url` line in `public/admin/config.yml`.

The folder only holds configuration, copied from the project's [Cloudflare template](https://github.com/sveltia/sveltia-cms-additions/tree/main/templates/cloudflare). The code comes from the `@sveltia/cms-additions` package, at the exact version in `package.json`. `pnpm-lock.yaml` pins every package it needs, so keep that file.

The website itself doesn't use this folder. Pushing to GitHub publishes the site, but it does not update the Worker: that only happens when you run the deploy command below.

## The admin secret

The Worker has one secret, `ADMIN_SECRET`. It opens the setup wizard, and it is how you get back in when nobody can sign in.

- Keep it in a password manager, and nowhere else.
- Never write it in a file in this folder, and never commit it.
- Cloudflare stores it but never shows it again.

## Commands

Run these in Terminal, from this folder. They need Node.js. The first time, sign in to Cloudflare with `npx wrangler login`.

Install the pinned packages:

```sh
npx pnpm@12.30.1 install --frozen-lockfile
```

Deploy the Worker:

```sh
npx wrangler deploy
```

Create or replace the admin secret. This makes a random one, copies it to the clipboard and stores it on the Worker, without showing it. Save it in the password manager only once you see `Success! Uploaded secret ADMIN_SECRET`:

```sh
openssl rand -base64 32 | tr -d '\n' | tee >(pbcopy) | npx wrangler secret put ADMIN_SECRET
```

## Updating

When a new version is out, admins see a notice on the Administration page of the upload page, with a link to the release notes.

1. Read the release notes.
2. Change the version of `@sveltia/cms-additions` in `package.json`.
3. Run `npx pnpm@12.30.1 install`, then `npx wrangler deploy`.
4. Commit `package.json` and `pnpm-lock.yaml` together.

The service updates its own database. Leave `wrangler.jsonc` alone unless the release notes ask for a change.

If an update causes a problem, you can go back to the previous version the same way. Don't select **Start Over** in the wizard while on an older version.

## Getting back in

**The photographer forgot her password.** Sign in as an admin, open **Administration**, then **Users**. In her row, choose **Reset Password** and give her the temporary password it shows. She picks a new one when she signs in.

**You forgot the admin password.** Open the upload page, select **Use Admin Secret**, enter the admin secret, and select **Reset Admin Password**.

**The admin secret is refused.** After 10 wrong tries, the wizard refuses everything for up to 10 minutes, even the right secret. Wait, then try again.

**You lost the admin secret.**

1. Create a new one with the command above.
2. Open the upload page, select **Use Admin Secret**, enter the new secret, and select **Start Over**.
3. Passwords are kept, but everyone is signed out, and the stored GitHub key is deleted. If no admin can sign in, reset an admin password in the wizard.
4. Sign in, open **Administration**, then **GitHub**. Follow its steps to create a new private key on GitHub and upload it.

**The admin secret may have leaked.** Follow [Rotating the Data Key](https://sveltiacms.app/en/docs/additions/maintenance#rotating-the-data-key).

More in the [maintenance guide](https://sveltiacms.app/en/docs/additions/maintenance).
