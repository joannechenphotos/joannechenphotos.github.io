# Photography portfolio

A photography portfolio set on Claude Monet's *Water Lilies*. Each flower on the pond is a project, and selecting one opens its photos.

Live site: <https://joannechenphotos.github.io/>

It is a static site built with [Astro](https://astro.build) and hosted on GitHub Pages.

## Adding projects

Projects are added from the upload page at `/admin`, which saves them to this repository. Each project is a folder in `src/content/projects/` with an `index.md` and its photos. A project appears on the pond once it has at least one photo and is set to show on the site.

The name, headshot, summary and contact links on the welcome page are in `src/content/welcome/welcome.yml`, and can be edited from the upload page too.

## What's in each folder

| Folder | Contents |
|---|---|
| `src/` | The website: pages, components, styles, images and content |
| `public/admin/` | The upload page and its settings |
| `sign-in-helper/` | The separate service that handles sign-in for the upload page. See [its README](sign-in-helper/README.md) |
| `scripts/` | Node scripts that check the site's size and create sample projects |
| `art/` | The Python scripts that prepared the artwork. Not part of the site |
