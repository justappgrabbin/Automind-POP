# Marketing Assets

This folder contains social and launch assets for `bazi-profile`.

## Files

- `github-social-preview.svg`: editable source for the repository social preview
- `github-social-preview.png`: PNG export for GitHub repository settings
- `social-preview-copy.md`: GitHub about text, launch copy, alt text, and SEO copy

## Export

Preferred macOS export:

```bash
'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' \
  --headless=new \
  --disable-gpu \
  --hide-scrollbars \
  --window-size=1280,640 \
  --screenshot='marketing/github-social-preview.png' \
  'file:///ABSOLUTE/PATH/TO/marketing/github-social-preview.svg'
```

Why not `qlmanage`:

- `qlmanage -t` tends to render SVG previews into a square canvas
- GitHub social preview needs the exported PNG to stay landscape

GitHub repository social preview should use the PNG export.
