# KIIS — Self-Assessed Household Financial Situation, 1994–2025

[Оригінальний запис](https://zenodo.org/records/23232488) · КМІС · ліцензія **ODC-By 1.0**. Це повторні опитування, **не панель** однакових респондентів. Подальше поширення вимагає атрибуції та збереження ліцензійних повідомлень.

CSV `Data_KIIS_Finsit_1994-2025.csv`: 29 751 854 байтів, SHA-256 `917bf67d9c45381ec7fbb417e29198bb17ccaf44506b455041eafa7178cfb61d`. Стиснений gzip (3 666 045 байтів; SHA-256 `0ee9d7087b04b7571886bf6a58d250355f3a294a7131bcd432f9d04218c6ca86`) для передавання розділено на **три послідовні частини** у папці `parts/`. Це лише один набір, не три незалежні джерела.

### Відновлення без зміни вмісту

```bash
cat parts/KIIS_Financial_Situation_1994-2025.csv.gz.part0{1,2,3} > KIIS_Financial_Situation_1994-2025.csv.gz
gzip -dk KIIS_Financial_Situation_1994-2025.csv.gz
sha256sum KIIS_Financial_Situation_1994-2025.csv
```

Контрольна сума відновленого CSV має бути `917bf67d9c45381ec7fbb417e29198bb17ccaf44506b455041eafa7178cfb61d`. Є окремий оригінальний XLSX-кодбук. У цьому наборі не підтверджене вимірювання міграційних намірів тих самих респондентів.
