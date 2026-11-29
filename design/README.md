# Profile banner

`banner.html` is the template of `profile/assets/banner-light.png` and `banner-dark.png` (`?theme=light` or `?theme=dark`); `logo.png` is the approved logo, unchanged; the template crops and scales it at render time.
To regenerate, run from the repository root with Node 18 or later and Playwright with Chromium installed:
`NODE_PATH=<node_modules with playwright> node design/render-banner.mjs --fonts <geist-sans font folder>`
The font is Geist Sans from the `geist` npm package (`dist/fonts/geist-sans`, SIL Open Font License 1.1); it is not stored in this repository.
