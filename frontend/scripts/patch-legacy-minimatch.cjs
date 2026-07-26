const fs = require("node:fs");
const path = require("node:path");

const minimatchRoot = path.join(__dirname, "..", "node_modules", "minimatch");
const packagePath = path.join(minimatchRoot, "package.json");
const sourcePath = path.join(minimatchRoot, "minimatch.js");

if (!fs.existsSync(packagePath)) {
  process.exit(0);
}

const { version } = JSON.parse(fs.readFileSync(packagePath, "utf8"));

if (version !== "3.1.5") {
  throw new Error(`Unsupported legacy minimatch version: ${version}`);
}

const original = "var expand = require('brace-expansion')";
const compatible = [
  "var braceExpansion = require('brace-expansion')",
  "var expand = typeof braceExpansion === 'function'",
  "  ? braceExpansion",
  "  : braceExpansion.expand",
].join("\n");
const source = fs.readFileSync(sourcePath, "utf8");

if (source.includes(compatible)) {
  process.exit(0);
}

if (source.split(original).length !== 2) {
  throw new Error("Could not apply the minimatch brace-expansion compatibility patch.");
}

fs.writeFileSync(sourcePath, source.replace(original, compatible));
console.log("Applied secure brace-expansion compatibility patch to minimatch 3.1.5.");
