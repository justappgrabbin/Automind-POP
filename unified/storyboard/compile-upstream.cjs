/* Compile the pinned original TS without altering the vendor files. */
const { readFileSync, writeFileSync } = require('node:fs');
const { join } = require('node:path');
const ts = require(process.env.AUTOMIND_TYPESCRIPT || '../../bridge/node_modules/typescript');
for (const base of ['episodeTimelineTypes','episodeTimelineMap','episodeTimelineExportGroups']) {
  const filename = join(__dirname,'upstream',base+'.ts');
  const r = ts.transpileModule(readFileSync(filename,'utf8'), {
    fileName: filename, reportDiagnostics:true,
    compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.ES2022},
  });
  if (r.diagnostics?.length) throw Error(ts.flattenDiagnosticMessageText(r.diagnostics[0].messageText,'\n'));
  const esm = r.outputText.replace(/from ['"]\.\/(episodeTimeline\w+)['"]/g, 'from "./$1.mjs"');
  writeFileSync(join(__dirname,base+'.mjs'),esm);
}
