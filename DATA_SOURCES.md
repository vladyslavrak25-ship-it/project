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

## 01 Безпека — додатковий пошук завантажуваних даних, 2026-12-09
- **LIWS / КМІС / KSE:** https://zenodo.org/records/16050391 ; https://discuss-data.net/dataset/862a404c-f4b8-488d-aaa7-18b11141fa54/ ; https://github.com/kse-ua/LIWS . Відкритий каталог 11 файлів, 7.8 МБ, SAV/XLSX обох хвиль, 1531 до вторгнення, 595 повторно опитаних 2022. Перевірено GitHub-дерево (LIWS_wave_1.sav, LIWS_wave_2.sav) та кодбук https://docs.google.com/spreadsheets/d/1dULkFQ2NQG9-8yLbCk4ubOucfAasxY1I/edit . chngplr — фактична зміна місця проживання; mvuaab1 — внутрішня/зовнішня; region — регіон W1; expdi, exple, expdmh, expsfm, expldh, expinj, dwarlst — воєнний досвід W2; aesfdrk — безпека ходіння в темряві W1, не поточна загроза обстрілів. Немає підтвердженого майбутнього міграційного наміру, не встановлено n Києва. Оригінали в наш репозиторій ще не завантажені.
- **ДІФ/ЦПС ВПО і місцеві 2022:** https://discuss-data.net/dataset/d265885d-ce7b-4683-9cae-7a11f93ae283/ . Два SAV і XLSX, анкети; Київ 200 ВПО + 100 місцевих, питання про переміщення, контакти, емоційний стан; майбутній намір ще перевірити. Каталог відкритий, оригінали не отримано.
- **UNHCR returnees R1/R2:** https://microdata.worldbank.org/catalog/8083/data-dictionary/hh та https://microdata.unhcr.org/index.php/catalog/1278 . R1: q62 відчуття безпеки, q70 план переїхати за 12 місяців, q73c1 причина безпека; q69_1–q69_10 оцінка умов відносно очікувань. R2 q73c1 перевірено у https://microdata.worldbank.org/catalog/8084/variable/hh/hh_V118?name=q73c1 . Обмежена популяція поверненців, ліцензований доступ, файли не отримано.
- **UNHCR IDP R3:** https://microdata.unhcr.org/index.php/catalog/1273 ; близько 4800 домогосподарств, ліцензований доступ. R4 вже отримано.
- **ЦЕС хвилі 1–4:** https://zenodo.org/records/15104761 . Три ZIP масивів (дві мовні версії хвиль 1–3 і wave4), відкритий каталог; біженці за кордоном, не нинішні кияни. Info Sapiens 901849.sav https://zenodo.org/records/19221249 має той самий MD5 4c7723be355874cb0b257d63b50d9fcb, що CES wave5 SAV, не незалежний масив.
- **OneUA / Kosyakova et al. (2025):** https://academic.oup.com/jpr/article/62/6/2088/8435448 ; реплікаційний код і додаток https://osf.io/7fd9g/ ; дані https://osf.io/tmgcd/ . Стаття підтверджує код, не відкриті мікродані; OSF не відкрився. 24000 жінок, фактичні переміщення 2022, не поточні наміри.
- **Городніченко та ін., 2026:** https://www.nber.org/papers/w35072 — премія до зарплати для гіпотетичного переїзду на роботу до Києва/Харкова, опитування 2024; відкритий сирий масив не знайдено. Не переносити на намір виїхати з Києва.
- **WAPOR GRIT / Інститут соціології НАНУ:** https://isnasu.org.ua/en/research-results/stavlennia-do-yavyshcha-migracii/ ; 1007 дорослих, грудень 2025; https://wapor.org/publications/global-report-on-important-topics-grit-report/2025-migration/ . Публічне завантаження української мікробази не підтверджено.
- **ДІФ / КМІС Freedom, Security, Prosperity:** https://zenodo.org/records/15177912 — відкриті SAV/XLSX, 2580 дорослих, грудень 2024–січень 2025; ціннісні пріоритети, не підтверджено міграційний намір, низький пріоритет.
Пошук по Zenodo, Discuss Data, UNHCR/World Bank, OSF, наукових статтях та GitHub. Нові сирі масиви не завантажені, ліцензії на перепублікацію не підтверджувалися; запити не надіслані. Не стверджувати готову вагу безпеки.

## Безпека — отримані архіви та перевірка структури, 2026-12-09
- 1.zip (12271678 B): LIWS обидва SAV/XLSX, кодбук, анкети; один файл DiscussData-liws-v1.0-description.pdf є 71-байтною JSON помилкою сервера, а не PDF. Excel: W1 1531 × 413, W2 595 × 125; idnmbr унікальний в обох, 595 збігів. Kyiv city W1 n=105 (102 віком 18–120 за agea); повторно опитано n=40 дорослих за базовою географією. Це не поточна міська вибірка. Не оцінювати стійку багатофакторну міську модель на 40 респондентах.
- 2.zip (118381625 B): ДІФ ВПО/місцеві 2022, Excel 600×116 та 301×52 (301 запис у файлі, методологічну різницю з заявленими 300 уточнити); Freedom/Security/Prosperity 2580×19; ЦЕС хвилі 1–4 SAV та документація у вкладених ZIP; звіт FBA дубль; два пакети zfkyc з однаковим переліком файлів. UNHCR R1/R2 returnees та IDP R2/R3 — лише JSON/XML документація, мікродані не отримано.
- ВАЖЛИВЕ уточнення OneUA: 7fd9g-osfstorage-archive.zip містить analyses/data/oneUA_leave_stay_conflict.dta (368125194 B, Stata 118, заголовок 1328753 рядки, 69 змінних). Це підготовлена база для аналізу тривалості, не 1.33 млн незалежних людей; змінні _t/_t0/_d, регіон, експозиція, фінансовий стан та ін. Оригінальні анкети/OneUA microdata відсутні. README вимагає окремого доступу до вихідних даних. Перевірено заголовок DTA, не записи. Права на обробку/перепублікацію похідного масиву ще не підтверджено. Використовувати опубліковані результати та перевіряти часовий дизайн, популяцію і тип результату (фактичне переміщення 2022, не сучасні наміри).
- Усі нові оригінали є у чаті; резервна копія за межами чату не підтверджена. Сирі архіви не опубліковані. Для освітньої симуляції з емпіричними сценаріями база безпеки дозволяє перейти до аудиту й аналізу, але точна міська причинна вага не ідентифікована. Не затримувати інші категорії через очікування UNHCR; продовжити точковий запит AUK/ЦЕС і сучасних міських опитувань.
