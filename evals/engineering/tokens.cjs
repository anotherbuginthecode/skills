// Run from the repository root. Full source files, including frontmatter.
const { readFileSync, readdirSync } = require("node:fs");
const { execFileSync } = require("node:child_process");
const tokenizer = require("js-tiktoken").getEncoding("o200k_base");
const count = text => tokenizer.encode(text).length;
const ref = process.argv[2] || "HEAD";
const root = "skills/engineering";
const names = readdirSync(root, { withFileTypes: true })
  .filter(entry => entry.isDirectory()).map(entry => entry.name).sort();
let before = 0, after = 0;
console.log("skill\t" + ref + "\tworking tree");
for (const name of names) {
  const path = [root, name, "SKILL.md"].join("/");
  const baseline = count(execFileSync("git", ["show", ref + ":" + path], { encoding: "utf8" }));
  const current = count(readFileSync(path, "utf8"));
  console.log([name, baseline, current].join("\t"));
  before += baseline;
  after += current;
}
console.log(["total", before, after].join("\t"));
