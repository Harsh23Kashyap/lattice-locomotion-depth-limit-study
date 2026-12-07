# website

Static site for this study, built with Vite and TypeScript. It reads `public/data.json`, which `build/project_data.py` writes from the saved results.

```
npm ci
npm run build      # writes dist/
npm run check      # projection, links and claims check
npm run preview    # serves dist/ on 127.0.0.1
```

Set `SITE_BASE` to the path the host serves the site under before building (default `./`). `tools/check_export.py <export.json>` checks a seed-pair export from the page against the saved runs.
