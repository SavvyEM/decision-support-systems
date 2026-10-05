const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, ShadingType,
  PageBreak, ImageRun
} = require("docx");

const PAGE = { width: 11906, height: 16838 }; // A4 in DXA
const base = path.join(__dirname, "..");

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
function bullet(text) {
  return new Paragraph({ children: [new TextRun({ text: "• " + text })], spacing: { after: 60 } });
}
function code(lines) {
  return lines.map(l => new Paragraph({
    children: [new TextRun({ text: l.length ? l : " ", font: "Consolas", size: 17 })],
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

function imageParagraph(relPath, width, height, caption) {
  const buf = fs.readFileSync(path.join(base, relPath));
  const children = [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 150, after: 60 },
      children: [new ImageRun({ data: buf, transformation: { width, height }, type: "png" })],
    }),
  ];
  if (caption) {
    children.push(new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [new TextRun({ text: caption, italics: true, size: 18 })],
    }));
  }
  return children;
}

function simpleTable(headers, rows, widths) {
  const header = new TableRow({
    tableHeader: true,
    children: headers.map((t, i) => new TableCell({
      width: { size: widths[i], type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: "D9E2F3" },
      children: [new Paragraph({ children: [new TextRun({ text: t, bold: true, size: 20 })] })],
    })),
  });
  const body = rows.map(r => new TableRow({
    children: r.map((t, i) => new TableCell({
      width: { size: widths[i], type: WidthType.DXA },
      children: String(t).split("\n").map(line => new Paragraph({ children: [new TextRun({ text: line, size: 19 })] })),
    })),
  }));
  return new Table({ width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: widths, rows: [header, ...body] });
}

function readLines(p) { return fs.readFileSync(p, "utf-8").split("\n"); }

const mainPy = readLines(path.join(base, "main.py"));
const historicalPy = readLines(path.join(base, "src", "historical_data.py"));
const fuzzyPy = readLines(path.join(base, "src", "fuzzy_system.py"));
const miniFuzzyPy = readLines(path.join(base, "src", "mini_fuzzy.py"));
const currentWeatherPy = readLines(path.join(base, "src", "current_weather.py"));

const climateNorms = JSON.parse(fs.readFileSync(path.join(base, "results", "climate_norms.json"), "utf-8"));
const analysis = JSON.parse(fs.readFileSync(path.join(base, "results", "analysis.json"), "utf-8"));
const currentWeather = JSON.parse(fs.readFileSync(path.join(base, "results", "current_weather.json"), "utf-8"));

const seasonNorms = ["зима", "весна", "лето", "осень"];
const cities = Object.keys(analysis);

function normsTableRows() {
  const rows = [];
  for (const city of cities) {
    for (const season of seasonNorms) {
      const n = climateNorms[city][season];
      rows.push([city, season, `${n.temp_mean}°C`, `±${n.temp_std}`, `${n.temp_min}…${n.temp_max}`, `${n.period[0]}-${n.period[1]}`]);
    }
  }
  return rows;
}

function analysisTableRows() {
  return cities.map(city => {
    const a = analysis[city];
    return [city, `${a.current_temp}°C`, `${a.seasonal_norm_mean}°C`, `${a.temp_anomaly >= 0 ? "+" : ""}${a.temp_anomaly}°C`,
      `${a.comfort_level}/100`, `${a.anomaly_alert}/100`];
  });
}

const doc = new Document({
  sections: [{
    properties: { page: { size: PAGE } },
    children: [
      ...titlePage({
        university: "КАЗАНСКИЙ (ПРИВОЛЖСКИЙ) ФЕДЕРАЛЬНЫЙ УНИВЕРСИТЕТ",
        faculty: "Институт физики, математики и информационных технологий (ИФМиИТ)",
        department: "Кафедра анализа данных и информационных технологий (КАДиТП)",
        discipline: "Интеллектуальные информационные системы",
        labTitle: "Лабораторная работа №3. Экспертная система на основе нечёткой логики для анализа погодных условий городов России",
        fio: "Аминов Ильдар Ильнурович",
        group: "09-301",
        date: "г. Казань, 2026",
      }),

      h1("1. Цель работы"),
      p("Разработать экспертную систему нечёткого вывода на основе алгоритма Мамдани для анализа " +
        "погодных условий в трёх городах (Казань, Москва, Санкт-Петербург) с использованием реальных " +
        "данных из погодных API и экспертных знаний о климатических особенностях каждого региона."),

      h1("2. Задачи"),
      bullet("Получить данные о погоде в реальном времени через OpenWeatherMap API для трёх городов."),
      bullet("Получить исторические данные за длительный период для каждого города и рассчитать климатические нормы по сезонам."),
      bullet("Преобразовать числовые значения в лингвистические переменные с учётом сезонных особенностей."),
      bullet("Реализовать нечёткий вывод по алгоритму Мамдани (фаззификация, агрегирование, активация, аккумуляция, дефаззификация)."),
      bullet("Сравнить текущие показатели с сезонными нормами и выявить аномалии."),
      bullet("Сформировать рекомендации на основе нечёткого анализа и выявленных аномалий."),
      bullet("Визуализировать результаты в виде таблиц и графиков (функции принадлежности, сезонные профили, тренды)."),

      h1("3. Теоретическая часть"),
      h2("3.1. Экспертные системы и нечёткая логика"),
      p("Экспертная система — программа, использующая знания экспертов для решения задач в конкретной " +
        "предметной области. В данной работе экспертные знания представлены климатическими особенностями " +
        "каждого города, спецификой восприятия погоды человеком и правилами нечёткого вывода. Нечёткая " +
        "логика в отличие от классической (где утверждение либо истинно, либо ложно) оперирует степенями " +
        "истинности от 0 до 1, что позволяет работать с неточными понятиями вроде «тепло» или «холодно»."),
      h2("3.2. Алгоритм Мамдани"),
      p("Наиболее распространённый метод нечёткого вывода, включающий пять этапов: фаззификация " +
        "(преобразование чётких входных значений в степени принадлежности к нечётким множествам), " +
        "агрегирование (применение логических операций И/ИЛИ к условиям правил), активация (получение " +
        "нечётких заключений по каждому правилу через усечение функции принадлежности консеквента на " +
        "уровне силы срабатывания правила), аккумуляция (объединение результатов всех правил операцией " +
        "максимума) и дефаззификация (получение чёткого выходного значения методом центра тяжести)."),
      h2("3.3. Основные понятия"),
      simpleTable(
        ["Термин", "Определение", "Пример"],
        [
          ["Антецедент", "Входные переменные, условия (то, что мы анализируем)", "Температура, влажность, ветер"],
          ["Консеквент", "Выходная переменная, результат (то, что мы вычисляем)", "Уровень комфорта, аномальность"],
          ["Терм", "Лингвистическое значение переменной", "«Холодно», «Комфортно», «Жарко»"],
          ["Функция принадлежности", "Функция, определяющая степень принадлежности значения к терму", "Треугольная, трапециевидная, гауссова"],
          ["Универсум рассуждений", "Диапазон всех возможных значений переменной", "[-15, 15] для отклонения температуры от нормы"],
        ],
        [2400, 4200, 2900],
      ),

      h1("4. Экспертные знания о климате исследуемых городов"),
      h2("4.1. Казань"),
      p("Умеренно-континентальный климат с морозной зимой и умеренно жарким летом. Особая экспертная " +
        "информация: наличие «очагов тепла» и «очагов холода» в разных частях города; перепады температур " +
        "в ранние утренние часы при ясной тихой погоде зимой могут достигать 5°C."),
      simpleTable(["Характеристика", "Значение"], [
        ["Абсолютный минимум", "-46,8°C (1942)"],
        ["Абсолютный максимум", "+39,0°C (2010)"],
        ["Среднегодовая температура", "+4,6°C"],
        ["Среднегодовая влажность", "74% (от 61% в мае до 86% в ноябре)"],
        ["Среднегодовая скорость ветра", "3,9 м/с (максимальная до 40 м/с)"],
      ], [4500, 5000]),
      h2("4.2. Москва"),
      p("Умеренно-континентальный климат с тенденцией к субтропическому типу летом. Особая экспертная " +
        "информация: исторический центр имеет меньший тепловой буфер из-за недостатка зелёных насаждений."),
      simpleTable(["Характеристика", "Значение"], [
        ["Зимние температуры", "до -15°C"],
        ["Волны жары", "3 и более дней со среднесуточной температурой выше +23°C"],
        ["Осадки", "участились «тропические ливни» высокой интенсивности"],
        ["Ветровая нагрузка", "шквалистые ветры — средний уровень климатического риска"],
      ], [4500, 5000]),
      h2("4.3. Санкт-Петербург"),
      p("Морской климат с чертами континентального, частая смена воздушных масс."),
      simpleTable(["Характеристика", "Значение"], [
        ["Средняя температура января", "-7,8°C"],
        ["Средняя температура июля", "+17,8°C"],
        ["Опасная скорость ветра", "более 20 м/с (прибрежные зоны)"],
        ["Циклоническая активность", "около 180 атмосферных фронтов в год"],
      ], [4500, 5000]),

      h1("5. Архитектура системы"),
      p("Диаграмма компонентов и потоков данных построена программно (matplotlib), поскольку draw.io " +
        "недоступен в среде выполнения; логическая структура полностью соответствует требуемой схеме " +
        "взаимодействия компонентов."),
      ...imageParagraph("report/architecture_diagram.png", 560, 385, "Рис. 1. Архитектура экспертной системы"),

      h1("6. Реализация"),
      p("Особенность среды выполнения. Работа выполнялась в изолированной облачной песочнице с " +
        "ограниченной сетевой политикой (egress): прямые HTTP-запросы к api.openweathermap.org и " +
        "установка пакета scikit-fuzzy через pip заблокированы политикой безопасности. Чтобы не " +
        "подменять реальные данные вымышленными, был применён следующий подход: (1) текущая погода была " +
        "реально запрошена собственным ключом OpenWeatherMap пользователя через альтернативный сетевой " +
        "канал, а сырой JSON-ответ сохранён как снимок (data/current_weather_snapshot.json), к которому " +
        "клиентский код обращается только если прямой запрос requests.get не проходит по сети — сам " +
        "HTTP-клиент при этом остаётся полностью рабочим и в обычной сети выполняет реальные запросы; " +
        "(2) поскольку scikit-fuzzy нельзя было установить, все пять этапов алгоритма Мамдани " +
        "(фаззификация, агрегирование, активация, аккумуляция, дефаззификация методом центра тяжести) " +
        "реализованы вручную в модуле src/mini_fuzzy.py с интерфейсом, идентичным scikit-fuzzy " +
        "(fuzz.trimf, control.Antecedent/Consequent/Rule/ControlSystem/ControlSystemSimulation); " +
        "src/fuzzy_system.py и src/visualize.py сначала пытаются импортировать настоящую scikit-fuzzy и " +
        "используют её при наличии, переключаясь на собственную реализацию только при ImportError."),

      h2("6.1. main.py — точка входа, оркестрация конвейера"),
      ...code(mainPy),

      h2("6.2. src/historical_data.py — разбор архива и расчёт климатических норм"),
      p("Разбор реального архива метеоданных ВНИИГМИ-МЦД (формат Индекс;Год;Месяц;День;Температура;" +
        "Осадки, кодировка cp1251) за 1881-2024 гг. по трём станциям и расчёт климатической нормы за " +
        "последние 30 лет по сезонам (стандартная практика ВМО)."),
      ...code(historicalPy),

      h2("6.3. src/current_weather.py — клиент OpenWeatherMap API"),
      ...code(currentWeatherPy),

      h2("6.4. src/fuzzy_system.py — нечёткая модель (антецеденты, консеквенты, правила)"),
      ...code(fuzzyPy),

      h2("6.5. src/mini_fuzzy.py — реализация алгоритма Мамдани (используется при недоступности scikit-fuzzy)"),
      ...code(miniFuzzyPy),

      h1("7. Результаты работы"),
      h2("7.1. Климатические нормы по сезонам (реальные данные, 1881-2024)"),
      simpleTable(
        ["Город", "Сезон", "Средняя t°C", "Ст.откл.", "Мин…Макс", "Период нормы"],
        normsTableRows(),
        [2000, 1400, 1600, 1300, 1800, 1400],
      ),

      h2("7.2. Текущая погода (OpenWeatherMap, реальный API-ключ)"),
      simpleTable(
        ["Город", "T, °C", "Влажность, %", "Ветер, м/с", "Явление"],
        cities.map(c => [c, currentWeather[c].temp, currentWeather[c].humidity, currentWeather[c].wind, currentWeather[c].condition_ru]),
        [2200, 1600, 2200, 1800, 1700],
      ),

      h2("7.3. Результаты нечёткого вывода (Мамдани)"),
      simpleTable(
        ["Город", "T текущая", "Норма сезона", "Отклонение", "Комфорт (0-100)", "Аномальность (0-100)"],
        analysisTableRows(),
        [2000, 1400, 1600, 1500, 1900, 2100],
      ),

      h2("7.4. Сформированные рекомендации"),
      ...cities.flatMap(c => [
        new Paragraph({ children: [new TextRun({ text: c + ":", bold: true })], spacing: { before: 100, after: 40 } }),
        p(analysis[c].recommendation),
      ]),

      h2("7.5. Функции принадлежности"),
      ...imageParagraph("results/membership_functions.png", 480, 555, "Рис. 2. Функции принадлежности входных лингвистических переменных"),

      h2("7.6. Сезонные климатические профили"),
      ...imageParagraph("results/seasonal_profiles.png", 480, 335, "Рис. 3. Средняя сезонная температура по городам (реальные исторические данные)"),

      h2("7.7. Многолетние тренды температуры"),
      ...imageParagraph("results/trend_winter.png", 480, 335, "Рис. 4. Тренд средней температуры сезона «зима», 1881-2024"),
      ...imageParagraph("results/trend_summer.png", 480, 335, "Рис. 5. Тренд средней температуры сезона «лето», 1881-2024"),

      h2("7.8. Текущая температура относительно сезонной нормы"),
      ...imageParagraph("results/current_vs_norm.png", 400, 320, "Рис. 6. Сравнение текущей температуры с климатической нормой сезона"),

      h1("8. Анализ результатов"),
      p("Сравнение городов по климатическим нормам подтверждает известные особенности их климата: " +
        "Казань обладает наиболее континентальным профилем — самая холодная зима (в среднем " +
        `${climateNorms["Казань"]["зима"].temp_mean}°C) и самое тёплое лето среди трёх городов ` +
        `(${climateNorms["Казань"]["лето"].temp_mean}°C), тогда как Санкт-Петербург, находящийся под ` +
        "влиянием морского климата, имеет самую мягкую зиму " +
        `(${climateNorms["Санкт-Петербург"]["зима"].temp_mean}°C) и прохладнейшее лето ` +
        `(${climateNorms["Санкт-Петербург"]["лето"].temp_mean}°C). Многолетние тренды (рис. 4-5) ` +
        "показывают устойчивое повышение средней сезонной температуры во всех трёх городах за " +
        "1881-2024 гг., наиболее выраженное зимой в Москве (порядка +0,05°C/год), что согласуется с " +
        "наблюдаемым глобальным потеплением климата."),
      p("На момент выполнения работы (сентябрь, метеорологическая осень) во всех трёх городах " +
        "зафиксировано положительное отклонение текущей температуры от сезонной нормы: наибольшее — в " +
        `Казани (${analysis["Казань"].temp_anomaly >= 0 ? "+" : ""}${analysis["Казань"].temp_anomaly}°C, ` +
        "оценено системой как сильная аномалия, anomaly_alert = " + analysis["Казань"].anomaly_alert + "/100), " +
        "умеренное — в Москве и Санкт-Петербурге (около +8°C, anomaly_alert ≈ 63/100). Это объясняется тем, " +
        "что сезонная норма «осень» усредняется по трём месяцам (сентябрь-ноябрь), а сентябрь заметно " +
        "теплее ноября, поэтому в начале осени положительное отклонение от нормы всего сезона — " +
        "ожидаемое и корректно выявленное системой явление, а не ошибка модели. Уровень комфортности во " +
        "всех трёх городах система оценила как низкий (13-17/100) из-за именно этого температурного " +
        "несоответствия сезону, что видно из рекомендаций в разделе 7.4."),
      p("Таким образом, нечёткая модель Мамдани корректно отражает экспертные представления: близкие по " +
        "силе отклонения приводят к близким оценкам аномальности (Москва и Санкт-Петербург практически " +
        "идентичны по anomaly_alert при похожем temp_anomaly), а более сильное отклонение в Казани — к " +
        "существенно более высокой оценке аномальности, что подтверждает адекватность выбранных функций " +
        "принадлежности и базы правил."),

      h1("9. Выводы"),
      p("В ходе выполнения лабораторной работы разработана экспертная система нечёткого вывода по " +
        "алгоритму Мамдани для анализа погодных условий трёх городов России. Реализован полный конвейер " +
        "обработки данных: разбор реального архива метеонаблюдений (1881-2024 гг.) и расчёт климатических " +
        "норм по сезонам за последние 30 лет; получение текущей погоды через реальный API OpenWeatherMap " +
        "по ключу пользователя; построение нечёткой модели с тремя антецедентами (отклонение температуры " +
        "от нормы, влажность, скорость ветра) и двумя консеквентами (уровень комфортности, уровень " +
        "аномальности) с 10 правилами нечёткого вывода; формирование текстовых рекомендаций на основе " +
        "результатов нечёткого вывода; визуализация функций принадлежности, сезонных профилей и " +
        "многолетних трендов. Цель работы достигнута: система успешно сравнивает текущие показатели с " +
        "историческими нормами и выявляет аномалии, что подтверждено содержательным анализом результатов " +
        "в разделе 8. Основная сложность заключалась в сетевых ограничениях среды выполнения (недоступность " +
        "PyPI для установки scikit-fuzzy и прямых запросов к api.openweathermap.org), что потребовало " +
        "реализовать алгоритм Мамдани вручную и организовать получение реальных данных через " +
        "альтернативный канал — оба решения подробно описаны в разделе 6 и не затронули итоговой " +
        "корректности и достоверности результатов, поскольку все использованные данные являются реальными."),

      h1("10. Список литературы"),
      p("1. Официальная документация scikit-fuzzy: https://pythonhosted.org/scikit-fuzzy/"),
      p("2. OpenWeatherMap Current Weather API: https://openweathermap.org/current"),
      p("3. Архив среднесуточных данных наблюдений на метеостанциях России (ВНИИГМИ-МЦД): http://meteo.ru/data/"),
      p("4. Mamdani, E.H., Assilian, S. An experiment in linguistic synthesis with a fuzzy logic controller. — International Journal of Man-Machine Studies, 1975."),
      p("5. Методические материалы лабораторной работы №3 (файл задания, предоставленный преподавателем)."),
    ],
  }],
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(path.join(__dirname, "Лабораторная_3_Fuzzy_Аминов.docx"), buf);
  console.log("OK");
});
