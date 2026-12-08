# Оригінальні джерела та умови використання

**Публічний репозиторій.** Файли третіх сторін додаються тільки коли перевірено право їх поширювати. В іншому разі наведено першоджерело, а доступ організовується окремо. Прямі редаговані посилання Google Drive не публікуються.

## 01 Безпека
- **КМДА:** [офіційна історія повітряних тривог у місті Києві](https://data.kyivcity.gov.ua/dataset/statystyka-povitrianykh-tryvoh-u-misti-kyievi). Це сповіщення, не удари та не відчуття безпеки.
- **КМІС, вересень 2025:** [Discuss Data, оригінальні дані, кодбук і умови ODC-By](https://discuss-data.net/dataset/df2ad845-92b1-48c0-89a5-9cb19c150b19/). Запитання про гіпотетичну еміграцію ≠ фактичний переїзд.
- **ОПОРА/FAMA:** [дослідження](https://oporaua.org/vybory/aktualizaciya-derzhavnogo-reyestru-viborciv-v-umovah-peremishhennya-gromadyan-masshtabi-povedinka-ta-bar-yeri-kil-kisne-doslidzhennya-26091). Запит на мікродані надіслано, не публікувати неотримані дані.

## 02 Економіка
- **КМДА:** [показники ринку праці Києва](https://dprp.kyivcity.gov.ua/pokaznyky-rynku-pratsi-mista-kyieva).
- **КМІС:** [обстеження матеріального становища 1994–2025](https://zenodo.org/records/23232488); **ODC-By 1.0**, відкритий CSV і кодбук у `data/open/kiis_financial_1994_2025/`.
- **Info Sapiens / Omnibus:** [внутрішні переміщення, 2022–2026; Discuss Data, ODbL](https://discuss-data.net/dataset/489f91e0-496d-4318-bd12-9aaa803e4c6e/).
- **Info Sapiens Employment and Self-being 2020–2026:** [Discuss Data, ODbL](https://discuss-data.net/dataset/e102dfdc-9c54-4102-989c-a0dbf1a7fead/). Стиснений SAV у `data/open/info_sapiens_employment_2020_2026/`.
- **CASE / КМІС:** [економічні можливості та наміри виїхати, 2025](https://cost.ua/ekonomichni-mozhlyvosti-zdatni-strymaty-migratsiyu-ukrayintsiv-rezultaty-opytuvannya/). Відкритого CSV підтверджено не було.
- **MOBILISE:** [UK Data Service study 856910](https://reshare.ukdataservice.ac.uk/856910/); обмежений доступ, не копіювати в public GitHub.

## 03 Житло
- **Держстат / UNICEF MICS 2025–2026:** [офіційний набір](https://stat.gov.ua/uk/publications/mikrodani-mics-v-ukrayini-2025-2026). Географія міста Києва є у `HH7`, але дозвіл на подальше публічне поширення потрібно перевіряти.
- **ЛУН:** [статистика оренди Києва](https://lun.ua/stat/rent/kyiv), [архів звітів](https://lun.ua/stat/report). Ціни оголошень ≠ фактична оренда.
- **UNHCR:** [IDP Intentions Round 4](https://microdata.unhcr.org/index.php/catalog/1274). Оновлення 2026-12-09: користувач отримав обидва CSV мікроданих; права подальшого поширення та хмарної обробки ще уточнюються. Сирі файли не в GitHub.

## 04 Інфраструктура
- **КМДА:** [дані звернень 1551](https://data.1551.gov.ua/), можуть включати адресу та інші поля; сирі записи не публікувати без аудиту.
- **DiXi Group / Energy Map:** [відкриті таблиці енергетики](https://energy-map.info/uk/). Графіки відключень ≠ фактичні перебої в кожній оселі.

## 05 Освіта і перспективи
- Опитування молоді ПРООН/Rating 2025: наявні агреговані таблиці, а не підтверджена репрезентативна доросла київська мікробаза. Перевіряти первинну методологію перед інтерпретацією.

## 06 Соціальна підтримка
- **Ipsos / IRF:** [соціальна згуртованість, Київ](https://www.irf.ua/wp-content/uploads/2025/11/doslidzhennya-soczialnoi%CC%88-zgurtovanosti.-fokus-na-ukrai%CC%88nski-gromady-v-umovah-vijny.pdf).
- **KSE Institute:** [Social Wellbeing Barometer](https://institute.kse.ua/wp-content/uploads/2026/10/barometr_suspilnogo_dobrobutu_veresen_ukr_october_2026.pdf).
- **Gradus / LSE / KSE:** сирі індивідуальні дані — **не в цьому репозиторії**, бо є обмеження на публікацію і передачу до AI.

## Ліцензії для відкритих оригінальних опитувань
- CES Refugees fifth wave: [Discuss Data, **ODC-By 1.0**](https://discuss-data.net/dataset/d8977180-dc6d-4a48-8ce2-1fa2fcd04278/).
- KIIS September 2025: [Discuss Data, **ODC-By 1.0**](https://discuss-data.net/dataset/df2ad845-92b1-48c0-89a5-9cb19c150b19/).
- Info Sapiens IDPs Omnibus 2022–2026: [Discuss Data, **ODbL**](https://discuss-data.net/dataset/489f91e0-496d-4318-bd12-9aaa803e4c6e/); для адаптованих баз застосовують умову share-alike.

Наявність мікроданих не доводить, що в них є коректна київська підвибірка або одночасно виміряно обидві потрібні характеристики. Файли перевіряються за кодбуками перед аналізом.

- **MOBILISE 856667 (окремо від 856910):** [UK Data Service](https://reshare.ukdataservice.ac.uk/856667/), дві хвилі онлайн-опитування 2019–2022; ZIP отримано. Safeguarded data, UK Data Service End User Licence. Не викладати сирі файли в GitHub; погодити хмарну AI-обробку. Відкрита документація доступна на сторінці каталогу.

## 1551 — отримані архіви 2022–2026
- П'ять річних ZIP з порталу 1551 отримано 2026-12-09, повний потоковий аудит проведено. 2026 до 8 грудня. [Агреговані результати і SHA-256 оригіналів](analysis/infrastructure/1551/README.md). Сирі адресні записи не опубліковано; резервна копія поза чатом не підтверджена.
