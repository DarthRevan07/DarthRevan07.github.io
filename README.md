# personal-webpage

My personal site: a short bio, a timeline of my work, and the story behind each project. Plain HTML and CSS, with no build step.

## Publish

1. Push this folder to the `main` branch of `DarthRevan07/personal-webpage`.
2. On GitHub, open Settings, then Pages. Choose "Deploy from a branch", then `main` and `/ (root)`, and save.

It will appear at https://darthrevan07.github.io/personal-webpage/.

If the repository is renamed, the address changes, so update the jet report link inside `files/cv.pdf`.

## Edit

- **Photo:** replace `assets/profile.jpg`, keeping the same name. A portrait crop of about 4:5 works best.
- **CV and report:** replace `files/cv.pdf` and `files/jet-classification-report.pdf`, keeping the same names. Leave the referees out of the public CV.
- **Text:** everything is in `index.html`.
- **Timeline:** each project is one line in the `barcode` list in `index.html`. The comment above it explains the dates.
- **Colours and type:** the variables at the top of `style.css`.

To preview, open `index.html` in a browser.

## Credits

Fonts are Literata and Familjen Grotesk, under the SIL Open Font License (see `assets/fonts`).
