const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  PageBreak, PageOrientation
} = require("docx");

const PAGE = { width: 11906, height: 16838 }; // A4 in DXA

function titlePage({ discipline, labTitle, fio, group, university, faculty, department, date }) {
  return [
    new Paragraph({ text: university, alignment: AlignmentType.CENTER, spacing: { before: 200, after: 100 } }),
    new Paragraph({ text: faculty, alignment: AlignmentType.CENTER, spacing: { after: 100 } }),
    new Paragraph({ text: department, alignment: AlignmentType.CENTER, spacing: { after: 1600 } }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [new TextRun({ text: "ОТЧЁТ", bold: true, size: 32 })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [new TextRun({ text: "по дисциплине «" + discipline + "»", size: 26 })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 1600 },
      children: [new TextRun({ text: labTitle, bold: true, size: 26 })],
    }),
    new Paragraph({ text: "", spacing: { after: 1400 } }),
    new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { after: 80 }, children: [new TextRun({ text: "Выполнил: " + fio })] }),
    new Paragraph({ alignment: AlignmentType.RIGHT, spacing: { after: 80 }, children: [new TextRun({ text: "Группа: " + group })] }),
    new Paragraph({ text: "", spacing: { after: 2000 } }),
    new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: date })] }),
    new Paragraph({ children: [new PageBreak()] }),
  ];
}

function h1(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_1, spacing: { before: 300, after: 150 } });
}
function h2(text) {
  return new Paragraph({ text, heading: HeadingLevel.HEADING_2, spacing: { before: 200, after: 120 } });
}
function p(text, opts = {}) {
  return new Paragraph({ children: [new TextRun({ text, ...opts })], spacing: { after: 120 } });
}
function code(lines) {
  return lines.map(l => new Paragraph({
    children: [new TextRun({ text: l.length ? l : " ", font: "Consolas", size: 18 })],
    spacing: { after: 0 },
    shading: { type: ShadingType.CLEAR, fill: "F2F2F2" },
  }));
}

function resultsTable(rows) {
  const header = new TableRow({
    tableHeader: true,
    children: ["№", "Категория", "Запрос", "Основной результат"].map((t, i) =>
      new TableCell({
        width: { size: [500, 2500, 3200, 3300][i], type: WidthType.DXA },
        shading: { type: ShadingType.CLEAR, fill: "D9E2F3" },
        children: [new Paragraph({ children: [new TextRun({ text: t, bold: true, size: 20 })] })],
      })
    ),
  });
  const body = rows.map((r, idx) => new TableRow({
    children: [String(idx + 1), r.category, r.query, r.primary_result || "—"].map((t, i) =>
      new TableCell({
        width: { size: [500, 2500, 3200, 3300][i], type: WidthType.DXA },
        children: String(t).split("\n").map(line => new Paragraph({ children: [new TextRun({ text: line, size: 18 })] })),
      })
    ),
  }));
  return new Table({
    width: { size: 9500, type: WidthType.DXA },
    columnWidths: [500, 2500, 3200, 3300],
    rows: [header, ...body],
  });
}

const summary = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "results", "extracted", "summary.json"), "utf-8"));
const mainPy = fs.readFileSync(path.join(__dirname, "..", "main.py"), "utf-8").split("\n");
const clientPy = fs.readFileSync(path.join(__dirname, "..", "src", "wolfram_client.py"), "utf-8").split("\n");
const runLog = fs.readFileSync(path.join(__dirname, "..", "logs", "run.log"), "utf-8").split("\n").filter(Boolean);

const doc = new Document({
  sections: [{
    properties: { page: { size: PAGE } },
    children: [
      ...titlePage({
        university: "КАЗАНСКИЙ (ПРИВОЛЖСКИЙ) ФЕДЕРАЛЬНЫЙ УНИВЕРСИТЕТ",
        faculty: "Институт физики, математики и информационных технологий (ИФМиИТ)",
        department: "Кафедра анализа данных и информационных технологий (КАДиТП)",
        discipline: "Интеллектуальные информационные системы",
        labTitle: "Практика: Интеграция экспертной системы Wolfram Alpha через API",
        fio: "Аминов Ильдар Ильнурович",
        group: "09-301",
        date: "г. Казань, 2026",
      }),

      h1("1. Цель работы"),
      p("Научиться взаимодействовать с внешней экспертной системой Wolfram|Alpha через API для получения структурированных знаний и интеллектуальной обработки запросов."),

      h1("2. Описание программы"),
      p("Программа реализована на языке Python 3 с модульной архитектурой: конфигурация (src/config_loader.py), " +
        "HTTP-клиент API (src/wolfram_client.py), обработка ответов (src/response_processor.py), " +
        "сохранение результатов (src/storage.py) и логирование (src/logger_setup.py). " +
        "Точка входа — main.py, читает список из 15 запросов (config/queries.json), " +
        "последовательно выполняет их через Wolfram|Alpha Full Results API (v2/query), " +
        "извлекает интерпретацию запроса и основной результат из JSON-ответа и сохраняет " +
        "полные и извлечённые данные в отдельные файлы (results/raw и results/extracted)."),
      p("Обработка ошибок: сетевые сбои обрабатываются через retry с экспоненциальной задержкой " +
        "(до 3 попыток), ошибки самого API Wolfram|Alpha перехватываются отдельно и не прерывают " +
        "выполнение остальных запросов. Все события логируются в logs/run.log."),

      h1("3. Листинг кода"),
      h2("3.1. main.py (точка входа)"),
      ...code(mainPy),
      h2("3.2. src/wolfram_client.py (HTTP-клиент API)"),
      ...code(clientPy),

      h1("4. Результаты выполнения всех 15 запросов"),
      p("Ниже приведены реальные результаты запросов к Wolfram|Alpha API (AppID предоставлен студентом, " +
        "запуск выполнен 19.09.2026). Полные JSON-ответы сохранены в results/raw/, извлечённые данные — " +
        "в results/extracted/."),
      resultsTable(summary),

      h1("5. Фрагмент лога выполнения программы (logs/run.log)"),
      ...code(runLog.slice(0, 20)),
      p("(полный лог — см. приложенный файл logs/run.log)"),

      h1("6. Выводы"),
      p("В ходе выполнения работы получен практический опыт взаимодействия с внешней экспертной " +
        "системой Wolfram|Alpha через REST API: регистрация AppID, формирование HTTP GET-запросов, " +
        "разбор JSON-ответов произвольной вложенности (pods/subpods), выделение из них ключевой " +
        "информации и организация модульной архитектуры (конфигурация / сеть / обработка / хранение / " +
        "логирование) с обработкой сетевых ошибок и ведением журнала выполнения. Все 15 запросов " +
        "(10 обязательных категорий и 5 дополнительных) выполнены успешно, результаты сохранены " +
        "в структурированном виде."),
    ],
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(path.join(__dirname, "Лабораторная_1_Wolfram_Alpha_Аминов.docx"), buf);
  console.log("OK");
});
