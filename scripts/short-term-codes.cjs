'use strict';

const fs = require('node:fs');
const vm = require('node:vm');

const [scriptPath, marketPath] = process.argv.slice(2);
const market = JSON.parse(fs.readFileSync(marketPath, 'utf8'));
if (market.status !== 'success' || !Array.isArray(market.stocks)) {
  throw new Error('Invalid short-term market snapshot');
}

// Keep the browser initialization idle and call the existing search rules as-is.
const context = vm.createContext({
  document: { getElementById: () => ({ addEventListener() {} }) },
  fetch: () => new Promise(() => {}),
  market,
});
vm.runInContext(fs.readFileSync(scriptPath, 'utf8'), context, { timeout: 3000 });
const codes = vm.runInContext(
  'filterRows(build({...market, stocks: selectSearchPrices(market)}), defaults)' +
  '.filter(candidate => candidate.passes).map(candidate => candidate.r.code)',
  context,
  { timeout: 3000 },
);
if (!codes.every(code => typeof code === 'string' && /^[0-9A-Z]{6}$/.test(code))) {
  throw new Error('Invalid short-term candidate code');
}
process.stdout.write(JSON.stringify(codes));
