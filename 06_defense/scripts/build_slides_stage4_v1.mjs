/*
 * Build the Stage 4 versioned deck from the reviewed Stage 3 Artifact Tool
 * builder. The Stage 3 PPTX and builder remain unchanged. In addition to the
 * terminology correction on slide 3, this wrapper appends the verbatim Russian
 * script to every native speaker-notes page.
 */
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const REPO = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..", "..");
const QUANTUMCHEM = path.resolve(REPO, "..", "..");
const BUILD = path.join(QUANTUMCHEM, "_stage4_build", "slides");
const RUNTIME_NODE_MODULES =
  "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1213-1200-0_26.1213.1200.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules";
process.env.RUNTIME_NODE_MODULES = RUNTIME_NODE_MODULES;
process.env.ARTIFACT_TOOL_DOCS = path.join(
  RUNTIME_NODE_MODULES,
  "@oai",
  "artifact-tool",
  "docs",
  "presentations",
);

await fs.mkdir(BUILD, { recursive: true });
try {
  await fs.access(path.join(BUILD, "node_modules"));
} catch {
  await fs.symlink(RUNTIME_NODE_MODULES, path.join(BUILD, "node_modules"), "junction");
}

const originalBuilderPath = path.join(REPO, "06_defense", "scripts", "build_slides.mjs");
const scriptPath = path.join(REPO, "06_defense", "speaker_script_ru.md");
let source = await fs.readFile(originalBuilderPath, "utf8");
const scriptText = await fs.readFile(scriptPath, "utf8");
const replicas = [...scriptText.matchAll(/^Реплика: (.+)$/gm)].map((match) => match[1]);

function mustReplace(from, to, expectedCount = 1) {
  const count = source.split(from).length - 1;
  if (count !== expectedCount) {
    throw new Error(`Expected ${expectedCount} occurrence(s) of ${JSON.stringify(from)}, found ${count}`);
  }
  source = source.split(from).join(to);
}

if (replicas.length !== 7) {
  throw new Error(`Expected 7 speaker-script replicas, found ${replicas.length}`);
}

const provenanceText =
  "Самостоятельная работа Цуй Чжихао. Данные проекта, код и результаты от Цуй Чжихао. " +
  "Цитируемые SDBS и BMRB являются публичными источниками.\n" +
  "Почта Цуй Чжихао на 25.12.2026: связанные код или результаты не поступили. " +
  "Публичный GitHub: https://github.com/cuiz12031-bot/quantumchem-camphor-nmr";
const coverProvenanceText =
  "Цуй Чжихао: самостоятельная работа; данные проекта, код и результаты от автора.\n" +
  "SDBS и BMRB: цитируемые публичные источники.\n" +
  "Почта на 25.12.2026: код или результаты не поступили.\n" +
  "GitHub: https://github.com/cuiz12031-bot/quantumchem-camphor-nmr";
const addNotesBlock =
  "function addNotes(slide, lines) {\n" +
  "  slide.speakerNotes.text = lines;\n" +
  "  slide.speakerNotes.setVisible(true);\n" +
  "}";
mustReplace(
  addNotesBlock,
  addNotesBlock +
    "\n\n" +
    "function addDataProvenance(slide, slideIndex) {\n" +
    "  textBox(slide, {\n" +
    '    name: "data-provenance-declaration",\n' +
    `    text: slideIndex === 0 ? ${JSON.stringify(coverProvenanceText)} : ${JSON.stringify(provenanceText)},\n` +
    "    left: 64,\n" +
    "    top: 4,\n" +
    "    width: slideIndex === 0 ? 590 : 1152,\n" +
    "    height: slideIndex === 0 ? 50 : 27,\n" +
    '    fontSize: slideIndex === 0 ? "8.5pt" : "9.5pt",\n' +
    '    color: slideIndex === 0 ? "#D6E5EF" : C.muted,\n' +
    "  });\n" +
    "}",
);
mustReplace(
  "for (const [index, slide] of presentation.slides.items.entries()) {\n" +
    "  const png = await presentation.export({",
  "for (const [index, slide] of presentation.slides.items.entries()) {\n" +
    "  addDataProvenance(slide, index);\n" +
    "  const png = await presentation.export({",
);

mustReplace(
  "  textBox(slide, {\n" +
    '    name: "course-kicker",\n' +
    '    text: "КУРСОВОЙ ПРОЕКТ • ТЕМА 10",\n' +
    "    left: 64,\n" +
    "    top: 56,",
  "  textBox(slide, {\n" +
    '    name: "course-kicker",\n' +
    '    text: "КУРСОВОЙ ПРОЕКТ • ТЕМА 10",\n' +
    "    left: 64,\n" +
    "    top: 72,",
);

mustReplace(
  'const BUILD = path.join(WORKSPACE, "_stage3_build", "slides");',
  'const BUILD = path.join(WORKSPACE, "_stage4_build", "slides");',
);
mustReplace(
  'const FINAL_PPTX = path.join(REPO, "06_defense", "slides.pptx");',
  'const FINAL_PPTX = path.join(REPO, "06_defense", "slides_stage4_v1.pptx");',
);
mustReplace(
  'text: "Цуй Чжихао (Александр)\\n24.12.2026",',
  'text: "Цуй Чжихао (Александр)\\n25.12.2026",',
);
mustReplace(
  'text: "¹³C: TZVP → pcSseg-2\\nMAE 1,7340 ppm\\nC2 max 7,4430 ppm",',
  'text: "¹³C: mean |Δδ|\\n1,7340 ppm; C2 max\\n7,4430 ppm",',
);
mustReplace(
  'text: "¹H почти сходится\\nMAE 0,0232 ppm\\nmax 0,0329 ppm (H17)",',
  'text: "¹H почти сходится\\nmean |Δδ| 0,0232 ppm\\nmax 0,0329 ppm (H17)",',
);
mustReplace(
  '"Время: 1:05. Сначала ¹H, затем ¹³C. Показать, что базис и среда меняют не только MAE, но и отдельные атомы.",',
  '"Время: 1:05. Сначала ¹H, затем ¹³C. Показать различие между изменением атомного сдвига и MAE относительно эксперимента.",',
);
mustReplace(
  '05_report/final_draft_ru.docx.',
  '05_report/final_draft_ru_stage4_v1.docx.',
);

let notesIndex = 0;
source = source.replace(/  addNotes\(slide, \[[\s\S]*?\n  \]\);/g, (block) => {
  if (notesIndex >= replicas.length) {
    throw new Error("More addNotes blocks than speaker-script replicas");
  }
  const line = JSON.stringify(`Реплика: ${replicas[notesIndex]}`);
  notesIndex += 1;
  return block.replace(/\n  \]\);$/, `,\n    ${line}\n  ]);`);
});
if (notesIndex !== replicas.length) {
  throw new Error(`Inserted ${notesIndex} replicas into ${replicas.length} notes blocks`);
}

const generatedPath = path.join(BUILD, "build_slides_stage4_generated.mjs");
await fs.writeFile(generatedPath, source, "utf8");
await fs.rm(path.join(BUILD, "slides.validation.json"), { force: true });
await import(pathToFileURL(generatedPath).href);
