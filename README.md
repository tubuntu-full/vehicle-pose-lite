# Vehicle pose explorer on JupyterLite

An interactive SE(2) pose explorer that runs entirely in the browser: no install, no account, no server.
Students drag a vehicle (or use sliders) and see the 3×3 homogeneous transform update live,
then use the same pose from Python in the cells below it.

## Deploy to GitHub Pages (one time, about 5 minutes)

1. Create a new GitHub repository and push this folder's contents to its `main` branch.
2. In the repo, go to **Settings → Pages** and set **Source** to **GitHub Actions**.
3. The workflow in `.github/workflows/deploy.yml` builds and publishes the site on every push
   (watch it under the **Actions** tab).

Student link (opens straight into the notebook):

    https://<your-user>.github.io/<repo>/notebooks/index.html?path=vehicle_pose_explorer.ipynb

Use `lab/index.html?path=...` instead for the full JupyterLab interface.

## Preview on your own computer

    pip install -r requirements.txt
    jupyter lite build --contents content --output-dir dist
    python -m http.server 8000 -d dist

Then open http://localhost:8000/notebooks/index.html?path=vehicle_pose_explorer.ipynb
(it must be served over http; opening the files directly does not work).

## Notes

- Kernel: **Python (Pyodide)**. Interactive matplotlib (ipympl) works with this kernel; it has known
  problems with the xeus-python kernel.
- `ipympl` is pinned to 0.10.0 in both `requirements.txt` (the browser extension built into the site)
  and the notebook's setup cell (the Python package installed at runtime). If you upgrade one, upgrade both.
- The first run downloads Python, numpy and matplotlib into the browser (tens of MB); after that the
  browser caches them.
- Students' edits are saved in their own browser storage. To hand work in, use **File → Download**.
- Add more notebooks by dropping them into `content/` and pushing.
- The same notebook also runs in regular JupyterLab, Jupyter Notebook, VS Code and Colab.
