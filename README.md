# Applied Control Systems: MkDocs + JupyterLite

A Material for MkDocs course site with a JupyterLite app built in. Notebooks run entirely in the
student's browser (no install, no account) and can be embedded in any page.

## Layout

    mkdocs.yml              site settings and navigation
    docs/                   MkDocs pages (Markdown)
    docs/stylesheets/       CSS for embedded notebooks
    content/                notebooks and data files for JupyterLite
    requirements.txt        pinned build tools
    .github/workflows/      builds MkDocs into site/, then JupyterLite into site/lite/

The built site looks like this:

    site/index.html                 MkDocs home
    site/pose-explorer/index.html   page with the embedded notebook
    site/lite/                      the JupyterLite app (lab/, notebooks/, files/ ...)

## Add a notebook

1. Put `my_notebook.ipynb` in `content/`.
2. Create `docs/my-topic.md` and embed it:

   ```html
   <div class="lite-frame">
     <iframe src="../lite/notebooks/index.html?path=my_notebook.ipynb"
             title="My notebook"></iframe>
   </div>
   ```

   Pages are served as folders (`/my-topic/`), so the path starts with `../lite/`.
   From `docs/index.md` (the site root) it is `lite/...` instead.
3. Add the page to `nav:` in `mkdocs.yml` and push.

Use `lite/lab/index.html?path=...` for the full JupyterLab interface or
`lite/notebooks/index.html?path=...` for the simpler single-notebook view.

## Build and preview locally

    pip install -r requirements.txt
    mkdocs build
    jupyter lite build --contents content --output-dir site/lite
    python -m http.server 8000 -d site

Open http://localhost:8000. (`mkdocs serve` works for editing pages, but it does not include the
JupyterLite app, so embedded notebooks show "not found" there.)

## Deploying

The workflow builds on every push to `main` or `mkdocs`, but **only `main` is published** to
GitHub Pages. To publish this MkDocs version, merge the `mkdocs` branch into `main`.
Pages must be set to **Settings → Pages → Source → GitHub Actions** (already done for this repo).

## Notes

- `mkdocs` is pinned to 1.6.1. MkDocs 2.0 drops the plugin and theme system that Material relies on,
  so don't upgrade it without checking Material's guidance first.
- `ipympl` is pinned to 0.10.0 here and in the notebook's setup cell; upgrade both together.
- Students' notebook edits are saved in their own browser. They hand in work with **File → Download**.
