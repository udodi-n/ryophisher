import fs, {readdir, readFile } from 'node:fs/promises'
import pages from './public/pages.json' with { type: 'json' };
import path from "path"

let files;
const pagesJson = {}

try {
    files = (await readdir('./pages')).map(i => i.split(".")[0])
    console.log(files)
}
catch(err){
    console.error(err)
}

for (let i=0; i < files.length-1; i++) {
    const pageFile = await readFile(`./pages/${files[i]}.html`, 'utf8')
    pagesJson[files[i]] = pageFile
}

await fs.writeFile('./public/pages.json', JSON.stringify(pagesJson, null, 2), 'utf8');

console.log(pagesJson)