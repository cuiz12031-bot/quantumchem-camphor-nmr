"""Build the Chinese and Russian final reports from the Stage 3 CSV evidence."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
ANALYSIS = ROOT / "04_analysis"
REPORT = ROOT / "05_report"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def by_key(rows: list[dict[str, str]], *keys: str) -> dict[tuple[str, ...], dict[str, str]]:
    return {tuple(row[key] for key in keys): row for row in rows}


def number(value: str | float, decimals: int, russian: bool, signed: bool = False) -> str:
    numeric = float(value)
    if signed:
        text = f"{numeric:+.{decimals}f}"
    else:
        text = f"{numeric:.{decimals}f}"
    if russian:
        text = text.replace(".", ",")
    return text.replace("-", "−")


def compact_number(value: str | float, decimals: int, russian: bool) -> str:
    text = f"{float(value):.{decimals}f}"
    return text.replace(".", ",") if russian else text


def set_cell_shading(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = properties.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        properties.append(shading)
    shading.set(qn("w:fill"), fill)


def set_cell_margins(cell, top: int = 55, start: int = 70, bottom: int = 55, end: int = 70) -> None:
    properties = cell._tc.get_or_add_tcPr()
    margins = properties.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        properties.append(margins)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row) -> None:
    properties = row._tr.get_or_add_trPr()
    element = OxmlElement("w:tblHeader")
    element.set(qn("w:val"), "true")
    properties.append(element)


def set_col_width(cell, width_cm: float) -> None:
    cell.width = Cm(width_cm)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_width = tc_pr.find(qn("w:tcW"))
    if tc_width is None:
        tc_width = OxmlElement("w:tcW")
        tc_pr.append(tc_width)
    tc_width.set(qn("w:w"), str(int(width_cm * 567)))
    tc_width.set(qn("w:type"), "dxa")


def set_run_font(run, *, size: float = 10.9, bold: bool = False, italic: bool = False, mono: bool = False) -> None:
    run.bold = bold
    run.italic = italic
    run.font.name = "Consolas" if mono else "Times New Roman"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor(0, 0, 0)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.extend([begin, instruction, separate, placeholder, end])
    set_run_font(run, size=8)


def configure_document(document: Document, language: str) -> None:
    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.55)
    section.bottom_margin = Cm(1.45)
    section.left_margin = Cm(1.75)
    section.right_margin = Cm(1.65)
    section.header_distance = Cm(0.55)
    section.footer_distance = Cm(0.55)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "SimSun")
    normal.font.size = Pt(10.9)
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(4.9)
    normal.paragraph_format.line_spacing = 1.22

    for style_name, size, before, after in (
        ("Title", 16, 0, 8),
        ("Heading 1", 12.2, 7, 3),
        ("Heading 2", 10.5, 5, 2),
    ):
        style = document.styles[style_name]
        style.font.name = "Times New Roman"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "SimHei")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    header_text = (
        "量子化学方法描述分子与晶体体系性质 · 项目 10 · 樟脑 NMR"
        if language == "zh"
        else "Квантово-химические методы описания свойств молекулярных и кристаллических систем · Проект 10 · ЯМР камфоры"
    )
    run = header.add_run(header_text)
    set_run_font(run, size=7.5)
    add_page_number(section.footer.paragraphs[0])


def add_body(document: Document, text: str, *, keep: bool = False, italic: bool = False) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.keep_together = keep
    run = paragraph.add_run(text)
    set_run_font(run, italic=italic)


def add_lead_paragraph(document: Document, lead: str, text: str) -> None:
    paragraph = document.add_paragraph()
    run = paragraph.add_run(lead + " ")
    set_run_font(run, bold=True)
    run = paragraph.add_run(text)
    set_run_font(run)


def add_caption(document: Document, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.paragraph_format.keep_with_next = True
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run(text)
    set_run_font(run, size=8.2, italic=True)


def add_table(
    document: Document,
    headers: list[str],
    rows: list[list[str]],
    widths: list[float],
    *,
    font_size: float = 7.5,
    align_right_from: int | None = None,
) -> None:
    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.style = "Table Grid"
    header_row = table.rows[0]
    set_repeat_table_header(header_row)
    for index, (cell, text) in enumerate(zip(header_row.cells, headers)):
        set_col_width(cell, widths[index])
        set_cell_shading(cell, "DCE6F1")
        set_cell_margins(cell)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(text)
        set_run_font(run, size=font_size, bold=True)
    for row_index, values in enumerate(rows):
        row = table.add_row()
        for column_index, (cell, text) in enumerate(zip(row.cells, values)):
            set_col_width(cell, widths[column_index])
            set_cell_margins(cell)
            if row_index % 2 == 1:
                set_cell_shading(cell, "F5F7FA")
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            if align_right_from is not None and column_index >= align_right_from:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = paragraph.add_run(text)
            set_run_font(run, size=font_size)
    document.add_paragraph().paragraph_format.space_after = Pt(0)


def add_figure(document: Document, image_path: Path, width_cm: float, caption: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.keep_together = True
    paragraph.paragraph_format.space_after = Pt(1)
    run = paragraph.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    caption_paragraph = document.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.space_after = Pt(4)
    run = caption_paragraph.add_run(caption)
    set_run_font(run, size=8.2, italic=True)


def set_document_properties(document: Document, language: str) -> None:
    document.core_properties.title = (
        "樟脑 1H/13C NMR 最终报告"
        if language == "zh"
        else "Итоговый отчет по ЯМР 1H/13C камфоры"
    )
    document.core_properties.subject = "QuantumChem camphor NMR project, Stage 3"
    document.core_properties.author = "Cui Zhihao"
    document.core_properties.keywords = "camphor, NMR, GIAO, B3LYP, def2-TZVP, CPCM"


def build(language: str) -> Path:
    russian = language == "ru"
    document = Document()
    configure_document(document, language)
    set_document_properties(document, language)

    metrics = read_csv(ANALYSIS / "mae.csv")
    fits = read_csv(ANALYSIS / "linear_fit.csv")
    sensitivity = read_csv(ANALYSIS / "final_shift_sensitivity.csv")
    assignment_1h = read_csv(ANALYSIS / "assignment_1H.csv")
    assignment_13c = read_csv(ANALYSIS / "assignment_13C_stage3.csv")
    metric_by_key = by_key(metrics, "nucleus", "dataset")
    fit_by_key = by_key(fits, "nucleus", "dataset")
    sensitivity_by_key = by_key(sensitivity, "nucleus", "contrast")
    main_id = "main:B3LYP/def2-TZVP:gas"
    main_1h = metric_by_key[("1H", main_id)]
    main_13c = metric_by_key[("13C", main_id)]
    fit_1h = fit_by_key[("1H", main_id)]
    fit_13c = fit_by_key[("13C", main_id)]

    title = (
        "樟脑的 ¹H/¹³C NMR 化学位移：DFT 精度、线性校正与最终信号归属"
        if not russian
        else "Химические сдвиги ¹H/¹³C камфоры: точность DFT, линейная коррекция и итоговое отнесение сигналов"
    )
    paragraph = document.add_paragraph(style="Title")
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(title)
    set_run_font(run, size=16, bold=True)

    subtitle = (
        "最终报告 · 阶段 3 · 2026-12-24"
        if not russian
        else "Итоговый отчет · этап 3 · 24.12.2026"
    )
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(subtitle)
    set_run_font(run, size=10, italic=True)

    metadata_headers = ["项目", "内容"] if not russian else ["Поле", "Значение"]
    metadata_rows = (
        [
            ["课程", "量子化学方法描述分子与晶体体系性质"],
            ["项目", "项目 10：有机分子的 NMR 谱——化学位移与信号归属"],
            ["分子", "天然 (1R,4R)-(+)-樟脑，C₁₀H₁₆O，一个固定构象"],
            ["执行者", "崔智豪（Цуй Чжихао / Александр）"],
            ["教师", "Собалев Сергей Александрович"],
            ["日期", "2026-12-24"],
        ]
        if not russian
        else [
            ["Курс", "Квантово-химические методы описания свойств молекулярных и кристаллических систем"],
            ["Проект", "Проект 10: ЯМР-спектры органической молекулы — химические сдвиги и отнесение сигналов"],
            ["Молекула", "Природная (1R,4R)-(+)-камфора, C₁₀H₁₆O, одна фиксированная конформация"],
            ["Исполнитель", "Цуй Чжихао (Александр)"],
            ["Преподаватель", "Собалев Сергей Александрович"],
            ["Дата", "24.12.2026"],
        ]
    )
    add_table(
        document,
        metadata_headers,
        metadata_rows,
        [3.1, 14.4] if not russian else [3.3, 14.2],
        font_size=8.1,
    )

    if not russian:
        document.add_heading("摘要", level=1)
        add_body(
            document,
            "本工作以 B3LYP-D3(BJ)/def2-SVP 优化并验证的单一樟脑构象为几何来源，在 B3LYP/def2-TZVP 气相 GIAO 级别完成 ¹³C 与 ¹H 屏蔽计算，并对每个计算级别单独计算同级别 TMS。主结果覆盖 10 个碳原子和 10 个可分辨氢环境（7 个单个 CH/CH₂ 氢与 3 个甲基组平均，共追溯 16 个氢）。直接比较的 MAE 为 ¹H 0.1068 ppm、¹³C 4.8408 ppm；最大绝对偏差分别为 0.1870 ppm（H12 的暂定排序配对）和 15.6864 ppm（C1）。按 σ = a + bδexp 进行的样本内线性校正把 MAE 降至 ¹H 0.0305、¹³C 2.8933 ppm，但留一交叉验证仅改善到 0.0388 和 3.5224 ppm，因此不能把校正后数值当作独立预测精度。羰基 C2 及 BMRB 明确编号且计算排序一致的 C5/C6/C10 支持较可靠的结构识别；C1/C7、C3/C4 的计算排序不确认实验编号，C8/C9 以及 1H 的 F/G 和甲基归属仍需保留歧义。",
        )
        document.add_heading("1. 研究问题、数据与原子编号", level=1)
        add_body(
            document,
            "项目要回答两个相互关联的问题：第一，固定计算方案对樟脑 ¹H 与 ¹³C 化学位移能达到什么精度；第二，计算值最接近实验峰是否足以唯一确认信号归属。NMR 位移用于识别官能团和局部电子环境，但峰重叠、参考误差和方法系统偏差会使“数值最近”不同于“实验已经唯一确认”。因此，本报告把定量误差、线性校正和结构归属分开陈述。",
        )
        add_body(
            document,
            "结构为天然 (1R,4R)-(+)-樟脑；ORCA 顺序固定为 C1–C10、O11、H12–H27。碳原子保持 1–10 的单独编号。氢原子先按登记规则追溯，再按环境分组：H12/H13、H14、H15/H16、H17/H18 为 7 个单个 CH/CH₂ 氢，C8、C9、C10 的三个甲基各作组平均，共 10 个氢环境。MAE 的 n=10 指这 10 个环境而不是 16 个氢原子；组内 H19–H27 均保留在 assignment_1H.csv 的 atom_ids 中，避免重复计数。",
        )
        add_body(
            document,
            "¹H 定量表来自 SDBS No. 4329 的 10 个字母峰 A–G、J–L（缺少 H/I；F 与 G 同为 1.370 ppm）。原记录未给出多重度、积分或原子级 ¹H 映射，因此这些字段在最终表中明确写为 not_reported，未由峰高推造积分。¹³C 定量表单独来自 BMRB bmse001230（CDCl₃、500 MHz、298 K、内标 TMS）；两套实验数据不平均、不混用。BMRB 对项目 C8/C9 的甲基对给出歧义代码 4，对其余八个碳给出代码 1。",
        )
        document.add_heading("2. 计算方法、版本与参考物处理", level=1)
        add_body(
            document,
            "全部电子结构计算使用 ORCA 6.1.1，实际输出版本行为 “Program Version 6.1.1  -  RELEASE   -”，流程由 ASE 3.29.0 调用。初始结构由 PubChem CID 159055 的 (1R,4R) 立体化学构建，并在 B3LYP-D3(BJ)/def2-SVP 级别优化和计算频率：81 个振动模式、0 个虚频，最低真实频率 107.95 cm⁻¹。主 NMR 采用固定优化几何上的气相 GIAO B3LYP/def2-TZVP；TMS 在 B3LYP-D3(BJ)/def2-SVP 几何上优化，并在每个目标 NMR 泛函/基组/溶剂级别重新计算 GIAO。TMS 参考始终取 4 个等效 ¹³C 与 12 个等效 ¹H 的平均屏蔽。",
        )
        add_body(
            document,
            "位移统一按 δ = mean[σ(TMS)] − σ(sample) 计算，单位为 ppm；不借用其他泛函、基组或溶剂的 TMS。基组检查在固定几何上计算 def2-SVP、def2-TZVP、pcSseg-2；泛函检查为 B3LYP、PBE0、TPSSh/def2-TZVP 气相；溶剂检查为 B3LYP/def2-TZVP 气相与 CPCM(chloroform)。所有比较均保留匹配级别的 TMS。计算只考虑刚性单构象、谐振频率与隐式溶剂，不包含显式 CDCl₃、非谐/振转平均或相对论修正。",
        )
        add_body(
            document,
            "归属规则分为两层：实验记录有明确映射时保留实验编号；计算只用于评价顺序一致性和数值偏差。对于 ¹H，由于 SDBS 不含原子级映射，本报告用“计算位移降序—实验峰位降序”的透明一对一配对建立统一误差基准，并逐行标注 tentative、ambiguous_overlap 或 ambiguous_pair；它不是实验唯一确认。对于 ¹³C，保留阶段 2 的实验映射，同时新增 experimental_status 与 calculation_confirmation，明确区分 BMRB 唯一性与计算是否支持。",
        )

        document.add_heading("3. 基组、泛函与溶剂检查", level=1)
        add_caption(document, "表 1. 匹配核的位移变化（不含实验值）：平均绝对变化与最大绝对变化，ppm。")
        basis_rows = []
        for contrast, label in (
            ("def2-SVP -> def2-TZVP", "def2-SVP → def2-TZVP"),
            ("def2-TZVP -> pcSseg-2", "def2-TZVP → pcSseg-2"),
        ):
            rows_1h = sensitivity_by_key[("1H", contrast)]
            rows_13c = sensitivity_by_key[("13C", contrast)]
            basis_rows.append(
                [
                    label,
                    f"{number(rows_1h['mean_abs_change_ppm'], 4, False)} / {number(rows_1h['max_abs_change_ppm'], 4, False)} ({rows_1h['max_change_entity']})",
                    f"{number(rows_13c['mean_abs_change_ppm'], 4, False)} / {number(rows_13c['max_abs_change_ppm'], 4, False)} ({rows_13c['max_change_entity']})",
                ]
            )
        add_table(
            document,
            ["基组变化", "¹H 平均 / 最大 (n=16 原子)", "¹³C 平均 / 最大 (n=10 原子)"],
            basis_rows,
            [4.2, 6.5, 6.8],
            font_size=7.8,
        )
        add_body(
            document,
            "¹H 从 def2-TZVP 到 pcSseg-2 的平均绝对变化仅 0.0232 ppm，最大 0.0329 ppm（H17），可视为接近基组收敛；¹³C 的平均变化为 1.7340 ppm，羰基 C2 达 7.4430 ppm，其余九个碳不超过 1.4441 ppm。因此 ¹³C 在 def2-TZVP 尚未完全基组收敛，不能把生产表改写为“完全收敛”，也不能为迎合实验 MAE 而静默换到其他基组。",
        )
        add_caption(document, "表 2. 泛函和溶剂对匹配原子位移的影响，ppm；n 为该核的原子数。")
        sensitivity_rows = []
        for contrast, c1h, c13c in (
            ("B3LYP -> PBE0", "B3LYP → PBE0", "B3LYP → PBE0"),
            ("B3LYP -> TPSSh", "B3LYP → TPSSh", "B3LYP → TPSSh"),
            ("gas -> CPCM(chloroform)", "气相 → CPCM", "gas → CPCM"),
        ):
            row_1h = sensitivity_by_key[("1H", contrast)]
            row_13c = sensitivity_by_key[("13C", contrast)]
            sensitivity_rows.append(
                [
                    c1h,
                    f"{number(row_1h['mean_abs_change_ppm'], 4, False)} / {number(row_1h['max_abs_change_ppm'], 4, False)} ({row_1h['max_change_entity']})",
                    f"{number(row_13c['mean_abs_change_ppm'], 4, False)} / {number(row_13c['max_abs_change_ppm'], 4, False)} ({row_13c['max_change_entity']})",
                ]
            )
        add_table(
            document,
            ["变化", "¹H 平均 / 最大 (n=16)", "¹³C 平均 / 最大 (n=10)"],
            sensitivity_rows,
            [4.2, 6.5, 6.8],
            font_size=7.8,
        )
        add_body(
            document,
            "泛函对 ¹H 的平均影响约为 0.015–0.022 ppm，对 ¹³C 为 1.11–1.31 ppm；TPSSh 使 C2 改变最多（5.3690 ppm）。CPCM(chloroform) 对 ¹H 的平均影响为 0.0733 ppm、最大 0.1820 ppm（H25），对 ¹³C 平均 1.6387 ppm、C2 最大 8.2390 ppm。隐式溶剂不能替代显式 CDCl₃，但改变量量级说明溶剂和参考处理必须在报告中单列。",
        )

        document.add_heading("4. ¹H 结果、最终归属与未确认信号", level=1)
        add_caption(document, "表 3. B3LYP/def2-TZVP 气相 ¹H 结果（ppm）；σ 为按环境平均后的屏蔽，偏差=δcalc−δexp。")
        rows_1h_table = []
        confidence_zh = {
            "tentative_rank_match": "暂定：排序配对",
            "ambiguous_overlap": "重叠/位置歧义",
            "ambiguous_pair": "C8/C9 歧义对",
        }
        for row in assignment_1h:
            rows_1h_table.append(
                [
                    row["peak_id"].replace("SDBS-1H-", ""),
                    row["atom_assignment"],
                    number(row["sigma_calc_ppm"], 4, False),
                    number(row["delta_calc_ppm"], 4, False),
                    number(row["delta_exp_ppm"], 4, False),
                    number(row["deviation_ppm"], 4, False, signed=True),
                    confidence_zh[row["confidence"]],
                ]
            )
        add_table(
            document,
            ["峰", "原子/组", "σ", "δcalc", "δexp", "偏差", "置信/歧义"],
            rows_1h_table,
            [1.25, 3.25, 1.65, 1.55, 1.55, 1.65, 3.4],
            font_size=7.0,
            align_right_from=2,
        )
        add_body(
            document,
            "主结果直接 MAE=0.1068 ppm，最大绝对偏差 0.1870 ppm（H12 对应 SDBS-D 的排序配对）。这一最大值依赖暂定的一对一映射：若在计算上相近的 CH/CH₂ 信号间重排，MAE 可能因总排序代价相同而保持不变，但最大偏差会变化，因此不能把 H12–D 作为实验已证实的唯一归属。F 与 G 的 1.370 ppm 仅保留到三位小数且实验位置并列，H16/H18 的次序显式标为 ambiguous_overlap；J/K/L 三个甲基峰均由计算排序暂定，其中 C8/C9 是 BMRB 明确的歧义对，C10 也仍缺少 SDBS 的原子级实验证明。",
        )
        add_figure(
            document,
            ANALYSIS / "final_plot_1H.png",
            16.7,
            "图 1. ¹H 计算值、实验值与样本内线性校正；n=10 个质子环境，灰色线为恒等线。",
        )

        document.add_heading("5. ¹³C 结果与阶段 2 归属复核", level=1)
        add_caption(document, "表 4. B3LYP/def2-TZVP 气相 ¹³C 结果（ppm）；保留全部 C1–C10。")
        rows_13c_table = []
        status_zh = {
            "experimentally_unique_BMRB_code_1": "实验唯一 (BMRB 1)",
            "experimental_ambiguous_pair_BMRB_code_4": "C8/C9 歧义对",
        }
        for row in assignment_13c:
            rows_13c_table.append(
                [
                    row["peak_id"].replace("BMRB-", ""),
                    row["atom_assignment"],
                    number(row["sigma_calc_ppm"], 4, False),
                    number(row["delta_calc_ppm"], 4, False),
                    number(row["delta_exp_ppm"], 4, False),
                    number(row["deviation_ppm"], 4, False, signed=True),
                    status_zh[row["experimental_status"]],
                ]
            )
        add_table(
            document,
            ["BMRB 峰", "原子", "σ", "δcalc", "δexp", "偏差", "实验/计算状态"],
            rows_13c_table,
            [1.6, 1.5, 1.8, 1.75, 1.75, 1.75, 3.8],
            font_size=7.0,
            align_right_from=2,
        )
        add_body(
            document,
            "阶段 2 的数值与 BMRB 映射全部复现，未改写原 assignment_13C.csv。羰基 C2 是结构上唯一的羰基碳，计算排序与 BMRB 代码 1 一致，但仍有 +4.0640 ppm 偏差。C5、C6、C10 的计算排序与实验一致。C1/C7 与 C3/C4 在计算中交换相邻次序；尤其 C1 的计算值 62.4818 ppm 比实验 46.7954 ppm 高 15.6864 ppm，C7 则低 5.5563 ppm。它们可以由 BMRB 实验记录唯一编号，但不能说本计算独立确认了这些编号。",
        )
        add_body(
            document,
            "C8/C9 的 19.1403 与 19.7778 ppm 保持 BMRB 歧义代码 4。为得到统一的 n=10 数值误差，表 4 继续采用阶段 2 的暂定配对；交换该对会使本原子的备选偏差变为 +1.1899 或 +2.6844 ppm，但由于两个计算位移都高于两个实验峰，总 MAE 在该特定配对下不变。无论数值是否稳定，都不能把这组峰写成 C8 与 C9 已实验唯一确认。",
        )
        add_figure(
            document,
            ANALYSIS / "final_plot_13C.png",
            16.7,
            "图 2. ¹³C 计算值、实验值与样本内线性校正；n=10，插图放大非羰基区，C8/C9 仍为暂定对。",
        )

        document.add_heading("6. MAE、最大偏差、线性校正与模型比较", level=1)
        add_caption(document, "表 5. 各模型对实验的直接与样本内校正 MAE，ppm；每行 n=10 个环境/原子。")
        display_models = [
            ("main:B3LYP/def2-TZVP:gas", "主结果", "B3LYP/TZVP gas"),
            ("basis:B3LYP/def2-SVP:gas", "基组", "B3LYP/SVP gas"),
            ("basis:B3LYP/pcSseg-2:gas", "基组", "B3LYP/pcSseg-2 gas"),
            ("functional:PBE0/def2-TZVP:gas", "泛函", "PBE0/TZVP gas"),
            ("functional:TPSSh/def2-TZVP:gas", "泛函", "TPSSh/TZVP gas"),
            ("solvent:B3LYP/def2-TZVP:CPCM(chloroform)", "溶剂", "B3LYP/TZVP CPCM"),
        ]
        comparison_rows = []
        for dataset, group, label in display_models:
            m1h = metric_by_key[("1H", dataset)]
            m13c = metric_by_key[("13C", dataset)]
            comparison_rows.append(
                [
                    group,
                    label,
                    f"{number(m1h['mae_before_ppm'], 4, False)} → {number(m1h['mae_after_ppm'], 4, False)}",
                    number(m1h["max_abs_dev_ppm"], 4, False),
                    f"{number(m13c['mae_before_ppm'], 4, False)} → {number(m13c['mae_after_ppm'], 4, False)}",
                    number(m13c["max_abs_dev_ppm"], 4, False),
                ]
            )
        add_table(
            document,
            ["组", "模型", "¹H MAE 前→后", "¹H 最大", "¹³C MAE 前→后", "¹³C 最大"],
            comparison_rows,
            [1.35, 4.0, 2.95, 1.65, 3.15, 1.8],
            font_size=7.2,
            align_right_from=2,
        )
        add_body(
            document,
            f"主结果按 σ = a + bδexp 对未舍入数据作普通最小二乘：¹H 的 a={number(fit_1h['a_ppm'], 5, False)} ppm、b={number(fit_1h['b'], 5, False)}、R²={number(fit_1h['r2'], 5, False)}；¹³C 的 a={number(fit_13c['a_ppm'], 5, False)} ppm、b={number(fit_13c['b'], 5, False)}、R²={number(fit_13c['r2'], 5, False)}。转换严格使用 δcorr=(σ−a)/b。¹H 的 MAE 从 {number(main_1h['mae_before_ppm'], 4, False)} 降到 {number(main_1h['mae_after_ppm'], 4, False)} ppm，留一 MAE 为 {number(main_1h['loo_mae_after_ppm'], 4, False)}；¹³C 从 {number(main_13c['mae_before_ppm'], 4, False)} 降到 {number(main_13c['mae_after_ppm'], 4, False)} ppm，留一 MAE 为 {number(main_13c['loo_mae_after_ppm'], 4, False)}。",
        )
        add_body(
            document,
            "校正前后差距大，但这是用同一批 10 个点拟合再评价的样本内校准；留一结果明显回退，且校正后的 ¹³C 最大偏差仍为 11.9356 ppm（C1），说明它不能当作独立预测验证。基组表还出现看似更低但不应择优替换的数值：B3LYP/def2-SVP 的 ¹H 直接 MAE 为 0.2313 ppm、¹³C 为 4.0669 ppm，而主结果分别为 0.1068 与 4.8408 ppm；pcSseg-2 的 ¹H 直接 MAE 为 0.0891 ppm 但校正后为 0.0347 ppm，差于主结果校正后的 0.0305 ppm。实验误差含误差抵消，不能替代预先规定的基组收敛与主方法。",
        )
        add_body(
            document,
            "TPSSh 的 ¹H 直接 MAE 为 0.0928 ppm，PBE0 对 ¹³C 的直接 MAE 为 4.0622 ppm，均未消除约 14 ppm 的 C1 最大误差；CPCM 把 ¹H 直接 MAE 降至 0.0663 ppm，却使 ¹³C 升至 6.1563 ppm，且 CPCM 的 ¹H 校正后 MAE 0.0477 ppm 反而差于主结果 0.0305 ppm。这些结果表明不同误差项相互抵消，主结果仍固定为预先声明的 B3LYP/def2-TZVP 气相表，其他模型分别报告，不混成一个数据集。",
        )
        add_figure(
            document,
            ANALYSIS / "final_comparison_mae.png",
            16.5,
            "图 3. 主结果、基组、泛函和 CPCM 的直接与样本内校正 MAE；n=10/核。",
        )

        document.add_heading("7. 讨论、已知限制与结论", level=1)
        add_body(
            document,
            "误差来源可分成四类。第一是电子结构方法：GIAO-DFT 对桥头/季碳局部环境描述不足，C1 对所有模型都是主要离群点；第二是基组：¹³C 在 def2-TZVP→pcSseg-2 仍有 7.4430 ppm 的 C2 变化；第三是模型近似：单一刚性构象、谐振频率、无振转平均、仅隐式溶剂以及无显式 CDCl₃；第四是实验与归属：SDBS 与 BMRB 条件不同，SDBS ¹H 缺少多重度、积分和原子级映射，F/G 同位相叠，BMRB 的 C8/C9 为代码 4。线性校正是统计误差补偿，不消除上述物理与归属限制。",
        )
        add_body(
            document,
            "本工作得到三个可操作的置信层级。较高可信度的是 B3LYP/def2-TZVP 的 10 个碳与 10 个氢环境匹配、同级别 TMS、全部数值可复算，以及羰基 C2 和 C5/C6/C10 在 BMRB 与计算排序上的共同支持；中等可信度是实验 BMRB 已唯一编号但计算不确认的 C1/C7、C3/C4；较低或仅暂定的是 C8/C9 甲基对、SDBS 1H 的 F/G 重叠，以及缺少原子级实验映射的其他 1H 逐峰配对。报告不把“计算最近”写成“实验唯一确认”。",
        )
        add_body(
            document,
            "文献数值只用作方法背景，不与本项目合并排序。Toomsalu 与 Burk 汇总的不同方案中，最佳所列结果为 13C MAE 1.66 ppm（PBE0/aug-cc-pVDZ，CSGT/IGAIM 家族）和 1H MAE 0.28 ppm（若干泛函/cc-pVTZ，CSGT/IGAIM 家族）；这些数字不是本项目的 GIAO/TMS 固定方案结果，实验集和协议也不同。本项目的直接 13C MAE 4.8408 ppm 高于该文献摘要中的最佳值，而直接 1H MAE 0.1068 ppm 低于 0.28 ppm 的上下文值；这一表观差别不能用来证明本项目某一项方法“更好”，因为基组、位移模型、参考物和样本并不一致。可作的结论只是：本项目的绝对误差与校准增益必须在自身固定协议内解释，文献基准不能替代本项目复算。",
        )
        add_body(
            document,
            "结论（5 句）：(1) 在预先固定的 B3LYP/def2-TZVP 气相 GIAO 主方案下，直接 MAE 为 ¹H 0.1068 ppm、¹³C 4.8408 ppm，最大绝对偏差分别为 0.1870（暂定 H12–D）与 15.6864 ppm（C1），因此该方案对 ¹³C 的桥头/季碳环境仍不够准确。(2) σ=a+bδexp 的样本内线性校准把 MAE 降至 ¹H 0.0305、¹³C 2.8933 ppm，但留一 MAE 回到 0.0388 与 3.5224 ppm，且校正后 ¹³C 最大偏差仍为 11.9356 ppm，不能将校正后结果当作独立预测验证。(3) 基组检查显示 ¹H 已接近收敛，而 ¹³C 的 C2 在 def2-TZVP→pcSseg-2 仍变化 7.4430 ppm；PBE0、TPSSh 与 CPCM 也分别改变 ¹³C 平均约 1.11、1.31 和 1.64 ppm，说明方法/溶剂不确定性必须与实验误差分开报告。(4) 羰基 C2 与 BMRB 唯一且计算排序一致的 C5/C6/C10 支持较可靠识别，但 C1/C7 与 C3/C4 的计算排序交换，C8/C9 甲基对仍是实验歧义。(5) SDBS ¹H 不具备原子级唯一证据，F/G 同位相叠且甲基信号只能暂定排序，因此 DFT 数值可以辅助归属，却不能单独替所有实验峰完成唯一确认。",
        )
        add_lead_paragraph(
            document,
            "可信度说明：",
            "数值计算、单位、TMS 匹配、原始 ORCA 解析和 CSV 复算具有高可追溯性；¹³C 的 C1/C7、C3/C4 与 C8/C9 及 ¹H 逐峰归属的证据等级较低。上述结论是固定方案下的可复现结果，不是对所有泛函、构象或实验条件的普适精度声明。",
        )
        document.add_heading("8. 贡献声明", level=1)
        add_body(
            document,
            "崔智豪完成项目维护、阶段 0、阶段 1、阶段 1 独立复核，并在 2026-12-17 于本机独立完成阶段 2A–2C；阶段 3 的 1H/13C 整合、统计、校准、图表、报告和幻灯片由崔智豪明确委托的本地 Codex 执行代理在本轮本机生成，崔智豪保留项目与科学责任。阶段 2 和本轮的记录均未归作刘译翔的提交；本轮未联系刘译翔或教师，未发送邮件、聊天或通知，未 git push 或修改远程仓库。任务计划、方法基线、原分工与 30% / 50% / 20% 比例未改动。",
        )
        document.add_heading("9. 参考文献", level=1)
        references = [
            "[1] National Magnetic Resonance Facility at Madison. BMRB entry bmse001230. DOI: 10.13018/BMSE001230. https://bmrb.io/metabolomics/mol_summary/show_data.php?id=bmse001230&whichTab=1",
            "[2] AIST. SDBS No. 4329, 1H NMR spectrum of camphor, CDCl₃, 400 MHz assigned table recorded in SDBS; local access note and mirrored transcription are documented in 03_experiment/refs.md. https://sdbs.db.aist.go.jp/sdbs/cgi-bin/direct_frame_disp.cgi?sdbsno=4329",
            "[3] E. Toomsalu, P. Burk. Critical test of some computational methods for prediction of NMR 1H and 13C chemical shifts. J. Mol. Model. 2015, 21, 224. DOI: 10.1007/s00894-015-2787-x.",
            "[4] P. H. Willoughby, M. J. Jansma, T. R. Hoye. A guide to small-molecule structure assignment through computation of (1H and 13C) NMR chemical shifts. Nat. Protoc. 2014, 9, 643–660. DOI: 10.1038/nprot.2014.042.",
        ]
        for reference in references:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.left_indent = Cm(0.45)
            paragraph.paragraph_format.first_line_indent = Cm(-0.45)
            paragraph.paragraph_format.space_after = Pt(2)
            run = paragraph.add_run(reference)
            set_run_font(run, size=8.2)
        document.add_heading("10. 输入文件、脚本与证据归档索引", level=1)
        archive_rows = [
            ["结构/编号", "01_structure/atom_mapping.csv；camphor_numbered.png；camphor_opt.xyz"],
            ["主计算结果", "04_analysis/nmr_b3lyp_tzvp.csv；04_analysis/assignment_13C_stage3.csv"],
            ["参数/方法表", "basis_convergence.csv；functional.csv；solvent.csv；final_shift_sensitivity.csv"],
            ["归属与统计", "assignment_1H.csv；mae.csv；linear_fit.csv"],
            ["图", "final_plot_1H.png；final_plot_13C.png；final_comparison_mae.png；final_shift_sensitivity.png"],
            ["生成/验证脚本", "04_analysis/scripts/build_stage3_analysis.py；plot_stage3.py；verify_stage3.py"],
            ["报告脚本", "05_report/scripts/build_final_report.py；export_word_pdf.ps1"],
            ["原始 ORCA 索引", "02_calcs/EXTERNAL_DATA.md；外部完整输出路径与 SHA-256 见该文件"],
            ["验证证据", "04_analysis/stage3_validation_report.md；04_analysis/stage3_protected_hashes.csv"],
        ]
        add_table(
            document,
            ["类别", "路径或文件"],
            archive_rows,
            [3.2, 14.3],
            font_size=7.0,
        )
    else:
        document.add_heading("Аннотация", level=1)
        add_body(
            document,
            "Геометрия природной камфоры оптимизирована и проверена на уровне B3LYP-D3(BJ)/def2-SVP; для одной фиксированной конформации выполнены газофазные GIAO-расчеты B3LYP/def2-TZVP, причем TMS пересчитывался на каждом сопоставимом уровне. Основной результат охватывает 10 атомов углерода и 10 разрешимых протонных окружений: семь отдельных CH/CH₂-протонов и три метильные группы, всего с прослеживаемыми 16 атомами H. Прямые MAE равны 0,1068 ppm для ¹H и 4,8408 ppm для ¹³C; максимальные абсолютные отклонения — 0,1870 ppm (H12 при условном ранговом сопоставлении) и 15,6864 ppm (C1). Внутривыборочная линейная калибровка σ = a + bδexp снижает MAE до 0,0305 и 2,8933 ppm, однако LOO-проверка дает только 0,0388 и 3,5224 ppm, поэтому калиброванный MAE нельзя считать независимой точностью прогноза. Карбонильный C2 и согласованные с BMRB участки C5/C6/C10 поддерживают надежное структурное распознавание; порядок C1/C7 и C3/C4 расчетом не подтверждается, а пары C8/C9 и перекрывающиеся сигналы F/G и метильные пики ¹H сохраняют неоднозначность.",
        )
        document.add_heading("1. Задача, экспериментальные данные и нумерация", level=1)
        add_body(
            document,
            "Проект отвечает на два взаимосвязанных вопроса: какую точность дает фиксированная схема DFT для химических сдвигов ¹H и ¹³C камфоры и достаточно ли близости рассчитанного значения к экспериментальному пику для однозначного отнесения. Химический сдвиг чувствителен к локальному электронному окружению, но перекрывание, ошибка эталона и систематическая погрешность метода отделяют «численно ближайший» сигнал от «экспериментально однозначно установленного». Поэтому количественная ошибка, линейная коррекция и структурное отнесение обсуждаются раздельно.",
        )
        add_body(
            document,
            "Молекула — природная (1R,4R)-(+)-камфора; порядок ORCA фиксирован: C1–C10, O11, H12–H27. Все десять атомов углерода сохраняют отдельные номера. Для ¹H сначала сохраняется атомная прослеживаемость, затем образуются окружения: H12/H13, H14, H15/H16 и H17/H18 дают семь отдельных CH/CH₂-протонов, а метильные группы C8, C9 и C10 усредняются по три атома. MAE с n=10 относится к десяти протонным окружениям, а не к 16 атомам H; H19–H27 перечислены в atom_ids файла assignment_1H.csv без повторного счета.",
        )
        add_body(
            document,
            "Количественная таблица ¹H взята из SDBS No. 4329: десять буквенных пиков A–G, J–L (буквы H/I отсутствуют; F и G имеют одинаковое округленное положение 1,370 ppm). В исходной записи нет мультиплетности, интегралов и атомной карты ¹H, поэтому соответствующие поля явно помечены not_reported; интегралы не выдумывались из интенсивности. Количественная таблица ¹³C отдельно взята из BMRB bmse001230 (CDCl₃, 500 МГц, 298 K, внутренний TMS). Эти два набора не усреднялись и не объединялись. BMRB присваивает проектной паре C8/C9 код неоднозначности 4, а остальным восьми углеродам — код 1.",
        )
        document.add_heading("2. Расчетная схема, версия и обработка эталона", level=1)
        add_body(
            document,
            "Электронные расчеты выполнены в ORCA 6.1.1; фактическая строка вывода — «Program Version 6.1.1  -  RELEASE   -». Запуском управлял ASE 3.29.0. Исходная стереохимия (1R,4R) взята из PubChem CID 159055; оптимизация и частоты выполнены на уровне B3LYP-D3(BJ)/def2-SVP. Среди 81 колебательной моды виртуальных частот нет, минимальная реальная частота равна 107,95 cm⁻¹. Основной NMR-расчет — газофазный GIAO B3LYP/def2-TZVP на фиксированной оптимизированной геометрии. TMS оптимизирован на уровне B3LYP-D3(BJ)/def2-SVP, а его GIAO-тензоры пересчитывались для каждого целевого функционала, базиса и растворителя. Эталон TMS всегда представляет среднее четырех эквивалентных ¹³C и двенадцати эквивалентных ¹H.",
        )
        add_body(
            document,
            "Сдвиг вычисляется единообразно: δ = mean[σ(TMS)] − σ(sample), ppm; TMS другого функционала, базиса или растворителя не заимствуется. Проверка базиса выполнена на фиксированной геометрии для def2-SVP, def2-TZVP и pcSseg-2; функционалы — B3LYP, PBE0 и TPSSh/def2-TZVP в газе; растворитель — B3LYP/def2-TZVP газ и CPCM(chloroform). Во всех сравнениях эталон TMS пересчитан на соответствующем уровне. Учтены только одна жесткая конформация, гармонические частоты и неявный растворитель; явного CDCl₃, ангармонических/колебательно-вращательных поправок и релятивистских эффектов нет.",
        )
        add_body(
            document,
            "Правило отнесения имеет два слоя. Если экспериментальная запись дает явную карту, сохраняется экспериментальная нумерация; расчет служит только проверкой порядка и численной ошибки. Для ¹H атомной карты SDBS нет, поэтому единый базовый набор ошибок построен прозрачным однозначным сопоставлением убывающих расчетных сдвигов и убывающих экспериментальных пиков. Каждая строка помечена tentative, ambiguous_overlap или ambiguous_pair; это не объявляется экспериментально однозначным отнесением. Для ¹³C сохранено отнесение этапа 2, а поля experimental_status и calculation_confirmation явно разделяют однозначность BMRB и подтверждение расчетом.",
        )

        document.add_heading("3. Проверка базиса, функционала и растворителя", level=1)
        add_caption(document, "Таблица 1. Сопоставленные ядра: среднее и максимальное абсолютные изменения сдвига, ppm (без эксперимента).")
        basis_rows = []
        for contrast, label in (
            ("def2-SVP -> def2-TZVP", "def2-SVP → def2-TZVP"),
            ("def2-TZVP -> pcSseg-2", "def2-TZVP → pcSseg-2"),
        ):
            rows_1h = sensitivity_by_key[("1H", contrast)]
            rows_13c = sensitivity_by_key[("13C", contrast)]
            basis_rows.append(
                [
                    label,
                    f"{number(rows_1h['mean_abs_change_ppm'], 4, True)} / {number(rows_1h['max_abs_change_ppm'], 4, True)} ({rows_1h['max_change_entity']})",
                    f"{number(rows_13c['mean_abs_change_ppm'], 4, True)} / {number(rows_13c['max_abs_change_ppm'], 4, True)} ({rows_13c['max_change_entity']})",
                ]
            )
        add_table(
            document,
            ["Переход", "¹H среднее / максимум (n=16 атомов)", "¹³C среднее / максимум (n=10 атомов)"],
            basis_rows,
            [4.2, 6.5, 6.8],
            font_size=7.8,
        )
        add_body(
            document,
            "Для ¹H переход def2-TZVP→pcSseg-2 дает среднее изменение только 0,0232 ppm и максимум 0,0329 ppm (H17), то есть базис практически сходится. Для ¹³C среднее изменение составляет 1,7340 ppm, а карбонильный C2 меняется на 7,4430 ppm; остальные девять атомов меняются не более чем на 1,4441 ppm. Следовательно, ¹³C при def2-TZVP еще не полностью сходится по базису; нельзя ни объявлять полную сходимость, ни молча выбирать другой базис ради меньшей экспериментальной MAE.",
        )
        add_caption(document, "Таблица 2. Влияние функционала и растворителя на сопоставленные атомные сдвиги, ppm; n — число атомов данного ядра.")
        sensitivity_rows = []
        for contrast, label in (
            ("B3LYP -> PBE0", "B3LYP → PBE0"),
            ("B3LYP -> TPSSh", "B3LYP → TPSSh"),
            ("gas -> CPCM(chloroform)", "газ → CPCM"),
        ):
            row_1h = sensitivity_by_key[("1H", contrast)]
            row_13c = sensitivity_by_key[("13C", contrast)]
            sensitivity_rows.append(
                [
                    label,
                    f"{number(row_1h['mean_abs_change_ppm'], 4, True)} / {number(row_1h['max_abs_change_ppm'], 4, True)} ({row_1h['max_change_entity']})",
                    f"{number(row_13c['mean_abs_change_ppm'], 4, True)} / {number(row_13c['max_abs_change_ppm'], 4, True)} ({row_13c['max_change_entity']})",
                ]
            )
        add_table(
            document,
            ["Изменение", "¹H среднее / максимум (n=16)", "¹³C среднее / максимум (n=10)"],
            sensitivity_rows,
            [4.2, 6.5, 6.8],
            font_size=7.8,
        )
        add_body(
            document,
            "Функционал меняет ¹H в среднем примерно на 0,015–0,022 ppm, а ¹³C — на 1,11–1,31 ppm; наибольшее изменение C2 дает TPSSh (5,3690 ppm). CPCM(chloroform) меняет ¹H в среднем на 0,0733 ppm и максимум на 0,1820 ppm (H25), а ¹³C — в среднем на 1,6387 ppm и до 8,2390 ppm для C2. Неявный растворитель не заменяет явный CDCl₃, но величины изменений требуют отдельного обсуждения метода и эталона.",
        )

        document.add_heading("4. Результаты ¹H, итоговое отнесение и неоднозначности", level=1)
        add_caption(document, "Таблица 3. Газофазный B3LYP/def2-TZVP, ¹H, ppm; σ — среднее по окружению, отклонение = δcalc−δexp.")
        rows_1h_table = []
        confidence_ru = {
            "tentative_rank_match": "предварительно: ранг",
            "ambiguous_overlap": "перекрывание/позиция",
            "ambiguous_pair": "пара C8/C9",
        }
        for row in assignment_1h:
            rows_1h_table.append(
                [
                    row["peak_id"].replace("SDBS-1H-", ""),
                    row["atom_assignment"],
                    number(row["sigma_calc_ppm"], 4, True),
                    number(row["delta_calc_ppm"], 4, True),
                    number(row["delta_exp_ppm"], 4, True),
                    number(row["deviation_ppm"], 4, True, signed=True),
                    confidence_ru[row["confidence"]],
                ]
            )
        add_table(
            document,
            ["Пик", "Атом/группа", "σ", "δcalc", "δexp", "Отклонение", "Статус"],
            rows_1h_table,
            [1.25, 3.25, 1.65, 1.55, 1.55, 1.7, 3.35],
            font_size=7.0,
            align_right_from=2,
        )
        add_body(
            document,
            "Прямая MAE основного результата равна 0,1068 ppm, максимальное абсолютное отклонение — 0,1870 ppm (H12 в ранговом сопоставлении с SDBS-D). Этот максимум зависит от предварительного взаимно однозначного сопоставления: перестановка близких CH/CH₂-сигналов может сохранить MAE из-за одинаковой суммарной ранговой стоимости, но изменит максимум; поэтому H12–D нельзя объявлять экспериментально доказанным однозначным отнесением. Пики F и G имеют одинаковое округленное положение 1,370 ppm, порядок H16/H18 помечен ambiguous_overlap. Три метильных пика J/K/L сопоставлены только по расчетному порядку: C8/C9 — явная пара неоднозначности BMRB, а C10 также не имеет атомного экспериментального доказательства SDBS.",
        )
        add_figure(
            document,
            ANALYSIS / "final_plot_1H.png",
            16.7,
            "Рис. 1. Расчетные и экспериментальные сдвиги ¹H до и после внутривыборочной коррекции; n=10 окружений, серая линия — тождество.",
        )

        document.add_heading("5. Результаты ¹³C и перепроверка отнесения этапа 2", level=1)
        add_caption(document, "Таблица 4. Газофазный B3LYP/def2-TZVP, ¹³C, ppm; сохранены все C1–C10.")
        rows_13c_table = []
        status_ru = {
            "experimentally_unique_BMRB_code_1": "эксп. однозначно (BMRB 1)",
            "experimental_ambiguous_pair_BMRB_code_4": "пара C8/C9 неоднозначна",
        }
        for row in assignment_13c:
            rows_13c_table.append(
                [
                    row["peak_id"].replace("BMRB-", ""),
                    row["atom_assignment"],
                    number(row["sigma_calc_ppm"], 4, True),
                    number(row["delta_calc_ppm"], 4, True),
                    number(row["delta_exp_ppm"], 4, True),
                    number(row["deviation_ppm"], 4, True, signed=True),
                    status_ru[row["experimental_status"]],
                ]
            )
        add_table(
            document,
            ["Пик BMRB", "Атом", "σ", "δcalc", "δexp", "Отклонение", "Статус"],
            rows_13c_table,
            [1.7, 1.4, 1.8, 1.75, 1.75, 1.75, 3.8],
            font_size=7.0,
            align_right_from=2,
        )
        add_body(
            document,
            "Числа и карта BMRB этапа 2 воспроизведены полностью; исходный assignment_13C.csv не изменялся. Карбонильный C2 структурно уникален, порядок расчета согласуется с кодом BMRB 1, но отклонение остается +4,0640 ppm. Для C5, C6 и C10 расчетный и экспериментальный порядки также согласуются. Пары C1/C7 и C3/C4 меняются соседними местами; в частности, расчетный C1 равен 62,4818 ppm против экспериментальных 46,7954 ppm, то есть +15,6864 ppm, а C7 — наоборот, −5,5563 ppm. BMRB однозначно нумерует эти атомы, но данный расчет не подтверждает их независимо.",
        )
        add_body(
            document,
            "Сигналы 19,1403 и 19,7778 ppm для C8/C9 сохраняют код неоднозначности BMRB 4. Для единообразной ошибки n=10 в таблице 4 оставлено предварительное сопоставление этапа 2; обмен пары меняет альтернативное отклонение данного атома на +1,1899 или +2,6844 ppm. Поскольку оба расчетных значения выше обоих экспериментальных пиков, общая MAE в этом частном сопоставлении не меняется. Независимо от устойчивости числа эти два пика нельзя записывать как экспериментально однозначные C8 и C9.",
        )
        add_figure(
            document,
            ANALYSIS / "final_plot_13C.png",
            16.7,
            "Рис. 2. Расчетные и экспериментальные сдвиги ¹³C до и после внутривыборочной коррекции; n=10, вставка увеличивает некарбонильную область, C8/C9 остается условной парой.",
        )

        document.add_heading("6. MAE, максимальные отклонения, линейная коррекция и модели", level=1)
        add_caption(document, "Таблица 5. Прямая и внутривыборочно скорректированная MAE моделей против эксперимента, ppm; n=10 окружений/атомов в строке.")
        display_models = [
            ("main:B3LYP/def2-TZVP:gas", "Основной", "B3LYP/TZVP gas"),
            ("basis:B3LYP/def2-SVP:gas", "Базис", "B3LYP/SVP gas"),
            ("basis:B3LYP/pcSseg-2:gas", "Базис", "B3LYP/pcSseg-2 gas"),
            ("functional:PBE0/def2-TZVP:gas", "Функционал", "PBE0/TZVP gas"),
            ("functional:TPSSh/def2-TZVP:gas", "Функционал", "TPSSh/TZVP gas"),
            ("solvent:B3LYP/def2-TZVP:CPCM(chloroform)", "Растворитель", "B3LYP/TZVP CPCM"),
        ]
        comparison_rows = []
        for dataset, group, label in display_models:
            m1h = metric_by_key[("1H", dataset)]
            m13c = metric_by_key[("13C", dataset)]
            comparison_rows.append(
                [
                    group,
                    label,
                    f"{number(m1h['mae_before_ppm'], 4, True)} → {number(m1h['mae_after_ppm'], 4, True)}",
                    number(m1h["max_abs_dev_ppm"], 4, True),
                    f"{number(m13c['mae_before_ppm'], 4, True)} → {number(m13c['mae_after_ppm'], 4, True)}",
                    number(m13c["max_abs_dev_ppm"], 4, True),
                ]
            )
        add_table(
            document,
            ["Группа", "Модель", "¹H MAE до→после", "¹H макс.", "¹³C MAE до→после", "¹³C макс."],
            comparison_rows,
            [1.95, 3.7, 2.9, 1.55, 3.05, 1.75],
            font_size=7.2,
            align_right_from=2,
        )
        add_body(
            document,
            f"Для основного результата σ = a + bδexp вычислена обычным МНК по неокругленным данным: для ¹H a={number(fit_1h['a_ppm'], 5, True)} ppm, b={number(fit_1h['b'], 5, True)}, R²={number(fit_1h['r2'], 5, True)}; для ¹³C a={number(fit_13c['a_ppm'], 5, True)} ppm, b={number(fit_13c['b'], 5, True)}, R²={number(fit_13c['r2'], 5, True)}. Обратное преобразование строго равно δcorr=(σ−a)/b. Для ¹H MAE снижается с {number(main_1h['mae_before_ppm'], 4, True)} до {number(main_1h['mae_after_ppm'], 4, True)} ppm, LOO MAE равен {number(main_1h['loo_mae_after_ppm'], 4, True)}; для ¹³C — с {number(main_13c['mae_before_ppm'], 4, True)} до {number(main_13c['mae_after_ppm'], 4, True)} ppm, LOO MAE {number(main_13c['loo_mae_after_ppm'], 4, True)}.",
        )
        add_body(
            document,
            "Большое улучшение до/после является внутривыборочной калибровкой по тем же 10 точкам, а не независимым тестом. LOO заметно ухудшается, а максимальное скорректированное отклонение ¹³C остается 11,9356 ppm (C1). В таблице базисов также встречаются меньшие, но не выбираемые задним числом значения: B3LYP/def2-SVP дает прямую MAE 0,2313 ppm для ¹H и 4,0669 ppm для ¹³C против 0,1068 и 4,8408 ppm у основного результата; pcSseg-2 дает прямую MAE ¹H 0,0891 ppm, но после калибровки 0,0347 ppm — хуже основного 0,0305 ppm. Экспериментальная ошибка содержит компенсацию разных вкладов и не заменяет заранее выбранную схему и проверку базиса.",
        )
        add_body(
            document,
            "У TPSSh прямая MAE ¹H равна 0,0928 ppm, у PBE0 для ¹³C — 4,0622 ppm; ни один вариант не устраняет максимальную ошибку C1 около 14 ppm. CPCM снижает прямую MAE ¹H до 0,0663 ppm, но увеличивает MAE ¹³C до 6,1563 ppm, а скорректированная MAE ¹H 0,0477 ppm хуже основного значения 0,0305 ppm. Это показывает взаимную компенсацию погрешностей. Основным остается заранее объявленный газофазный B3LYP/def2-TZVP набор; остальные модели анализируются отдельно и не смешиваются.",
        )
        add_figure(
            document,
            ANALYSIS / "final_comparison_mae.png",
            16.5,
            "Рис. 3. Прямая и внутривыборочно скорректированная MAE для основного результата, базисов, функционалов и CPCM; n=10 на ядро.",
        )

        document.add_heading("7. Обсуждение, ограничения и выводы", level=1)
        add_body(
            document,
            "Источники ошибки делятся на четыре группы. Во-первых, электронная структура: GIAO-DFT недостаточно точен для мостиковых/четвертичных окружений, и C1 остается главным выбросом во всех моделях. Во-вторых, базис: для ¹³C переход def2-TZVP→pcSseg-2 все еще меняет C2 на 7,4430 ppm. В-третьих, приближения модели: одна жесткая конформация, гармонические частоты, отсутствие колебательно-вращательного усреднения, только неявный растворитель и отсутствие явного CDCl₃. В-четвертых, эксперимент и отнесение: SDBS и BMRB имеют разные условия, SDBS ¹H не дает мультиплетности, интегралов и атомной карты, F/G перекрываются, а BMRB сохраняет код 4 для C8/C9. Линейная коррекция компенсирует статистическую ошибку и не устраняет физические и идентификационные ограничения.",
        )
        add_body(
            document,
            "Получены три уровня доверия. Высокая воспроизводимость относится к набору из 10 C и 10 H-окружений B3LYP/def2-TZVP, согласованному TMS и повторному вычислению всех чисел; BMRB и расчетный порядок дополнительно поддерживают карбонильный C2 и C5/C6/C10. Средний уровень имеют однозначно пронумерованные BMRB, но не подтвержденные расчетным порядком C1/C7 и C3/C4. Низкий/предварительный уровень имеют метильная пара C8/C9, перекрывающиеся F/G в ¹H SDBS и остальные попиковые сопоставления ¹H без атомной экспериментальной карты. В отчете «численно ближайший» не заменяется на «экспериментально однозначный».",
        )
        add_body(
            document,
            "Литературные числа используются только как контекст метода и не объединяются с результатами проекта. В обзоре Toomsalu и Burk лучшими среди перечисленных вариантов указаны MAE 13C 1,66 ppm (PBE0/aug-cc-pVDZ, семейство CSGT/IGAIM) и MAE 1H 0,28 ppm (несколько функционалов/cc-pVTZ, семейство CSGT/IGAIM); это не результаты фиксированной схемы GIAO/TMS данного проекта, а экспериментальные наборы и протоколы также различаются. Прямая MAE ¹³C проекта 4,8408 ppm выше лучшего значения из аннотации, тогда как прямая MAE ¹H 0,1068 ppm ниже контекстного значения 0,28 ppm. Это кажущееся различие нельзя использовать как доказательство превосходства одного метода: базисы, модель сдвига, эталон и выборка не совпадают. Обоснован вывод только о том, что абсолютную ошибку и эффект калибровки следует интерпретировать внутри собственной фиксированной схемы, а литературный ориентир не заменяет повторный расчет проекта.",
        )
        add_body(
            document,
            "Выводы (5 предложений): (1) В заранее фиксированной газофазной схеме GIAO B3LYP/def2-TZVP прямая MAE равна 0,1068 ppm для ¹H и 4,8408 ppm для ¹³C, а максимальные абсолютные отклонения — 0,1870 ppm (предварительное H12–D) и 15,6864 ppm (C1), поэтому мостиковое/четвертичное окружение ¹³C описано недостаточно точно. (2) Внутривыборочная калибровка σ=a+bδexp снижает MAE до 0,0305 и 2,8933 ppm, но LOO MAE возвращается к 0,0388 и 3,5224 ppm, а скорректированный максимум ¹³C остается 11,9356 ppm; это не независимая точность прогноза. (3) ¹H почти сходится по базису, тогда как C2 в ¹³C при def2-TZVP→pcSseg-2 меняется на 7,4430 ppm; PBE0, TPSSh и CPCM меняют ¹³C в среднем примерно на 1,11, 1,31 и 1,64 ppm, поэтому метод и растворитель нельзя смешивать с экспериментальной ошибкой. (4) C2, а также C5/C6/C10 с однозначной записью BMRB и согласованным расчетом поддерживают надежное отнесение, но C1/C7 и C3/C4 меняются расчетным порядком, а C8/C9 остается экспериментально неоднозначной парой. (5) SDBS ¹H не содержит атомного однозначного доказательства, F/G имеют одинаковое округленное положение, а метильные сигналы допускают только предварительный порядок; поэтому DFT помогает отнесению, но один расчет не устанавливает все пики однозначно.",
        )
        add_lead_paragraph(
            document,
            "Примечание о надежности:",
            "Числа, единицы, согласование TMS, разбор исходных ORCA и пересчет CSV имеют высокую прослеживаемость. Для пар C1/C7, C3/C4, C8/C9 и попикового отнесения ¹H доказательность ниже. Сформулированные выводы относятся к фиксированной схеме и не являются универсальным заявлением точности для всех функционалов, конформаций и экспериментальных условий.",
        )
        document.add_heading("8. Заявление о вкладе", level=1)
        add_body(
            document,
            "Цуй Чжихао выполнил сопровождение проекта, этапы 0 и 1, независимую проверку этапа 1, а 17.12.2026 локально самостоятельно завершил этапы 2A–2C. Интеграция ¹H/¹³C, статистика, калибровка, графики, отчет и слайды этапа 3 локально созданы в этом раунде локальным исполнительным агентом Codex по явному поручению Цуй Чжихао; проектную и научную ответственность сохраняет Цуй Чжихао. Работы этапа 2 и текущего раунда не записаны как представленные Лю Исяном; с Лю Исяном и преподавателем не связывались, письма, сообщения и уведомления не отправлялись, git push и изменение удаленного репозитория не выполнялись. План задач, методическая база, исходное разделение и пропорции 30% / 50% / 20% не изменены.",
        )
        document.add_heading("9. Список литературы", level=1)
        references = [
            "[1] National Magnetic Resonance Facility at Madison. BMRB entry bmse001230. DOI: 10.13018/BMSE001230. https://bmrb.io/metabolomics/mol_summary/show_data.php?id=bmse001230&whichTab=1",
            "[2] AIST. SDBS No. 4329, 1H NMR spectrum of camphor, CDCl₃; assigned table at 400 MHz, with local access note and mirrored transcription in 03_experiment/refs.md. https://sdbs.db.aist.go.jp/sdbs/cgi-bin/direct_frame_disp.cgi?sdbsno=4329",
            "[3] E. Toomsalu, P. Burk. Critical test of some computational methods for prediction of NMR 1H and 13C chemical shifts. J. Mol. Model. 2015, 21, 224. DOI: 10.1007/s00894-015-2787-x.",
            "[4] P. H. Willoughby, M. J. Jansma, T. R. Hoye. A guide to small-molecule structure assignment through computation of (1H and 13C) NMR chemical shifts. Nat. Protoc. 2014, 9, 643–660. DOI: 10.1038/nprot.2014.042.",
        ]
        for reference in references:
            paragraph = document.add_paragraph()
            paragraph.paragraph_format.left_indent = Cm(0.45)
            paragraph.paragraph_format.first_line_indent = Cm(-0.45)
            paragraph.paragraph_format.space_after = Pt(2)
            run = paragraph.add_run(reference)
            set_run_font(run, size=8.2)
        document.add_page_break()
        document.add_heading("10. Указатель входных файлов, скриптов и доказательств", level=1)
        archive_rows = [
            ["Структура/нумерация", "01_structure/atom_mapping.csv; camphor_numbered.png; camphor_opt.xyz"],
            ["Основной расчет", "04_analysis/nmr_b3lyp_tzvp.csv; 04_analysis/assignment_13C_stage3.csv"],
            ["Параметры/метод", "basis_convergence.csv; functional.csv; solvent.csv; final_shift_sensitivity.csv"],
            ["Отнесение/статистика", "assignment_1H.csv; mae.csv; linear_fit.csv"],
            ["Рисунки", "final_plot_1H.png; final_plot_13C.png; final_comparison_mae.png; final_shift_sensitivity.png"],
            ["Скрипты построения/проверки", "04_analysis/scripts/build_stage3_analysis.py; plot_stage3.py; verify_stage3.py"],
            ["Скрипты отчета", "05_report/scripts/build_final_report.py; export_word_pdf.ps1"],
            ["Индекс ORCA", "02_calcs/EXTERNAL_DATA.md; пути полных выводов и SHA-256"],
            ["Проверка", "04_analysis/stage3_validation_report.md; 04_analysis/stage3_protected_hashes.csv"],
        ]
        add_table(
            document,
            ["Категория", "Путь или файл"],
            archive_rows,
            [3.3, 14.2],
            font_size=7.0,
        )

    output = REPORT / ("final_draft_zh.docx" if not russian else "final_draft_ru.docx")
    document.save(output)
    return output


def main() -> None:
    for language in ("zh", "ru"):
        output = build(language)
        print(f"Wrote: {output}")


if __name__ == "__main__":
    main()
