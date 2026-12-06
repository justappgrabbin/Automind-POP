const { readFileSync } = require('node:fs');
const { compare } = require('../../sources/bazi-profile/scripts/compare_signatures.cjs');
try {
  const { first, second } = JSON.parse(readFileSync(0, 'utf8'));
  process.stdout.write(JSON.stringify(compare(first, second)));
} catch (_) {
  process.exitCode = 1;
}
