// Nightwind emits dark variants for the whole palette and Tailwind never
// purges plugin-generated CSS, so drop the unused rules from the build.
// Run from assets/: node ../tools/purge_css.js (needs purgecss in node_modules)
const fs = require("fs")
const { PurgeCSS } = require("purgecss")

new PurgeCSS()
  .purge({
    content: ["../templates/*.html"],
    css: ["tailwind.css"],
    // category badge colors are constructed at runtime: text-<color>-600 etc.
    safelist: [/^text-[a-z]+-600$/, /^border-[a-z]+-400$/],
    // Tailwind class tokens can contain a leading dash, ! : / and [ ]
    extractors: [
      {
        extractor: (c) => c.match(/[!A-Za-z0-9_.:/[\]()-]+/g) || [],
        extensions: ["html"],
      },
    ],
  })
  .then(([{ css }]) => {
    fs.writeFileSync("tailwind.css", css)
    console.log(`purgecss: wrote tailwind.css (${css.length} bytes)`)
  })
