# Daily reading

A phone-first daily Bible reading app. It opens to today's readings: M'Cheyne's one-year calendar plus a short daily
portion of the deuterocanonical books and early Christian writings. It works offline once it has been opened online.

Add it to a phone's Home Screen from the browser's share or menu button. Ticks are kept on that phone only.

## Texts
- Berean Standard Bible: the four standard readings (public domain; a few gaps and typos in the source files are mended)
- World English Bible: the deuterocanonical books (public domain)
- J. B. Lightfoot, *The Apostolic Fathers* (1891): 1 and 2 Clement, Didache, Barnabas, Hermas (public domain)
- M. R. James, *The Apocryphal New Testament* (1924): Apocalypse of Peter (public domain in the US)

## Rebuilding the readings
`w/` holds one file per week. `tools/build.py <eng-web.usfx.xml> tools/mcheyne.json w` rebuilds them; the World English
Bible file comes from https://github.com/seven1m/open-bibles. After changing the readings, raise the version in `sw.js`.
