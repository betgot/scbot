# Nickcheck

Минималистичный консольный чекер коротких ников для GitHub и Discord.

## Запуск

```bash
python3 nickcheck.py neon 4x4 --platform github
python3 nickcheck.py --generate 10 --length 4 --platform both
python3 nickcheck.py abc --json
```

Поддерживаются ники из 3–5 строчных латинских букв и цифр. GitHub проверяется через публичный API. Discord не раскрывает публичный API доступности имени, поэтому программа честно показывает `UNKNOWN`, а формат проверяет локально.
