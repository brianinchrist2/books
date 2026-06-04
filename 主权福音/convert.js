const fs = require('fs');
const path = require('path');
const mammoth = require('mammoth');

const DOCX_DIR = __dirname;

const docxFiles = fs.readdirSync(DOCX_DIR).filter(f => f.endsWith('.docx'));

async function convertDocxToMd(docxPath) {
  const result = await mammoth.convertToMarkdown({ path: docxPath });
  const baseName = path.basename(docxPath, '.docx');
  const mdPath = path.join(DOCX_DIR, `${baseName}.md`);
  fs.writeFileSync(mdPath, result.value);
  console.log(`Converted: ${docxPath} -> ${baseName}.md`);
}

async function main() {
  for (const file of docxFiles) {
    try {
      await convertDocxToMd(path.join(DOCX_DIR, file));
    } catch (err) {
      console.error(`Error converting ${file}:`, err.message);
    }
  }
}

main();
