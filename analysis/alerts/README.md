# Відтворюване дослідження повітряних тривог Києва (2022–2026)

**Першоджерело** — [КМДА](https://data.kyivcity.gov.ua/dataset/statystyka-povitrianykh-tryvoh-u-misti-kyievi); оригінальний JSON у `data/open/kyiv_city/air_alerts_2022-2026.json`.

- `scripts/analyze_kyiv_alerts.py` — оригінальний Python-скрипт (стандартна бібліотека).
- `../../data/open/kyiv_city/alerts_monthly_2022_2026.csv` — місячні спостереження.
- `../../data/open/kyiv_city/alerts_daily_2022_2026.csv` — добовий ряд.
- `../../data/open/kyiv_city/alerts_annual_2022_2026.csv` — річні агрегати.
- `../../data/open/kyiv_city/alerts_events_clean.csv` — записи подій.
- `../../data/open/kyiv_city/alerts_quality_audit.csv`, `alerts_provenance.json` — аудит і походження.
- `Kyiv_air_alerts_analysis_2022-2026.xlsx` — огляд цих показників.
- `README_original_checkpoint.md` — повний опис одиниць і обмежень з оригінального пакета.

**Перевірити командою:**
```bash
python analysis/alerts/scripts/analyze_kyiv_alerts.py --input data/open/kyiv_city/air_alerts_2022-2026.json --out /tmp/kyiv_alerts_results/
```

Дані про оголошення тривоги не дорівнюють ударам або особистому сприйняттю небезпеки. Початковий і кінцевий роки охоплено неповністю. Результати симуляції з цими даними — сценарії, а не прогнози.
