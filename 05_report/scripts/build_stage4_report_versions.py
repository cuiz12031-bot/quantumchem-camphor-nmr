"""Create the three versioned Stage 4 reports without editing Stage 3 files.

The scientific results are intentionally unchanged. These copies update the
status/contribution wording after the separately authorized Stage 2-3 GitHub
upload and add the Stage 4 QA and defense materials to the archive index.
Following the owner's explicit 2026-12-25 decision, Chinese, English, and
Russian are the three parallel local final language versions. "Local final"
records the owner's wording decision and does not mean external review,
rehearsal, or course submission has occurred.
"""

from __future__ import annotations

import copy
from pathlib import Path

from docx import Document


ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "05_report"


def replace_paragraph_text(paragraph, text: str) -> None:
    if not paragraph.runs:
        paragraph.add_run(text)
        return
    paragraph.runs[0].text = text
    for run in paragraph.runs[1:]:
        run.text = ""


def replace_matching_paragraph(document: Document, needle: str, replacement: str) -> None:
    matches = [paragraph for paragraph in document.paragraphs if needle in paragraph.text]
    if len(matches) != 1:
        raise RuntimeError(f"Expected one paragraph containing {needle!r}, found {len(matches)}")
    replace_paragraph_text(matches[0], replacement)


def replace_cell_text(cell, text: str) -> None:
    paragraphs = cell.paragraphs
    if not paragraphs:
        cell.text = text
        return
    first = paragraphs[0]
    replace_paragraph_text(first, text)
    for paragraph in paragraphs[1:]:
        paragraph.text = ""


def replace_table_cell(document: Document, current: str, replacement: str) -> None:
    matches = [
        cell
        for table in document.tables
        for row in table.rows
        for cell in row.cells
        if " ".join(cell.text.split()) == current
    ]
    if len(matches) != 1:
        raise RuntimeError(
            f"Expected one table cell equal to {current!r}, found {len(matches)}"
        )
    replace_cell_text(matches[0], replacement)


def append_index_rows(document: Document, rows: list[tuple[str, str]]) -> None:
    table = document.tables[-1]
    if len(table.columns) != 2:
        raise RuntimeError("Expected the final two-column archive-index table")
    for left, right in rows:
        new_tr = copy.deepcopy(table.rows[-1]._tr)
        table._tbl.append(new_tr)
        row = table.rows[-1]
        replace_cell_text(row.cells[0], left)
        replace_cell_text(row.cells[1], right)


def append_metadata_row(document: Document, left: str, right: str) -> None:
    table = document.tables[0]
    if len(table.columns) != 2:
        raise RuntimeError("Expected the first metadata table to have two columns")
    new_tr = copy.deepcopy(table.rows[-1]._tr)
    table._tbl.append(new_tr)
    row = table.rows[-1]
    replace_cell_text(row.cells[0], left)
    replace_cell_text(row.cells[1], right)


def replace_paragraph_at_index(document: Document, index: int, text: str) -> None:
    paragraph = document.paragraphs[index]
    if not paragraph.text.strip():
        raise RuntimeError(f"Refusing to put prose into empty/image paragraph {index}")
    replace_paragraph_text(paragraph, text)


def set_table(document: Document, table_index: int, values: list[list[str]]) -> None:
    table = document.tables[table_index]
    if len(table.rows) != len(values) or any(
        len(row.cells) != len(row_values)
        for row, row_values in zip(table.rows, values)
    ):
        raise RuntimeError(f"Table {table_index + 1} shape does not match translation")
    for row, row_values in zip(table.rows, values):
        for cell, value in zip(row.cells, row_values):
            replace_cell_text(cell, value)


def build_chinese() -> None:
    source = REPORT / "final_draft_zh.docx"
    output = REPORT / "final_draft_zh_stage4_v1.docx"
    document = Document(source)
    replace_matching_paragraph(
        document,
        "最终报告 · 阶段 3",
        "崔智豪本地定稿 · 阶段 4 v1 · 2026-12-25（科学结果沿用阶段 3）",
    )
    replace_table_cell(document, "2026-12-24", "2026-12-25")
    append_metadata_row(
        document,
        "独立工作与数据来源",
        (
            "本报告为崔智豪的独立工作结果；除明确引用的 SDBS、BMRB 等公开实验/"
            "文献数据外，本项目使用的全部数据、代码与计算结果均来源于崔智豪。截至 "
            "2026-12-25，崔智豪的邮箱仍未收到任何与本项目相关的代码或计算结果。"
            "公开仓库：https://github.com/cuiz12031-bot/quantumchem-camphor-nmr"
        ),
    )
    replace_matching_paragraph(
        document,
        "崔智豪完成项目维护",
        (
            "崔智豪完成项目维护、阶段 0、阶段 1、阶段 1 独立复核，并于 2026-12-17 "
            "在本机独立完成阶段 2A–2C。阶段 3 的 1H/13C 整合、统计、校准、图表、"
            "报告和幻灯片由崔智豪明确委托的本地 Codex 执行代理完成；崔智豪保留"
            "项目与科学责任，相关记录未归作刘译翔的提交。阶段 2–3 材料随后经崔智豪"
            "另行明确授权上传 GitHub，记录为提交 b5cd5b3；阶段 4 本地准备开始于"
            " GitHub main 基线 fde8569。阶段 4 的一致性审查、问答库、逐页讲稿、"
            "版本化报告/幻灯片和提交前 QA 由崔智豪明确委托的本地 Codex 执行代理"
            "于 2026-12-25 完成。崔智豪于同日明确决定：中文、英文、俄文为本项目"
            "三份并列的本地定稿语言，采用阶段 4 v1 的科学限定、贡献与版本表述，"
            "并授权执行代理按现有证据代为落实。贡献声明只记录有证据的实际工作，"
            "不把原任务计划、尚未发生的同行检查或将来参与的预答辩写成已贡献。"
            "本记录未联系刘译翔或教师，未发邮件、聊天或通知，未正式提交，未记录"
            "外部评审或双人模拟答辩，也未上传阶段 4 本地改动。刘译翔的同行检查、"
            "双方独立复核与真实预答辩、教师对具体模板/渠道的确认及正式提交仍待"
            "完成。任务计划、方法基线、原分工与 30% / 50% / 20% 比例未改动。"
        ),
    )
    append_index_rows(
        document,
        [
            (
                "阶段 4 本地 QA",
                "04_analysis/stage4_consistency_audit.md；"
                "04_analysis/scripts/verify_stage4.py；"
                "06_defense/submission_checklist.md",
            ),
            (
                "答辩准备",
                "06_defense/speaker_script_ru.md；"
                "06_defense/speaker_script_zh_check.md；"
                "06_defense/qa_notes.md；"
                "06_defense/mock_defense_plan.md",
            ),
        ],
    )
    document.save(output)


def build_russian() -> None:
    source = REPORT / "final_draft_ru.docx"
    output = REPORT / "final_draft_ru_stage4_v1.docx"
    document = Document(source)
    replace_matching_paragraph(
        document,
        "Итоговый отчет · этап 3",
        (
            "Локальная окончательная редакция владельца · этап 4, v1 · "
            "25.12.2026 (научные результаты этапа 3)"
        ),
    )
    replace_table_cell(document, "24.12.2026", "25.12.2026")
    append_metadata_row(
        document,
        "Самостоятельная работа и данные",
        (
            "Настоящий отчет является результатом самостоятельной работы Цуй Чжихао. "
            "За исключением явно цитируемых публичных экспериментальных и литературных "
            "данных SDBS, BMRB и других источников, все данные проекта, код и результаты "
            "расчетов получены от Цуй Чжихао. По состоянию на 25.12.2026 на его "
            "электронную почту не поступили какие-либо связанные с проектом код или "
            "результаты расчетов. Публичный репозиторий: "
            "https://github.com/cuiz12031-bot/quantumchem-camphor-nmr"
        ),
    )
    replace_matching_paragraph(
        document,
        "Цуй Чжихао выполнил сопровождение",
        (
            "Цуй Чжихао выполнил сопровождение проекта, этапы 0 и 1, а 17.12.2026 "
            "самостоятельно локально завершил 2A–2C. Этап 3 и локальную подготовку "
            "этапа 4 выполнил агент Codex по явному поручению Цуй Чжихао; научную "
            "ответственность сохраняет он, и работы не записаны как представленные "
            "Лю Исяном. Материалы этапов 2–3 вошли в загруженный в GitHub коммит "
            "b5cd5b3; этап 4 начат от main fde8569. 25.12.2026 Цуй Чжихао явно "
            "постановил: китайский, английский и русский языки образуют три "
            "параллельные локальные окончательные редакции; приняты ограничения, "
            "формулировки вклада и версии этапа 4 v1, а агенту поручено закрепить "
            "их по имеющимся доказательствам. Вклад описан только по подтвержденным "
            "работам; планируемые, еще не выполненные проверки и будущая репетиция "
            "не записаны как вклад. Контакта, внешней проверки, репетиции, "
            "официальной сдачи и загрузки изменений этапа 4 не было. Проверка "
            "Лю Исяна, личная перепроверка и реальная репетиция обоими, "
            "подтверждение преподавателем шаблона/канала и сдача остаются "
            "открытыми. План, методическая база, разделение и 30% / 50% / 20% "
            "не изменены."
        ),
    )
    append_index_rows(
        document,
        [
            (
                "Локальный QA этапа 4",
                "04_analysis/stage4_consistency_audit.md; "
                "04_analysis/scripts/verify_stage4.py; "
                "06_defense/submission_checklist.md",
            ),
            (
                "Подготовка защиты",
                "06_defense/speaker_script_ru.md; "
                "06_defense/speaker_script_zh_check.md; "
                "06_defense/qa_notes.md; "
                "06_defense/mock_defense_plan.md",
            ),
        ],
    )
    document.save(output)


ENGLISH_PARAGRAPHS = {
    0: "¹H/¹³C NMR Chemical Shifts of Camphor: DFT Accuracy, Linear Calibration, and Final Signal Assignment",
    1: "Owner-approved local wording · Stage 4 v1 · 2026-12-25 (scientific results carried forward from Stage 3)",
    3: "Abstract",
    4: (
        "This work used a single camphor conformer, optimized and frequency-verified at "
        "B3LYP-D3(BJ)/def2-SVP, as the geometry source. ¹³C and ¹H shieldings were computed "
        "at the gas-phase GIAO B3LYP/def2-TZVP level, and TMS was calculated separately at "
        "each matched computational level. The main result covers 10 carbon atoms and 10 "
        "resolved proton environments (7 individual CH/CH₂ protons and 3 methyl-group "
        "averages, tracing all 16 H atoms). The direct-comparison MAE is 0.1068 ppm for ¹H "
        "and 4.8408 ppm for ¹³C; maximum absolute deviations are 0.1870 ppm (the tentative "
        "rank-based pairing of H12) and 15.6864 ppm (C1), respectively. In-sample linear "
        "calibration using σ = a + bδexp lowers the MAE to 0.0305 ppm for ¹H and 2.8933 ppm "
        "for ¹³C, but leave-one-out cross-validation improves the MAE only to 0.0388 and "
        "3.5224 ppm. The calibrated values therefore cannot be presented as independent "
        "prediction accuracy. The carbonyl carbon C2 and the BMRB-assigned C5/C6/C10, whose "
        "calculated ordering agrees with the experimental assignment, support relatively "
        "reliable structural identification. Calculated ranking does not confirm the "
        "experimental labels of C1/C7 or C3/C4, while ambiguity must be retained for C8/C9 "
        "and for the ¹H F/G and methyl assignments."
    ),
    5: "1. Research Question, Data, and Atom Numbering",
    6: (
        "The project addresses two linked questions: first, how accurately the fixed "
        "computational protocol predicts the ¹H and ¹³C chemical shifts of camphor; and, "
        "second, whether being the calculated value closest to an experimental peak is "
        "enough to confirm a unique signal assignment. NMR shifts identify functional "
        "groups and local electronic environments, but peak overlap, reference errors, and "
        "systematic method bias make numerical proximity different from experimental "
        "uniqueness. This report therefore states quantitative error, linear calibration, "
        "and structural assignment separately."
    ),
    7: (
        "The structure is natural (1R,4R)-(+)-camphor; the ORCA order is fixed as C1–C10, "
        "O11, and H12–H27. Carbon atoms retain individual labels 1–10. Hydrogen atoms are "
        "first traced using the registry rules and then grouped by environment: H12/H13, "
        "H14, H15/H16, and H17/H18 give 7 individual CH/CH₂ protons, while the three methyl "
        "groups on C8, C9, and C10 are averaged groupwise, giving 10 proton environments. "
        "The MAE sample size n=10 refers to these 10 environments, not to 16 individual "
        "hydrogen atoms; H19–H27 remain listed in atom_ids in assignment_1H.csv to avoid "
        "double counting."
    ),
    8: (
        "The quantitative ¹H table comes from the 10 lettered peaks A–G and J–L in SDBS "
        "No. 4329 (H and I are absent; F and G are both listed at 1.370 ppm). The source "
        "record gives no multiplicity, integral, or atom-level ¹H mapping, so those fields "
        "are explicitly marked not_reported in the final table; integrals were not invented "
        "from peak heights. The quantitative ¹³C table comes separately from BMRB "
        "bmse001230 (CDCl₃, 500 MHz, 298 K, TMS reference). The two experimental datasets "
        "were neither averaged nor combined. BMRB ambiguity code 4 is assigned to the "
        "project C8/C9 methyl pair, while the other eight carbons have code 1."
    ),
    9: "2. Computational Methods, Versions, and Reference Treatment",
    10: (
        "All electronic-structure calculations used ORCA 6.1.1; the actual output version "
        "line reads “Program Version 6.1.1  -  RELEASE   -”, and ASE 3.29.0 drove the "
        "workflow. The initial structure was built with the (1R,4R) stereochemistry from "
        "PubChem CID 159055 and optimized with frequencies at B3LYP-D3(BJ)/def2-SVP: "
        "81 vibrational modes, 0 imaginary frequencies, and a lowest real frequency of "
        "107.95 cm⁻¹. The main NMR calculation used gas-phase GIAO B3LYP/def2-TZVP on the "
        "fixed optimized geometry. TMS was optimized at B3LYP-D3(BJ)/def2-SVP and "
        "recalculated with GIAO at each target NMR functional/basis/solvent level. The TMS "
        "reference is always the mean shielding of its 4 equivalent ¹³C and 12 equivalent "
        "¹H nuclei."
    ),
    11: (
        "Shifts are calculated uniformly as δ = mean[σ(TMS)] − σ(sample), in ppm; TMS from "
        "another functional, basis set, or solvent is never borrowed. Basis-set checks "
        "used def2-SVP, def2-TZVP, and pcSseg-2 on the fixed geometry; functional checks "
        "used gas-phase B3LYP, PBE0, and TPSSh with def2-TZVP; the solvent check compared "
        "B3LYP/def2-TZVP in the gas phase and in CPCM(chloroform). Every comparison retains "
        "matched-level TMS. The calculations include only one rigid conformer, harmonic "
        "frequencies, and an implicit solvent; explicit CDCl₃, anharmonic/vibrational-"
        "rotational averaging, and relativistic corrections are absent."
    ),
    12: (
        "Assignment follows two layers: an explicit experimental mapping is retained, and "
        "calculation is used only to assess order agreement and numerical deviation. For "
        "¹H, because SDBS supplies no atom-level mapping, this report uses a transparent "
        "one-to-one pairing in descending order of calculated shifts and experimental peak "
        "positions to establish a common error baseline. Each row is marked tentative, "
        "ambiguous_overlap, or ambiguous_pair; this is not experimental unique "
        "confirmation. For ¹³C, the Stage 2 experimental mapping is retained and "
        "experimental_status and calculation_confirmation are added to distinguish BMRB "
        "uniqueness from whether calculation supports the assignment."
    ),
    13: "3. Basis-Set, Functional, and Solvent Checks",
    14: (
        "Table 1. Matched-nucleus shift changes without reference to experiment: mean and "
        "maximum absolute changes, in ppm."
    ),
    16: (
        "For ¹H, the mean and maximum absolute changes from def2-TZVP to pcSseg-2 are only "
        "0.0232 and 0.0329 ppm (H17), respectively, consistent with near basis-set "
        "convergence. For ¹³C, the mean change is 1.7340 ppm and carbonyl C2 changes by "
        "7.4430 ppm; the other nine carbons do not exceed 1.4441 ppm. Thus ¹³C is not fully "
        "basis-set converged at def2-TZVP. The production table must not be described as "
        "“fully converged”, and the basis must not be changed silently to improve the "
        "experimental MAE."
    ),
    17: (
        "Table 2. Functional and solvent effects on matched-atom shifts, in ppm; n is the "
        "number of atoms of that nucleus."
    ),
    19: (
        "Functionals change ¹H shifts by a mean of approximately 0.015–0.022 ppm and ¹³C "
        "shifts by 1.11–1.31 ppm; TPSSh changes C2 most (5.3690 ppm). CPCM(chloroform) "
        "changes ¹H shifts by a mean of 0.0733 ppm and at most 0.1820 ppm (H25), and ¹³C "
        "shifts by a mean of 1.6387 ppm and at most 8.2390 ppm (C2). An implicit solvent is "
        "not a substitute for explicit CDCl₃, but the size of these changes shows that "
        "solvent and reference treatment must be reported separately."
    ),
    20: "4. ¹H Results, Final Assignment, and Unconfirmed Signals",
    21: (
        "Table 3. Gas-phase B3LYP/def2-TZVP ¹H results (ppm); σ is the shielding averaged "
        "by environment and deviation = δcalc − δexp."
    ),
    23: (
        "The direct MAE of the main result is 0.1068 ppm, with a maximum absolute "
        "deviation of 0.1870 ppm for the rank-based pairing of H12 to SDBS-D. This maximum "
        "depends on the tentative one-to-one mapping: rearranging calculated shifts among "
        "similar CH/CH₂ signals may leave the MAE unchanged because the total ranking cost "
        "stays the same, while the maximum deviation changes. H12–D must therefore not be "
        "presented as an experimentally proven unique assignment. F and G are both "
        "1.370 ppm at the recorded precision, so H16/H18 ordering is explicitly marked "
        "ambiguous_overlap. All three methyl peaks J/K/L are tentatively ordered by "
        "calculation; C8/C9 form the explicit BMRB ambiguity pair, and C10 still lacks "
        "atom-level experimental proof from SDBS."
    ),
    25: (
        "Figure 1. Calculated and experimental ¹H shifts with in-sample linear calibration; "
        "n=10 proton environments, and the gray line is the identity line."
    ),
    26: "5. ¹³C Results and Review of the Stage 2 Assignment",
    27: (
        "Table 4. Gas-phase B3LYP/def2-TZVP ¹³C results (ppm); all C1–C10 are retained."
    ),
    29: (
        "All Stage 2 values and the BMRB mapping were reproduced without modifying the "
        "original assignment_13C.csv. Carbonyl C2 is structurally the sole carbonyl carbon "
        "and its calculated rank agrees with BMRB code 1, although its deviation is still "
        "+4.0640 ppm. The calculated ranks of C5, C6, and C10 agree with experiment. "
        "Calculated shifts exchange adjacent ranks for C1/C7 and C3/C4; in particular, C1 "
        "is computed at 62.4818 ppm versus 46.7954 ppm experimentally, a deviation of "
        "+15.6864 ppm, while C7 is 5.5563 ppm too low. BMRB can number these carbons "
        "experimentally, but this calculation does not independently confirm the labels."
    ),
    30: (
        "C8/C9 at 19.1403 and 19.7778 ppm retain BMRB ambiguity code 4. To obtain a common "
        "n=10 numerical error, Table 4 keeps the Stage 2 tentative pairing. Exchanging the "
        "pair gives an alternative deviation of +1.1899 or +2.6844 ppm for the affected "
        "assignment; because both calculated shifts lie above both experimental peaks, "
        "the total MAE is unchanged for this particular pairing. Regardless of numerical "
        "stability, these peaks must not be described as experimentally unique C8 and C9."
    ),
    32: (
        "Figure 2. Calculated and experimental ¹³C shifts with in-sample linear "
        "calibration; n=10, the inset enlarges the non-carbonyl region, and C8/C9 remains "
        "a tentative pair."
    ),
    33: "6. MAE, Maximum Deviation, Linear Calibration, and Model Comparison",
    34: (
        "Table 5. Direct and in-sample calibrated MAEs against experiment, in ppm; each "
        "row has n=10 environments or atoms."
    ),
    36: (
        "For the main result, ordinary least squares on the unrounded data used "
        "σ = a + bδexp: ¹H has a=31.65151 ppm, b=−0.96736, and R²=0.99481; ¹³C has "
        "a=177.99905 ppm, b=−1.00296, and R²=0.99286. Conversion uses exactly "
        "δcorr=(σ−a)/b. The ¹H MAE falls from 0.1068 to 0.0305 ppm, with a leave-one-out "
        "MAE of 0.0388; ¹³C falls from 4.8408 to 2.8933 ppm, with a leave-one-out MAE of "
        "3.5224."
    ),
    37: (
        "The large before/after gap is an in-sample calibration obtained by fitting and "
        "then evaluating the same 10 points. The leave-one-out result regresses markedly, "
        "and the calibrated maximum ¹³C deviation remains 11.9356 ppm (C1), so this is not "
        "an independent predictive validation. The basis table also contains apparently "
        "lower values that should not be selected opportunistically: B3LYP/def2-SVP gives "
        "direct MAEs of 0.2313 ppm for ¹H and 4.0669 ppm for ¹³C, versus 0.1068 and "
        "4.8408 ppm for the main result. pcSseg-2 gives a direct ¹H MAE of 0.0891 ppm but "
        "a calibrated MAE of 0.0347 ppm, worse than the main calibrated result of "
        "0.0305 ppm. Apparent experimental error cancellation cannot replace the "
        "pre-specified basis-set convergence argument and main method."
    ),
    38: (
        "TPSSh gives a direct ¹H MAE of 0.0928 ppm, and PBE0 gives a direct ¹³C MAE of "
        "4.0622 ppm; neither removes the C1 maximum error of about 14 ppm. CPCM lowers the "
        "direct ¹H MAE to 0.0663 ppm but raises the ¹³C MAE to 6.1563 ppm, and its "
        "calibrated ¹H MAE of 0.0477 ppm is worse than the main calibrated result of "
        "0.0305 ppm. Different error terms therefore cancel in model-dependent ways. The "
        "main result remains the pre-declared gas-phase B3LYP/def2-TZVP table; other "
        "models are reported separately rather than merged into one dataset."
    ),
    40: (
        "Figure 3. Direct and in-sample calibrated MAEs for the main results, basis sets, "
        "functionals, and CPCM; n=10 per nucleus."
    ),
    41: "7. Discussion, Known Limitations, and Conclusions",
    42: (
        "Error sources fall into four classes. First, electronic-structure method: "
        "GIAO-DFT describes the local environment of bridgehead/quaternary carbon "
        "insufficiently, and C1 is the principal outlier in every model. Second, basis "
        "set: ¹³C still changes by 7.4430 ppm at C2 from def2-TZVP to pcSseg-2. Third, "
        "model approximations: one rigid conformer, harmonic frequencies, no "
        "vibrational-rotational averaging, implicit solvent only, and no explicit CDCl₃. "
        "Fourth, experiment and assignment: SDBS and BMRB use different conditions, SDBS "
        "¹H lacks multiplicity, integrals, and an atom-level mapping, F/G overlap at the "
        "same shift, and BMRB assigns code 4 to C8/C9. Linear calibration is statistical "
        "error compensation; it does not remove those physical or assignment limitations."
    ),
    43: (
        "The work provides three practical confidence levels. Higher confidence applies "
        "to the B3LYP/def2-TZVP matching of 10 carbons and 10 proton environments, "
        "same-level TMS, fully reproducible values, and the joint support of BMRB and "
        "calculated ranking for carbonyl C2 and C5/C6/C10. Moderate confidence applies to "
        "C1/C7 and C3/C4, which BMRB numbers uniquely but the calculation does not "
        "confirm. Lower or tentative confidence applies to the C8/C9 methyl pair, the "
        "overlapping SDBS ¹H F/G signals, and the remaining per-peak ¹H pairings that "
        "lack an atom-level experimental mapping. The report never converts "
        "“closest in calculation” into “experimentally uniquely confirmed”."
    ),
    44: (
        "Literature values are used only as methodological context and are not merged "
        "into a ranking with this project. Among the different protocols summarized by "
        "Toomsalu and Burk, the best listed results are a ¹³C MAE of 1.66 ppm "
        "(PBE0/aug-cc-pVDZ in the CSGT/IGAIM family) and a ¹H MAE of 0.28 ppm (several "
        "functionals/cc-pVTZ in the CSGT/IGAIM family); these are not results from this "
        "project's fixed GIAO/TMS protocol, and the experimental sets and protocols also "
        "differ. This project's direct ¹³C MAE of 4.8408 ppm is higher than the best "
        "value in that literature summary, while its direct ¹H MAE of 0.1068 ppm is "
        "below the contextual 0.28 ppm value. This apparent contrast cannot prove that "
        "one method in this project is “better”, because basis set, shift model, "
        "reference, and samples differ. The supported conclusion is only that this "
        "project's absolute errors and calibration gain must be interpreted within its "
        "own fixed protocol; literature benchmarks cannot replace project "
        "recomputation."
    ),
    45: (
        "Conclusions in five statements. (1) Under the pre-specified gas-phase GIAO "
        "B3LYP/def2-TZVP protocol, direct MAEs are 0.1068 ppm for ¹H and 4.8408 ppm for "
        "¹³C, with maximum absolute deviations of 0.1870 ppm (tentative H12–D) and "
        "15.6864 ppm (C1), respectively; the protocol is therefore still insufficiently "
        "accurate for the bridgehead/quaternary-carbon environment in ¹³C. (2) In-sample "
        "linear calibration with σ=a+bδexp lowers the MAE to 0.0305 ppm for ¹H and "
        "2.8933 ppm for ¹³C, but leave-one-out MAEs return to 0.0388 and 3.5224 ppm, and "
        "the calibrated maximum ¹³C deviation is still 11.9356 ppm; calibrated results "
        "cannot be treated as independent predictive validation. (3) The basis-set "
        "check shows near convergence for ¹H, whereas C2 in ¹³C still changes by "
        "7.4430 ppm from def2-TZVP to pcSseg-2; PBE0, TPSSh, and CPCM also change mean "
        "¹³C shifts by about 1.11, 1.31, and 1.64 ppm, respectively, so method and "
        "solvent uncertainty must be reported separately from experimental error. "
        "(4) Carbonyl C2 and BMRB-unique C5/C6/C10 with agreeing calculated ranks support "
        "more reliable identification, but calculated ranks are exchanged for C1/C7 and "
        "C3/C4, and the C8/C9 methyl pair remains experimentally ambiguous. (5) SDBS ¹H "
        "does not provide atom-level uniqueness: F/G overlap at the same shift and "
        "methyl signals can only be tentatively ordered. DFT values can assist "
        "assignment but cannot alone uniquely confirm every experimental peak."
    ),
    47: "8. Contribution Statement",
    48: (
        "Cui Zhihao maintained the project, completed Stages 0 and 1 and the independent "
        "Stage 1 recheck, and locally completed Stages 2A–2C on 2026-12-17. The Stage 3 "
        "1H/13C integration, statistics, calibration, figures, report, and slides were "
        "completed by a local Codex execution agent explicitly commissioned by Cui "
        "Zhihao; Cui Zhihao retains project and scientific responsibility, and the work "
        "is not attributed to Liu Yixiang. Stage 2–3 material was later uploaded to "
        "GitHub only after separate explicit authorization from Cui Zhihao and is recorded "
        "as commit b5cd5b3; local Stage 4 preparation began from GitHub main baseline "
        "fde8569. The Stage 4 consistency audit, question bank, slide-by-slide script, "
        "versioned reports/slides, and pre-submission QA were completed on 2026-12-25 by "
        "the local Codex execution agent acting under Cui Zhihao's explicit commission. "
        "On that date Cui Zhihao explicitly decided that Chinese, English, and Russian "
        "are the project's three parallel local final language versions, adopted the "
        "scientific qualifications, contribution wording, and version labels in Stage 4 "
        "v1, and authorized the agent to implement that decision from the existing "
        "evidence. The statement records only work supported by evidence; planned tasks, "
        "unperformed peer checks, and future rehearsal are not reported as contributions. "
        "No contact with Liu Yixiang or the instructor, email, chat, notification, formal "
        "submission, external review, two-person mock defense, or upload of the local "
        "Stage 4 changes occurred. Liu Yixiang's peer check, both participants' "
        "independent verification and real rehearsal, the instructor's confirmation of "
        "the exact template/channel, and formal submission remain outstanding. The task "
        "plan, method baseline, original division, and 30% / 50% / 20% shares are "
        "unchanged."
    ),
    49: "9. References",
    54: "10. Input Files, Scripts, and Evidence Archive Index",
}


ENGLISH_TABLES = [
    [
        ["Item", "Content"],
        ["Course", "Quantum-chemical methods for describing properties of molecular and crystalline systems"],
        ["Project", "Project 10: NMR spectra of organic molecules — chemical shifts and signal assignment"],
        ["Molecule", "Natural (1R,4R)-(+)-camphor, C₁₀H₁₆O, one fixed conformer"],
        ["Executor", "Cui Zhihao (Цуй Чжихао / Alexander)"],
        ["Instructor", "Собалев Сергей Александрович"],
        ["Date", "2026-12-25"],
        [
            "Independent work and data provenance",
            "This report is the result of Cui Zhihao's independent work. Except for the "
            "explicitly cited public experimental and literature data from SDBS, BMRB, "
            "and other sources, all project data, code, and calculation results were "
            "provided by Cui Zhihao. As of 2026-12-25, his email had still received no "
            "project-related code or calculation results. Public repository: "
            "https://github.com/cuiz12031-bot/quantumchem-camphor-nmr",
        ],
    ],
    [
        ["Basis-set change", "¹H mean / maximum (n=16 atoms)", "¹³C mean / maximum (n=10 atoms)"],
        ["def2-SVP → def2-TZVP", "0.0940 / 0.1983 (H12)", "3.3672 / 11.8525 (C2)"],
        ["def2-TZVP → pcSseg-2", "0.0232 / 0.0329 (H17)", "1.7340 / 7.4430 (C2)"],
    ],
    [
        ["Change", "¹H mean / maximum (n=16)", "¹³C mean / maximum (n=10)"],
        ["B3LYP → PBE0", "0.0217 / 0.0415 (H20)", "1.1071 / 1.6627 (C4)"],
        ["B3LYP → TPSSh", "0.0149 / 0.0639 (H14)", "1.3098 / 5.3690 (C2)"],
        ["Gas → CPCM", "0.0733 / 0.1820 (H25)", "1.6387 / 8.2390 (C2)"],
    ],
    [
        ["Peak", "Atom/group", "σ", "δcalc", "δexp", "Deviation", "Confidence/ambiguity"],
        ["A", "H13", "29.3190", "2.2760", "2.3600", "−0.0840", "Tentative: rank-based pairing"],
        ["B", "H15", "29.6500", "1.9450", "2.0940", "−0.1490", "Tentative: rank-based pairing"],
        ["C", "H14", "29.7460", "1.8490", "1.9600", "−0.1110", "Tentative: rank-based pairing"],
        ["D", "H12", "29.9340", "1.6610", "1.8480", "−0.1870", "Tentative: rank-based pairing"],
        ["E", "H17", "29.9910", "1.6040", "1.6800", "−0.0760", "Tentative: rank-based pairing"],
        ["F", "H18", "30.3240", "1.2710", "1.3700", "−0.0990", "Overlap/positional ambiguity"],
        ["G", "H16", "30.3620", "1.2330", "1.3700", "−0.1370", "Overlap/positional ambiguity"],
        ["J", "H19+H20+H21", "30.6850", "0.9100", "0.9610", "−0.0510", "C8/C9 ambiguous pair"],
        ["K", "H25+H26+H27", "30.7837", "0.8113", "0.9150", "−0.1037", "Tentative: rank-based pairing"],
        ["L", "H22+H23+H24", "30.8270", "0.7680", "0.8380", "−0.0700", "C8/C9 ambiguous pair"],
    ],
    [
        ["BMRB peak", "Atom", "σ", "δcalc", "δexp", "Deviation", "Experimental/computational status"],
        ["C10", "C1", "119.0940", "62.4818", "46.7954", "+15.6864", "Experimentally unique (BMRB 1)"],
        ["C8", "C2", "−42.3100", "223.8858", "219.8218", "+4.0640", "Experimentally unique (BMRB 1)"],
        ["C6", "C3", "134.8000", "46.7757", "43.2936", "+3.4821", "Experimentally unique (BMRB 1)"],
        ["C7", "C4", "132.8660", "48.7097", "43.0116", "+5.6981", "Experimentally unique (BMRB 1)"],
        ["C4", "C5", "150.7510", "30.8247", "27.0316", "+3.7931", "Experimentally unique (BMRB 1)"],
        ["C5", "C6", "147.6110", "33.9648", "29.8916", "+4.0732", "Experimentally unique (BMRB 1)"],
        ["C9", "C7", "129.4230", "52.1527", "57.7090", "−5.5563", "Experimentally unique (BMRB 1)"],
        ["C1", "C8", "160.6080", "20.9677", "19.1403", "+1.8274", "C8/C9 ambiguous pair"],
        ["C2", "C9", "159.7510", "21.8247", "19.7778", "+2.0469", "C8/C9 ambiguous pair"],
        ["C3", "C10", "170.1420", "11.4338", "9.2534", "+2.1804", "Experimentally unique (BMRB 1)"],
    ],
    [
        ["Group", "Model", "¹H MAE before → after", "¹H maximum", "¹³C MAE before → after", "¹³C maximum"],
        ["Main result", "B3LYP/TZVP gas", "0.1068 → 0.0305", "0.1870", "4.8408 → 2.8933", "15.6864"],
        ["Basis set", "B3LYP/SVP gas", "0.2313 → 0.0674", "0.3853", "4.0670 → 2.7241", "11.7508"],
        ["Basis set", "B3LYP/pcSseg-2 gas", "0.0891 → 0.0347", "0.1771", "6.2998 → 2.7864", "17.1243"],
        ["Functional", "PBE0/TZVP gas", "0.1208 → 0.0321", "0.1845", "4.0622 → 2.6623", "14.4436"],
        ["Functional", "TPSSh/TZVP gas", "0.0928 → 0.0362", "0.1631", "4.1656 → 2.7867", "14.5483"],
        ["Solvent", "B3LYP/TZVP CPCM", "0.0663 → 0.0477", "0.1157", "6.1563 → 2.7758", "17.8483"],
    ],
    [
        ["Category", "Path or file"],
        ["Structure/numbering", "01_structure/atom_mapping.csv; camphor_numbered.png; camphor_opt.xyz"],
        ["Main calculation results", "04_analysis/nmr_b3lyp_tzvp.csv; 04_analysis/assignment_13C_stage3.csv"],
        ["Parameter/method tables", "basis_convergence.csv; functional.csv; solvent.csv; final_shift_sensitivity.csv"],
        ["Assignment and statistics", "assignment_1H.csv; mae.csv; linear_fit.csv"],
        ["Figures", "final_plot_1H.png; final_plot_13C.png; final_comparison_mae.png; final_shift_sensitivity.png"],
        ["Generation/verification scripts", "04_analysis/scripts/build_stage3_analysis.py; plot_stage3.py; verify_stage3.py"],
        ["Report scripts", "05_report/scripts/build_final_report.py; export_word_pdf.ps1"],
        ["Original ORCA index", "02_calcs/EXTERNAL_DATA.md; full external output paths and SHA-256 values are listed there"],
        ["Validation evidence", "04_analysis/stage3_validation_report.md; 04_analysis/stage3_protected_hashes.csv"],
        ["Stage 4 local QA", "04_analysis/stage4_consistency_audit.md; 04_analysis/scripts/verify_stage4.py; 06_defense/submission_checklist.md"],
        ["Defense preparation", "06_defense/speaker_script_ru.md; 06_defense/speaker_script_zh_check.md; 06_defense/qa_notes.md; 06_defense/mock_defense_plan.md"],
    ],
]


def build_english() -> None:
    source = REPORT / "final_draft_zh_stage4_v1.docx"
    output = REPORT / "final_draft_en_stage4_v1.docx"
    document = Document(source)
    for index, text in ENGLISH_PARAGRAPHS.items():
        replace_paragraph_at_index(document, index, text)
    confidence = document.paragraphs[46]
    confidence.runs[0].text = "Confidence statement: "
    confidence.runs[1].text = (
        "Numerical calculations, units, TMS matching, original ORCA parsing, and CSV "
        "recomputation are highly traceable. The evidence level is lower for ¹³C "
        "C1/C7, C3/C4, and C8/C9 and for peak-by-peak ¹H assignment. These conclusions "
        "are reproducible results under the fixed protocol, not a universal accuracy "
        "claim for every functional, conformer, or experimental condition."
    )
    for run in confidence.runs[2:]:
        run.text = ""
    for table_index, values in enumerate(ENGLISH_TABLES):
        set_table(document, table_index, values)
    for section in document.sections:
        for paragraph in section.header.paragraphs:
            if paragraph.text.strip():
                replace_paragraph_text(
                    paragraph,
                    "Quantum-chemical methods for molecular and crystalline systems · "
                    "Project 10 · Camphor NMR",
                )
    properties = document.core_properties
    properties.title = ENGLISH_PARAGRAPHS[0]
    properties.subject = "Camphor 1H/13C NMR computational accuracy and signal assignment"
    properties.language = "en-US"
    properties.comments = (
        "Owner-approved local final wording; Stage 4 v1; no external review or "
        "formal submission recorded."
    )
    document.save(output)


def main() -> None:
    build_chinese()
    build_russian()
    build_english()
    print(
        "Built final_draft_zh_stage4_v1.docx, final_draft_ru_stage4_v1.docx, and "
        "final_draft_en_stage4_v1.docx"
    )


if __name__ == "__main__":
    main()
