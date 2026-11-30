// OpenSCAD ohne Installation: fuehrt die WebAssembly-Ausgabe von OpenSCAD in Node.js aus.
// Einmalig:   cd cad/tools && npm install openscad-wasm-prebuilt@1.2.0
// Aufruf:     node oscad.mjs <Quellordner> <datei.scad> <ausgabe.stl> [-D name=wert ...]
// export_stl.sh benutzt dieses Skript, wenn OPENSCAD="node tools/oscad.mjs" gesetzt ist.
import { createOpenSCAD } from "openscad-wasm-prebuilt";
import fs from "node:fs";
import path from "node:path";
const args = process.argv.slice(2);
const log = [];
const osc = await createOpenSCAD({ noInitialRun: true, print: t => log.push(t), printErr: t => log.push(t) });
const inst = osc.getInstance();
if (args[0] === "--version") { try { inst.callMain(["--version"]); } catch (e) {} console.log(log.join("\n")); process.exit(0); }
const [srcdir, main, out, ...rest] = args;
inst.FS.mkdir("/src");
for (const f of fs.readdirSync(srcdir)) {
  if (f.endsWith(".scad")) inst.FS.writeFile("/src/" + f, fs.readFileSync(path.join(srcdir, f), "utf8"));
}
inst.FS.chdir("/src");
const ext = path.extname(out).slice(1);
const argv = ["/src/" + main, "--backend=manifold", "-o", "/out." + ext, ...(ext === "stl" ? ["--export-format", "binstl"] : []), ...rest];
let rc = 0;
try { rc = inst.callMain(argv); } catch (e) { log.push("EXC " + e); rc = 1; }
const txt = log.join("\n");
if (process.env.OSC_VERBOSE || rc !== 0 || /WARNING|ERROR/.test(txt)) console.error(txt);
if (rc !== 0) process.exit(rc);
fs.writeFileSync(out, inst.FS.readFile("/out." + ext));
console.log("wrote", out, fs.statSync(out).size, "bytes");
