// Prints the HTML the eval viewer renders into its Benchmark tab.
//
// Usage: node render_benchmark_tab.js <static-review.html>
//
// Runs the page's inline scripts against a stub DOM: every unknown object,
// property and call yields another stub, so the viewer's own code runs
// unchanged without a browser.

const fs = require("fs");
const vm = require("vm");

const page = fs.readFileSync(process.argv[2], "utf8");
const inlineScripts = [...page.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m => m[1]);

function stubElement() {
  const properties = {};
  return new Proxy(function () {}, {
    get(_, key) {
      if (key === Symbol.toPrimitive) return () => "";
      // escapeHtml sets textContent and reads innerHTML back
      if (key === "innerHTML" && !("innerHTML" in properties) && "textContent" in properties) {
        return String(properties.textContent)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;");
      }
      if (key in properties) return properties[key];
      return stubElement();
    },
    set(_, key, value) {
      properties[key] = value;
      return true;
    },
    apply() {
      return stubElement();
    },
  });
}

const elementsById = {};
const document = stubElement();
document.getElementById = id => (elementsById[id] ??= stubElement());

const builtins = { document, console, JSON, Math, Object, Array, Set, Map, String, Number, Date, Promise };
const context = new Proxy(builtins, {
  has: () => true,
  get: (target, key) => (key in target ? target[key] : stubElement()),
});
vm.createContext(context);
vm.runInContext(inlineScripts.join("\n"), context);

process.stdout.write(elementsById["benchmark-content"].innerHTML);
