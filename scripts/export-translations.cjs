// Export the existing translation dictionaries for the static HTML generator.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.resolve(__dirname, '..');
const read = name => fs.readFileSync(path.join(root, name), 'utf8');
const context = {};
vm.createContext(context);
vm.runInContext(read('script.js').split('const revealItems')[0] + '\nglobalThis.translations = translations;', context);
vm.runInContext(read('home-i18n.js').split('  const set =')[0] + '\nglobalThis.home = copy;})();', context);
const legal = {};
for (const lang of ['en', 'sr', 'de']) {
  legal[lang] = {};
  for (const type of ['imprint', 'privacy']) {
    const main = {innerHTML: ''};
    const document = {documentElement: {lang}, body: {dataset: {legalPage: type}},
      querySelector: s => s === '.legal-main' ? main : null, querySelectorAll: () => []};
    vm.runInNewContext(read('legal-i18n.js'), {document, localStorage: {getItem: () => lang}});
    legal[lang][type] = main.innerHTML;
  }
}
const siteCtx = {window: {}};
vm.runInNewContext(read('site-copy.js'), siteCtx);
process.stdout.write(JSON.stringify({home: context.home, translations: context.translations, legal, site: siteCtx.window.SITE_COPY}));
