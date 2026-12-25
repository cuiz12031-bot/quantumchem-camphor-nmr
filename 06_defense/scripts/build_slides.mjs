import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const WORKSPACE = "C:/Users/Cui Zhihao/QuantumChem";
const REPO = path.join(WORKSPACE, "github", "QuantumChem");
const BUILD = path.join(WORKSPACE, "_stage3_build", "slides");
const RENDER = path.join(BUILD, "rendered");
const SKILL_DIR =
  "C:/Users/Cui Zhihao/.codex/plugins/cache/openai-primary-runtime/presentations/26.1213.12000/skills/presentations";
const RUNTIME_PYTHON =
  "C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1213-1200-0_26.1213.1200.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe";
const FINAL_PPTX = path.join(REPO, "06_defense", "slides.pptx");
const DRAFT_PPTX = path.join(BUILD, "slides_draft.pptx");
const CANDIDATE_PPTX = path.join(BUILD, "slides_candidate.pptx");

const C = {
  navy: "#17324D",
  blue: "#2D6A8A",
  lightBlue: "#E8F0F5",
  paleBlue: "#F3F7FA",
  orange: "#C96A1B",
  paleOrange: "#FBEFE4",
  green: "#39755A",
  paleGreen: "#E8F3EC",
  red: "#A33F3F",
  paleRed: "#F8E8E8",
  text: "#1F2933",
  muted: "#596775",
  border: "#C8D2DA",
  white: "#FFFFFF",
  background: "#F7F9FB",
};

await fs.mkdir(RENDER, { recursive: true });
await fs.rm(DRAFT_PPTX, { force: true });
await fs.rm(CANDIDATE_PPTX, { force: true });
await fs.rm(FINAL_PPTX, { force: true });

const presentation = Presentation.create({
  slideSize: { width: 1280, height: 720 },
});

function textBox(
  slide,
  {
    name,
    text,
    left,
    top,
    width,
    height,
    fontSize = "19pt",
    color = C.text,
    bold = false,
    italic = false,
    fill = "none",
    line = { style: "solid", fill: "none", width: 0 },
  },
) {
  const shape = slide.shapes.add({
    name,
    geometry: "textbox",
    position: { left, top, width, height },
    fill,
    line,
  });
  shape.text = text;
  shape.text.style = {
    fontFamily: "Arial",
    fontSize,
    color,
    bold,
    italic,
  };
  return shape;
}

function rectangle(slide, { name, left, top, width, height, fill, lineFill = "none" }) {
  return slide.shapes.add({
    name,
    geometry: "rect",
    position: { left, top, width, height },
    fill,
    line: { style: "solid", fill: lineFill, width: lineFill === "none" ? 0 : 1 },
  });
}

async function addImage(slide, { name, alt, fileName, left, top, width, height, fit = "contain" }) {
  const imagePath = path.join(REPO, "04_analysis", fileName);
  const bytes = await fs.readFile(imagePath);
  slide.images.add({
    name,
    blob: bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength),
    contentType: "image/png",
    alt,
    fit,
    position: { left, top, width, height },
  });
}

function background(slide, fill = C.background) {
  slide.background.fill = fill;
}

function addTitle(slide, title, number, subtitle = null) {
  textBox(slide, {
    name: "slide-title",
    text: title,
    left: 64,
    top: 36,
    width: 1152,
    height: 54,
    fontSize: "31pt",
    color: C.navy,
    bold: true,
  });
  if (subtitle) {
    textBox(slide, {
      name: "slide-subtitle",
      text: subtitle,
      left: 66,
      top: 92,
      width: 1100,
      height: 34,
      fontSize: "18pt",
      color: C.muted,
    });
  }
  rectangle(slide, {
    name: "title-rule",
    left: 64,
    top: 130,
    width: 1152,
    height: 3,
    fill: C.blue,
  });
  textBox(slide, {
    name: "page-number",
    text: `${number} / 7`,
    left: 1155,
    top: 686,
    width: 70,
    height: 20,
    fontSize: "11pt",
    color: C.muted,
  });
}

function addSource(slide, text) {
  textBox(slide, {
    name: "source-line",
    text,
    left: 64,
    top: 684,
    width: 1080,
    height: 22,
    fontSize: "10.5pt",
    color: C.muted,
    italic: true,
  });
}

function addNotes(slide, lines) {
  slide.speakerNotes.text = lines;
  slide.speakerNotes.setVisible(true);
}

// Slide 1: question and subject.
{
  const slide = presentation.slides.add();
  background(slide, C.navy);
  rectangle(slide, {
    name: "structure-panel",
    left: 710,
    top: 0,
    width: 570,
    height: 720,
    fill: C.white,
  });
  textBox(slide, {
    name: "course-kicker",
    text: "КУРСОВОЙ ПРОЕКТ • ТЕМА 10",
    left: 64,
    top: 56,
    width: 560,
    height: 28,
    fontSize: "15pt",
    color: "#B8D4E4",
    bold: true,
  });
  textBox(slide, {
    name: "cover-title",
    text: "Умеет ли DFT\nоднозначно отнести\nЯМР камфоры?",
    left: 64,
    top: 132,
    width: 590,
    height: 230,
    fontSize: "38pt",
    color: C.white,
    bold: true,
  });
  textBox(slide, {
    name: "cover-subtitle",
    text: "Точность ¹H и ¹³C, линейная калибровка\nи границы отнесения сигналов",
    left: 66,
    top: 390,
    width: 560,
    height: 88,
    fontSize: "21pt",
    color: "#D6E5EF",
  });
  rectangle(slide, {
    name: "cover-accent",
    left: 64,
    top: 512,
    width: 92,
    height: 5,
    fill: "#E39A55",
  });
  textBox(slide, {
    name: "cover-author",
    text: "Цуй Чжихао (Александр)\n24.12.2026",
    left: 64,
    top: 552,
    width: 420,
    height: 68,
    fontSize: "17pt",
    color: C.white,
  });
  const imageBytes = await fs.readFile(path.join(REPO, "06_defense", "assets", "camphor_numbered_structure.png"));
  slide.images.add({
    name: "numbered-camphor",
    blob: imageBytes.buffer.slice(imageBytes.byteOffset, imageBytes.byteOffset + imageBytes.byteLength),
    contentType: "image/png",
    alt: "Нумерованная структура природной (1R,4R)-(+)-камфоры: C1–C10, O11, H12–H27",
    fit: "contain",
    position: { left: 738, top: 94, width: 510, height: 430 },
  });
  textBox(slide, {
    name: "cover-image-caption",
    text: "C1–C10 • O11 • H12–H27\nОдна жесткая конформация",
    left: 790,
    top: 565,
    width: 400,
    height: 68,
    fontSize: "17pt",
    color: C.navy,
    bold: true,
  });
  addNotes(slide, [
    "Время: 0:35. Цель: сформулировать вопрос и показать объект.",
    "Тезис: проверяем не только MAE, но и то, следует ли из близости числа уникальное экспериментальное отнесение.",
    "Риски отнесения: для ¹H SDBS не дает атомной карты; для ¹³C пара C8/C9 имеет код неоднозначности BMRB 4.",
    "中文备注：35 秒。先提出问题，再说明编号结构；强调数值接近不等于实验唯一确认，¹H 缺原子映射，¹³C 的 C8/C9 有 BMRB 代码 4。",
    "Источник: 01_structure/camphor_numbered.png; atom_mapping.csv.",
  ]);
}

// Slide 2: method and numbering.
{
  const slide = presentation.slides.add();
  background(slide);
  addTitle(slide, "Одна фиксированная цепочка расчета", 2, "ORCA 6.1.1 • B3LYP-D3(BJ)/def2-SVP geometry • GIAO NMR");
  const stepTable = slide.tables.add({
    rows: 2,
    columns: 4,
    left: 64,
    top: 162,
    width: 760,
    height: 118,
    values: [
      ["1  Геометрия", "2  GIAO", "3  TMS", "4  Сравнение"],
      [
        "B3LYP-D3(BJ)\ndef2-SVP",
        "B3LYP/def2-TZVP\nгаз, 1 конформер",
        "тот же уровень;\n4 C + 12 H",
        "δ = σср(TMS) − σ",
      ],
    ],
  });
  stepTable.borders.assign({ style: "solid", fill: C.border, width: 1 });
  for (let row = 0; row < 2; row += 1) {
    for (let col = 0; col < 4; col += 1) {
      const cell = stepTable.getCell(row, col);
      cell.fill = row === 0 ? C.navy : C.white;
      cell.text.style = {
        fontFamily: "Arial",
        fontSize: row === 0 ? "17pt" : "15.5pt",
        bold: row === 0,
        color: row === 0 ? C.white : C.text,
      };
    }
  }
  textBox(slide, {
    name: "geometry-check",
    text: "81 колебательная мода • 0 мнимых\nωmin = 107,95 cm⁻¹",
    left: 64,
    top: 305,
    width: 760,
    height: 95,
    fontSize: "18pt",
    color: C.text,
  });
  rectangle(slide, {
    name: "formula-panel",
    left: 64,
    top: 424,
    width: 760,
    height: 190,
    fill: C.lightBlue,
  });
  textBox(slide, {
    name: "formula",
    text: "δ = mean[σ(TMS)] − σ(sample)",
    left: 92,
    top: 455,
    width: 700,
    height: 58,
    fontSize: "28pt",
    color: C.navy,
    bold: true,
  });
  textBox(slide, {
    name: "matched-reference",
    text: "TMS не заимствуется: тот же функционал, базис, фаза/растворитель и эталонная геометрия.",
    left: 92,
    top: 526,
    width: 690,
    height: 56,
    fontSize: "18pt",
    color: C.text,
  });
  const imageBytes = await fs.readFile(path.join(REPO, "06_defense", "assets", "camphor_numbered_structure.png"));
  slide.images.add({
    name: "method-numbering",
    blob: imageBytes.buffer.slice(imageBytes.byteOffset, imageBytes.byteOffset + imageBytes.byteLength),
    contentType: "image/png",
    alt: "Нумерация атомов камфоры для расчетов",
    fit: "contain",
    position: { left: 876, top: 158, width: 330, height: 338 },
  });
  textBox(slide, {
    name: "numbering-note",
    text: "10 атомов ¹³C\n16 атомов ¹H\n10 окружений ¹H для MAE",
    left: 888,
    top: 510,
    width: 330,
    height: 88,
    fontSize: "17.5pt",
    color: C.navy,
    bold: true,
  });
  addSource(slide, "Метод и геометрия: method_baseline.md; stage1_handover.md; atom_mapping.csv.");
  addNotes(slide, [
    "Время: 0:55. Пройти цепочку слева направо и показать формулу сдвига.",
    "Тезис: TMS рассчитывается на каждом сопоставимом уровне, а не переносится из другого базиса, функционала или растворителя.",
    "Числа: 81 мода, 0 мнимых; TMS — 4 C и 12 H; 10 C и 16 H камфоры прослеживаются, для MAE ¹H используются 10 окружений.",
    "Риски: газ является основным уровнем, CPCM — отдельная проверка; SDBS ¹H и BMRB ¹³C не смешиваются.",
    "中文备注：55 秒。按四步说明固定流程；强调每个级别重算 TMS，樟脑 10C/16H 全保留；MAE 的 1H n=10 是 7 个单个氢加 3 个甲基组平均。",
    "Источник: 00_admin/method_baseline.md; 00_admin/stage1_handover.md.",
  ]);
}

// Slide 3: parameter checks.
{
  const slide = presentation.slides.add();
  background(slide);
  addTitle(slide, "Настройки меняют сдвиг, но не основную схему", 3, "Проверки выполнены раздельно: базис, функционал и растворитель");
  await addImage(slide, {
    name: "sensitivity-figure",
    alt: "Среднее и максимальное абсолютное изменение химического сдвига при смене базиса, функционала и растворителя",
    fileName: "final_shift_sensitivity.png",
    left: 46,
    top: 154,
    width: 820,
    height: 430,
  });
  rectangle(slide, {
    name: "basis-callout",
    left: 886,
    top: 160,
    width: 330,
    height: 116,
    fill: C.paleOrange,
  });
  textBox(slide, {
    name: "basis-callout-text",
    text: "¹³C: TZVP → pcSseg-2\nMAE 1,7340 ppm\nC2 max 7,4430 ppm",
    left: 906,
    top: 176,
    width: 292,
    height: 82,
    fontSize: "17.5pt",
    color: C.text,
  });
  rectangle(slide, {
    name: "proton-callout",
    left: 886,
    top: 292,
    width: 330,
    height: 104,
    fill: C.lightBlue,
  });
  textBox(slide, {
    name: "proton-callout-text",
    text: "¹H почти сходится\nMAE 0,0232 ppm\nmax 0,0329 ppm (H17)",
    left: 906,
    top: 308,
    width: 292,
    height: 72,
    fontSize: "17.5pt",
    color: C.text,
  });
  rectangle(slide, {
    name: "solvent-callout",
    left: 886,
    top: 412,
    width: 330,
    height: 120,
    fill: C.paleGreen,
  });
  textBox(slide, {
    name: "solvent-callout-text",
    text: "CPCM(chloroform), mean\n¹³C 1,6387; C2 max 8,2390\n¹H 0,0733 ppm",
    left: 906,
    top: 428,
    width: 292,
    height: 88,
    fontSize: "15.5pt",
    color: C.text,
  });
  addSource(slide, "final_shift_sensitivity.csv; basis_convergence.csv; functional.csv; solvent.csv.");
  addNotes(slide, [
    "Время: 1:05. Сначала ¹H, затем ¹³C. Показать, что базис и среда меняют не только MAE, но и отдельные атомы.",
    "Тезис: ¹H почти сходится, ¹³C — нет; C2 особенно чувствителен к базису и CPCM.",
    "Числа: ¹H TZVP→pcSseg-2 0,0232/0,0329 ppm; ¹³C 1,7340/7,4430 ppm; CPCM ¹³C mean 1,6387, C2 max 8,2390 ppm.",
    "Риски отнесения: изменения метода не устраняют неоднозначность C8/C9 и условность ¹H-карты SDBS.",
    "中文备注：65 秒。1H 已接近基组收敛，13C 未收敛且 C2 最敏感；CPCM 对 13C 平均 1.6387 ppm、C2 最大 8.2390 ppm。不要把不同方法混成一个数据集。",
    "Источник: 04_analysis/final_shift_sensitivity.csv.",
  ]);
}

// Slide 4: 1H results.
{
  const slide = presentation.slides.add();
  background(slide);
  addTitle(slide, "¹H: MAE мала, но отнесение остается условным", 4, "SDBS No. 4329 • 10 окружений • F/G и метильные сигналы требуют оговорки");
  await addImage(slide, {
    name: "proton-accuracy",
    alt: "Расчетные и экспериментальные сдвиги ¹H до и после внутривыборочной линейной калибровки",
    fileName: "final_plot_1H.png",
    left: 44,
    top: 158,
    width: 820,
    height: 426,
  });
  textBox(slide, {
    name: "proton-metrics",
    text: "n = 10 окружений\nMAE 0,1068 ppm\nmax 0,1870 ppm\nMAE после корр.: 0,0305\nLOO 0,0388 ppm",
    left: 888,
    top: 160,
    width: 325,
    height: 172,
    fontSize: "18pt",
    color: C.navy,
    bold: true,
  });
  rectangle(slide, {
    name: "proton-ambiguity-panel",
    left: 882,
    top: 350,
    width: 334,
    height: 230,
    fill: C.paleRed,
  });
  textBox(slide, {
    name: "proton-ambiguity-text",
    text: "Границы отнесения\nF/G: 1,370 ppm\nC8/C9 — пара\nC10 — предварительно\nSDBS: нет атомной карты,\nинтегралов и мультиплетности",
    left: 900,
    top: 370,
    width: 298,
    height: 190,
    fontSize: "16.5pt",
    color: C.text,
  });
  addSource(slide, "assignment_1H.csv; mae.csv; linear_fit.csv; exp_1H.csv.");
  addNotes(slide, [
    "Время: 1:05. Начать с MAE, затем сразу перейти к условности карты.",
    "Тезис: ¹H-точность численно хорошая, но SDBS не подтверждает индивидуальный атом водорода.",
    "Числа: n=10 окружений; MAE 0,1068 ppm; max 0,1870 ppm для предварительного H12–D; после внутривыборочной коррекции 0,0305; LOO 0,0388 ppm.",
    "Неоднозначность ¹H: F/G имеют одинаковое округленное положение 1,370 ppm; C8/C9 — код BMRB 4; C10 также предварителен; интегралы и мультиплетность SDBS не задает.",
    "中文备注：65 秒。n=10 环境；直接 MAE 0.1068、最大 0.1870；校正后 0.0305、LOO 0.0388。所有逐峰归属只作暂定，F/G 重叠，C8/C9 歧义。",
    "Источник: 04_analysis/assignment_1H.csv; mae.csv.",
  ]);
}

// Slide 5: 13C results.
{
  const slide = presentation.slides.add();
  background(slide);
  addTitle(slide, "¹³C: C1 — главный выброс, C8/C9 не разделяется", 5, "BMRB bmse001230 • 10 C • BMRB и расчетный порядок различаются");
  await addImage(slide, {
    name: "carbon-accuracy",
    alt: "Расчетные и экспериментальные сдвиги ¹³C до и после внутривыборочной калибровки",
    fileName: "final_plot_13C.png",
    left: 44,
    top: 154,
    width: 820,
    height: 430,
  });
  textBox(slide, {
    name: "carbon-metrics",
    text: "n = 10 атомов C\nMAE 4,8408 ppm\nmax 15,6864 ppm (C1)\nMAE после корр.: 2,8933\nLOO 3,5224 ppm",
    left: 888,
    top: 158,
    width: 325,
    height: 174,
    fontSize: "18pt",
    color: C.navy,
    bold: true,
  });
  rectangle(slide, {
    name: "carbon-status-panel",
    left: 882,
    top: 348,
    width: 334,
    height: 234,
    fill: C.lightBlue,
  });
  textBox(slide, {
    name: "carbon-status-text",
    text: "Поддерживается\nC2; C5, C6, C10\n\nНе подтверждает расчет\nC1/C7; C3/C4\n\nC8/C9 — код 4",
    left: 900,
    top: 366,
    width: 298,
    height: 198,
    fontSize: "16pt",
    color: C.text,
  });
  addSource(slide, "assignment_13C_stage3.csv; assignment_13C.csv; exp_13C.csv; numbering_check.md.");
  addNotes(slide, [
    "Время: 1:15. Отделить карбонильный C2 от алифатических сигналов и не строить единственную таблицу по расчетному рангу.",
    "Тезис: C1 — систематический выброс; C1/C7 и C3/C4 меняются используемым расчетным порядком.",
    "Числа: n=10; MAE 4,8408 ppm; max 15,6864 ppm для C1; после калибровки 2,8933; LOO 3,5224 ppm.",
    "Неоднозначность ¹³C: C8/C9 имеют код BMRB 4; обмен дает альтернативные отклонения +1,1899 и +2,6844 ppm; C1/C7 и C3/C4 экспериментально уникальны в BMRB, но расчет их не подтверждает.",
    "中文备注：75 秒。13C 直接 MAE 4.8408、最大 C1 15.6864；校正后 2.8933、LOO 3.5224。C2/C5/C6/C10 受支持；C1/C7、C3/C4 排序不确认；C8/C9 仍歧义。",
    "Источник: 04_analysis/assignment_13C_stage3.csv; 05_report/section_2C.md.",
  ]);
}

// Slide 6: calibration and model comparison.
{
  const slide = presentation.slides.add();
  background(slide);
  addTitle(slide, "Калибровка снижает MAE только внутри выборки", 6, "Прямая ошибка, внутривыборочная коррекция и LOO — разные величины");
  await addImage(slide, {
    name: "model-mae",
    alt: "Сравнение прямой и скорректированной MAE для основного результата, базисов, функционалов и CPCM",
    fileName: "final_comparison_mae.png",
    left: 34,
    top: 145,
    width: 790,
    height: 495,
  });
  rectangle(slide, {
    name: "fit-panel",
    left: 838,
    top: 158,
    width: 376,
    height: 188,
    fill: C.paleGreen,
  });
  textBox(slide, {
    name: "fit-text",
    text: "σ = a + b δexp\n¹H: a 31,65151, b −0,96736\nR² 0,99481\n¹³C: a 177,99905, b −1,00296\nR² 0,99286",
    left: 858,
    top: 176,
    width: 336,
    height: 148,
    fontSize: "17pt",
    color: C.text,
  });
  rectangle(slide, {
    name: "interpretation-panel",
    left: 838,
    top: 368,
    width: 376,
    height: 218,
    fill: C.paleRed,
  });
  textBox(slide, {
    name: "interpretation-text",
    text: "MAE после калибровки\n¹H 0,0305; ¹³C 2,8933 ppm\nLOO: 0,0388; 3,5224 ppm\n\nPBE0 ¹³C 4,0622\nTPSSh ¹H 0,0928\nCPCM ¹H 0,0663, ¹³C 6,1563",
    left: 856,
    top: 386,
    width: 338,
    height: 190,
    fontSize: "15.5pt",
    color: C.text,
  });
  textBox(slide, {
    name: "post-hoc-warning",
    text: "Не выбирать модель по MAE задним числом.",
    left: 848,
    top: 600,
    width: 360,
    height: 38,
    fontSize: "14.5pt",
    color: C.red,
    bold: true,
  });
  addSource(slide, "mae.csv; linear_fit.csv; final_comparison_mae.png.");
  addNotes(slide, [
    "Время: 1:15. Объяснить формулу и различие sample-in и LOO.",
    "Тезис: большая коррекция — свойство подгонки по тем же 10 точкам; LOO показывает ухудшение, а C1 остается большим выбросом.",
    "Числа: ¹H 0,1068→0,0305, LOO 0,0388; ¹³C 4,8408→2,8933, LOO 3,5224 ppm. После калибровки максимум ¹³C еще 11,9356 ppm.",
    "Сравнение: PBE0 ¹³C 4,0622; TPSSh ¹H 0,0928; CPCM ¹H 0,0663 и ¹³C 6,1563 ppm. Меньшая экспериментальная MAE не разрешает менять заранее объявленный основной метод.",
    "中文备注：75 秒。样本内校正 1H 0.1068→0.0305、13C 4.8408→2.8933；LOO 0.0388/3.5224，校正后 13C 最大仍 11.9356。模型数值不用于事后挑选方法来迎合实验。",
    "Источник: 04_analysis/mae.csv; 04_analysis/linear_fit.csv.",
  ]);
}

// Slide 7: conclusions and confidence.
{
  const slide = presentation.slides.add();
  background(slide);
  addTitle(slide, "Что можно утверждать после полного сравнения", 7, "Точность выше там, где структура и второй источник подтверждают сигнал");
  const statusTable = slide.tables.add({
    rows: 4,
    columns: 3,
    left: 64,
    top: 170,
    width: 790,
    height: 330,
    columnTracks: [
      { mode: "fixed", value: 245 },
      { mode: "fixed", value: 210 },
      { mode: "fixed", value: 335 },
    ],
    values: [
      ["Уровень", "Сигналы", "Основание"],
      ["Высокий", "C2; C5, C6, C10", "BMRB однозначно + порядок расчета"],
      ["Средний", "C1/C7; C3/C4", "BMRB однозначно, расчет не подтверждает"],
      ["Предварительный", "C8/C9; F/G; остальные ¹H", "код 4, перекрывание, нет атомной карты"],
    ],
  });
  statusTable.borders.assign({ style: "solid", fill: C.border, width: 1 });
  for (let row = 0; row < 4; row += 1) {
    for (let col = 0; col < 3; col += 1) {
      const cell = statusTable.getCell(row, col);
      cell.fill =
        row === 0
          ? C.navy
          : row === 1
            ? C.paleGreen
            : row === 2
              ? C.paleOrange
              : C.paleRed;
      cell.text.style = {
        fontFamily: "Arial",
        fontSize: row === 0 ? "17pt" : "15.5pt",
        bold: row === 0 || col === 0,
        color: row === 0 ? C.white : C.text,
      };
    }
  }
  rectangle(slide, {
    name: "final-metrics-panel",
    left: 890,
    top: 170,
    width: 326,
    height: 190,
    fill: C.lightBlue,
  });
  textBox(slide, {
    name: "final-metrics-text",
    text: "MAE, ppm\n¹H: 0,1068 → 0,0305\n¹³C: 4,8408 → 2,8933\nLOO: 0,0388 / 3,5224",
    left: 910,
    top: 190,
    width: 286,
    height: 148,
    fontSize: "18pt",
    color: C.navy,
    bold: true,
  });
  textBox(slide, {
    name: "final-claim",
    text: "DFT помогает отнесению.\nОдин расчет не заменяет\nструктурное и экспериментальное\nдоказательство.",
    left: 886,
    top: 410,
    width: 332,
    height: 148,
    fontSize: "22pt",
    color: C.red,
    bold: true,
  });
  addSource(slide, "assignment_1H.csv; assignment_13C_stage3.csv; mae.csv; linear_fit.csv; 05_report/final_draft_ru.docx.");
  addNotes(slide, [
    "Время: 0:55. Закончить тремя уровнями доверия и одной главной мыслью.",
    "Тезис: DFT поддерживает отнесение, но не заменяет экспериментальную структурную информацию.",
    "Числа: ¹H 0,1068→0,0305; ¹³C 4,8408→2,8933 ppm; LOO 0,0388/3,5224 ppm.",
    "Неоднозначности: C1/C7 и C3/C4 не подтверждены расчетом; C8/C9 — код 4; F/G перекрываются; отдельные ¹H-пики SDBS не имеют атомной карты.",
    "中文备注：55 秒。用三个置信层级收束：高/中/暂定；强调 DFT 辅助归属但不能替代结构实验；重复主要 MAE 与 LOO。",
    "Источник: 04_analysis/assignment_1H.csv; assignment_13C_stage3.csv; mae.csv.",
  ]);
}

for (const [index, slide] of presentation.slides.items.entries()) {
  const png = await presentation.export({
    slide,
    format: "png",
    scale: 1,
  });
  await fs.writeFile(
    path.join(RENDER, `slide-${String(index + 1).padStart(2, "0")}.png`),
    new Uint8Array(await png.arrayBuffer()),
  );
}

const draft = await PresentationFile.exportPptx(presentation);
await draft.save(CANDIDATE_PPTX);
await fs.copyFile(CANDIDATE_PPTX, DRAFT_PPTX);

const { finalizePresentation } = await import(
  pathToFileURL(path.join(SKILL_DIR, "container_tools", "artifact_tool_utils.mjs")).href
);

const result = await finalizePresentation({
  workspaceDir: WORKSPACE,
  candidatePath: CANDIDATE_PPTX,
  finalPath: FINAL_PPTX,
  pythonExecutable: RUNTIME_PYTHON,
  integrityValidatorPath: path.join(
    SKILL_DIR,
    "container_tools",
    "inspect_presentation_package_integrity.py",
  ),
  layoutValidatorPath: path.join(
    SKILL_DIR,
    "container_tools",
    "inspect_presentation_layout_geometry.py",
  ),
  layoutArgs: [
    "--validate-bullet-geometry",
    "--cover-role",
    "cover",
    "--require-native-table-slide",
    "2",
    "--require-native-table-slide",
    "7",
  ],
  explicitTotalSlideCount: 7,
  requiredNativeTableOwnerSlides: [2, 7],
  fontPolicy: { basis: "design", families: ["Arial"] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(BUILD, "slides.validation.json"),
});

console.log(JSON.stringify(result, null, 2));
console.log(`Final PPTX: ${FINAL_PPTX}`);
