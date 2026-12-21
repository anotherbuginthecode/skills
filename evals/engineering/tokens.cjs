// Run from the repository root. Count removed skills in the baseline too.
const { readFileSync, readdirSync, existsSync } = require("node:fs");
const { execFileSync } = require("node:child_process");
const tokenizer = require("js-tiktoken").getEncoding("o200k_base");
const count = text => tokenizer.encode(text).length;
const git = (...args) => execFileSync("git", args, { encoding: "utf8" });
const ref = process.argv[2] || "HEAD";
const root = "skills/engineering";
const previous = new Set(git("ls-tree", "-r", "--name-only", ref, "--", root)
  .split("\n").filter(path => /^skills\/engineering\/[^/]+\/SKILL\.md$/.test(path)));
const current = readdirSync(root).map(name => root + "/" + name + "/SKILL.md").filter(existsSync);
let before = 0, after = 0;
console.log("skill\t" + ref + "\tworking tree");
for (const path of [...new Set([...previous, ...current])].sort()) {
  const baseline = previous.has(path) ? count(git("show", ref + ":" + path)) : 0;
  const now = current.includes(path) ? count(readFileSync(path, "utf8")) : 0;
  console.log([path.split("/")[2], baseline, now].join("\t"));
  before += baseline;
  after += now;
}
console.log(["total", before, after].join("\t"));

// Compare full instructions for a delivery, including on-demand references.
const verify = count(readFileSync(root + "/verify/SKILL.md", "utf8"));
const diagnose = count(readFileSync(root + "/investigate/SKILL.md", "utf8"));
const next = root + "/next-issue/";
const tokens = file => count(readFileSync(next + file + ".md", "utf8"));
const deliver = tokens("SKILL") + tokens("references/delivery");
console.log("next-issue paths (excluding reviewer, tools and repository policy)");
console.log("manual merge\t" + deliver);
console.log("auto merge\t" + (deliver + tokens("references/merge")));
console.log("supervised with verification\t" + (deliver + tokens("references/supervised") + verify));
console.log("unexplained defect extra\t" + diagnose);
console.log("independent verification extra (when required)\t" + verify);
