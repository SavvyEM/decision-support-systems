const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, ShadingType,
  PageBreak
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
function resultBlock(lines) {
  return lines.map(l => new Paragraph({
    children: [new TextRun({ text: l.length ? l : " ", font: "Consolas", size: 18, color: "1F4E79" })],
    spacing: { after: 0 },
    shading: { type: ShadingType.CLEAR, fill: "EAF1FB" },
  }));
}

function readLines(p) {
  return fs.readFileSync(p, "utf-8").split("\n");
}

// Extract the block of lines belonging to one section from lab2_query_results.txt
function extractSection(allLines, marker) {
  const startIdx = allLines.findIndex(l => l.includes(marker));
  if (startIdx === -1) return [];
  let end = allLines.length;
  for (let i = startIdx + 1; i < allLines.length; i++) {
    if (allLines[i].startsWith("====")) { end = i - 1; break; }
  }
  return allLines.slice(startIdx, end).map(l => l.trimEnd());
}

const base = path.join(__dirname, "..");
const resultsAll = readLines(path.join(base, "lab2_query_results.txt"));

const weatherPl = readLines(path.join(base, "weather.pl"));
const familyPl = readLines(path.join(base, "family.pl"));
const employeesPl = readLines(path.join(base, "employees.pl"));
const employeesProgPl = readLines(path.join(base, "employees_prog.pl"));
const departmentPl = readLines(path.join(base, "department.pl"));
const violationsPl = readLines(path.join(base, "violations.pl"));

const weatherRes = extractSection(resultsAll, "weather.pl —");
const familyRes = extractSection(resultsAll, "family.pl —");
const employeesRes = extractSection(resultsAll, "employees.pl —");
const employeesProgRes = extractSection(resultsAll, "employees_prog.pl —");
const departmentRes = extractSection(resultsAll, "department.pl —");
const violationsRes = extractSection(resultsAll, "violations.pl —");

const doc = new Document({
  sections: [{
    properties: { page: { size: PAGE } },
    children: [
      ...titlePage({
        university: "КАЗАНСКИЙ (ПРИВОЛЖСКИЙ) ФЕДЕРАЛЬНЫЙ УНИВЕРСИТЕТ",
        faculty: "Институт физики, математики и информационных технологий (ИФМиИТ)",
        department: "Кафедра анализа данных и информационных технологий (КАДиТП)",
        discipline: "Интеллектуальные информационные системы",
        labTitle: "Лабораторная работа №2. Экспертные системы на языке Prolog (SWI-Prolog)",
        fio: "Аминов Ильдар Ильнурович",
        group: "09-301",
        date: "г. Казань, 2026",
      }),

      h1("1. Цель работы"),
      p("Изучить принципы построения баз знаний и простейших экспертных систем на языке логического " +
        "программирования Prolog (среда SWI-Prolog / SWISH). Освоить работу с фактами, правилами, " +
        "унификацией, механизмом бэктрекинга, встроенными предикатами (forall/2, findall/3, " +
        "atomic_list_concat/2, assertz/1, retract/1 и др.), а также разработать собственный мини-проект " +
        "экспертной системы учёта данных."),

      h1("2. Теоретическая часть"),
      p("Prolog — язык логического программирования, программа на котором представляет собой базу знаний, " +
        "состоящую из фактов и правил."),
      p("Факт — безусловное утверждение об отношении между объектами, например: родитель('Илья', 'Марина')."),
      p("Правило — утверждение вида Голова :- Тело, истинное, если истинно тело (конъюнкция подцелей). " +
        "Вычисление в Prolog основано на унификации (сопоставлении термов с подстановкой переменных) и " +
        "резолюции с возвратом (бэктрекингом): при неудаче очередной подцели интерпретатор откатывается " +
        "к последней точке выбора и пробует следующую альтернативу."),
      p("Запрос (цель) вводится после символа ?- ; если в запросе есть свободные переменные, Prolog находит " +
        "все возможные подстановки, при которых цель истинна, перебирая факты и правила базы знаний."),

      h1("3. Задания 1-3. База знаний «Погода и рекомендации» (weather.pl)"),
      p("Файл weather.pl — прототип экспертной системы, дающей рекомендации по погоде для нескольких городов. " +
        "Задание 1: в базу данных добавлен новый город (Екатеринбург, -15°C, снег, 9 м/с). Задание 2: " +
        "добавлено правило wind_advice/2, формирующее рекомендацию в зависимости от силы ветра (три случая: " +
        "сильный, умеренный, слабый ветер). Задание 3: добавлено правило activity_advice/3, рекомендующее " +
        "вид активности исходя из температуры и погодного явления; чтобы правило давало ровно одну " +
        "рекомендацию на комбинацию (Temp, Cond), общий («иначе») случай снабжён явными отрицаниями \\+ " +
        "условий более специфичных правил."),
      h2("3.1. Листинг кода (weather.pl)"),
      ...code(weatherPl),
      h2("3.2. Результаты выполнения запросов"),
      ...resultBlock(weatherRes),

      h1("4. Задание 1. База знаний «Родители и дети» (family.pl)"),
      p("Небольшая база знаний из 11 фактов родитель(Родитель, Ребёнок), описывающая родственные связи " +
        "13 персон. Выполнены два обязательных запроса: поиск всех родителей заданного человека и вывод " +
        "всех пар «родитель — ребёнок» с помощью общего запроса с двумя переменными."),
      h2("4.1. Листинг кода (family.pl)"),
      ...code(familyPl),
      h2("4.2. Результаты выполнения запросов"),
      ...resultBlock(familyRes),

      h1("5. Задание 2. База знаний «Сотрудники фирмы» (employees.pl)"),
      p("База данных из 10 сотрудников (сотрудник/6: фамилия, имя, год приёма, возраст, должность, " +
        "отделение) и таблица окладов по должностям (оклад/2). Дополнительно реализовано правило " +
        "оклад_сотрудника/3, вычисляющее оклад конкретного сотрудника через связь с его должностью."),
      h2("5.1. Листинг кода (employees.pl)"),
      ...code(employeesPl),
      h2("5.2. Результаты выполнения запросов"),
      ...resultBlock(employeesRes),

      h1("6. Задание 3. Сотрудники со специальностью (employees_prog.pl)"),
      p("Расширенная база данных из 10 специалистов (специалист/5: фамилия, имя, год приёма, специальность " +
        "по диплому, занимаемая должность). Выполнены запросы: вывод полного списка сотрудников и выборка " +
        "только сотрудников, занимающих должность «программист»."),
      h2("6.1. Листинг кода (employees_prog.pl)"),
      ...code(employeesProgPl),
      h2("6.2. Результаты выполнения запросов"),
      ...resultBlock(employeesProgRes),

      h1("7. Задание 4. База знаний «Кафедра института» (department.pl)"),
      p("База знаний о сотрудниках кафедры: 8 преподавателей (преподаватель/5, с указанием курса " +
        "кураторства) и 2 лаборанта (лаборант/2). Выполнены запросы: вывод списка всех лаборантов и " +
        "выборка преподавателей-кураторов 3-го курса."),
      h2("7.1. Листинг кода (department.pl)"),
      ...code(departmentPl),
      h2("7.2. Результаты выполнения запросов"),
      ...resultBlock(departmentRes),

      h1("8. Проект «Учёт нарушений ПДД» — расширенный набор (пп. 1-9)"),
      p("В качестве итогового мини-проекта выбран расширенный набор функций (пп. 1-9) для темы «Отслеживание " +
        "нарушений ПДД конкретного автомобиля». База данных ведётся динамически (директива :- dynamic) и " +
        "поддерживает полный цикл CRUD-операций:"),
      p("п.1 — справочник типов нарушений со штрафами (тип_нарушения/3); п.2 — фиксация нового нарушения " +
        "(zafiksirovat_narushenie/3, с проверкой на дублирование через \\+); п.3 — поиск всех нарушений " +
        "конкретного автомобиля (findall/3); п.4 — подсчёт количества нарушений автомобиля; п.5 — вывод " +
        "всех нарушений в системе (forall/2 + format/2); п.6 — проверка наличия нарушений у автомобиля " +
        "(true/false); п.7 — удаление конкретного нарушения (retract/1); п.8 — обновление статуса " +
        "нарушения, например пометка «оплачено» (retract/1 + assertz/1); п.9 — поиск всех нарушений " +
        "заданного типа по всем автомобилям."),
      h2("8.1. Листинг кода (violations.pl)"),
      ...code(violationsPl),
      h2("8.2. Результаты выполнения запросов"),
      p("Ниже показана полная последовательность операций: фиксация нового нарушения, поиск по автомобилю, " +
        "подсчёт, вывод всех записей, проверка наличия, удаление, обновление статуса и поиск по типу — " +
        "с повторными запросами после каждого изменения базы данных, подтверждающими, что состояние базы " +
        "меняется корректно."),
      ...resultBlock(violationsRes),

      h1("9. Ответы на контрольные вопросы"),
      h2("9.1. Чем факт отличается от правила в Prolog?"),
      p("Факт — это безусловное утверждение об отношении между объектами (например, weather('Москва', 5, " +
        "дождь, 7).), которое всегда считается истинным. Правило имеет вид Голова :- Тело и истинно только " +
        "тогда, когда истинно его тело — конъюнкция одной или нескольких подцелей (например, " +
        "temp_advice(Temp, Совет) :- Temp < -10.). Иными словами, факт — частный случай правила с пустым, " +
        "всегда истинным телом."),
      h2("9.2. Как выполнить запрос с переменными и что означает результат?"),
      p("Запрос с переменными записывается как ?- предикат(Арг1, ..., АргN)., где часть аргументов — " +
        "переменные (идентификаторы с заглавной буквы). Интерпретатор пытается унифицировать запрос с " +
        "каждым фактом/правилом базы знаний; при успехе переменные получают конкретные значения (например, " +
        "X = 'Елена'), которые выводятся как результат. Если решений несколько, Prolog находит их все по " +
        "очереди через механизм бэктрекинга (в SWI-Prolog — по нажатию клавиши «;»), а если решений нет — " +
        "возвращает false."),
      h2("9.3. Для чего используется предикат forall/2?"),
      p("forall(Условие, Действие) — встроенный предикат, который перебирает по очереди все решения цели " +
        "Условие и для каждого из них проверяет, что выполняется цель Действие. Он применяется, когда нужно " +
        "не собрать список решений, а выполнить побочное действие (обычно вывод на экран через format/2 " +
        "или write/1) для каждого элемента базы знаний, удовлетворяющего условию — например, вывести советы " +
        "по погоде для всех городов (show_all_advices) или все зафиксированные нарушения " +
        "(vyvesti_vse_narusheniya)."),
      h2("9.4. Как объединить несколько строк в одну в Prolog?"),
      p("Для объединения (конкатенации) строк/атомов в Prolog используется встроенный предикат " +
        "atomic_list_concat(СписокЧастей, Результат): он последовательно «склеивает» все элементы списка " +
        "в один атом. Есть и трёхаргументная форма atomic_list_concat(Список, Разделитель, Результат), " +
        "которая вставляет заданный разделитель между частями. В данной работе он применён в правиле " +
        "advice_for/2 для сборки итоговой рекомендации из нескольких отдельных фраз (по температуре, " +
        "явлению, ветру и активности) в одно связное предложение."),

      h1("10. Выводы"),
      p("В ходе выполнения лабораторной работы изучены основы логического программирования на языке " +
        "Prolog: построение баз знаний из фактов и правил, унификация, бэктрекинг, а также ключевые " +
        "встроенные предикаты (forall/2, findall/3, atomic_list_concat/2, assertz/1, retract/1, " +
        "retractall/1, отрицание \\+). Разработаны и полностью проверены шесть баз знаний: расширенная " +
        "экспертная система рекомендаций по погоде (задания 1-3), три учебные базы данных о людях и " +
        "сотрудниках (задания 1-4) и итоговый мини-проект «Учёт нарушений ПДД» с динамическим изменением " +
        "базы знаний (расширенный набор, пп. 1-9), реализующий полный цикл операций CRUD (создание, " +
        "чтение, обновление, удаление фактов). Все результаты запросов, приведённые в отчёте, получены " +
        "путём реального выполнения программ и подтверждают корректность разработанных баз знаний и " +
        "правил."),
    ],
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(path.join(__dirname, "Лабораторная_2_Prolog_Аминов.docx"), buf);
  console.log("OK");
});
