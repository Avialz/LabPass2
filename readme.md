# Лабораторная работа 2. OpenDocument Format 1.2

Азанова Алёна, Б23-502

Тема: вариант ODF 1.2 с SHA-256 и AES (режим Hashcat 18400)

## Файлы

- gen.py — генерация учебной записи ODF.
- check.py — проверка паролей из списка.
- passwords.txt — 500 учебных паролей от LabODF0000 до LabODF0499.
- test_found.hash — тест, пароль LabODF0499 (последний в списке).
- test_absent.hash — тест, пароль LabODF_outside (его нет  в списке).
- measurements.csv — результаты 3 повторов каждого теста.
- logs/ — исходные выводы Python и Hashcat, найденные пароли.
- hardware.txt — вывод hashcat -I; warmup_hashcat.txt — вывод первого запуска.

Генератор формирует строку для режима 18400, а не полноценный файл .odt.
Моделируем первые 1024 байта зашифрованного сжатого компонента.
Для каждого запуска генерируются новые соль и IV (вектор инициализации).

## Установка

Нужны Python 3.11+ и библиотека cryptography:

```bash
python3 -m pip install cryptography
```

Hashcat устанавливается отдельно. Официальный сайт: https://hashcat.net/hashcat/
Для CPU нужен рабочий OpenCL (например PoCL), для GPU — драйвер производителя.
Проверить устройство можно командой:

```bash
hashcat -I
```

## Генерация данных

```bash
python3 gen.py -p LabODF0499 > test_found.hash
python3 gen.py -p LabODF_outside > test_absent.hash
```

-p — пароль. -i — число итераций PBKDF2 (по умолчанию выставила 10000).
Формат содержит параметры, checksum и зашифрованный префикс. Программа
не записывает пароль в выходной файл.

## Проверка Python

```bash
python3 check.py test_found.hash passwords.txt
python3 check.py test_absent.hash passwords.txt
```

Проверяются только строки файла passwords.txt.
В первом случае будет найден LabODF0499 на 500-й проверке, во втором
совпадений нет. Время в выводе check.py относится к циклу проверки.

## Проверка Hashcat

```bash
hashcat -m 18400 -a 0 -D 1 --potfile-disable --restore-disable test_found.hash passwords.txt
hashcat -m 18400 -a 0 -D 1 --potfile-disable --restore-disable test_absent.hash passwords.txt
```

-m 18400 — ODF 1.2 (SHA-256, AES); -a 0 — список паролей;
-D 1 — CPU OpenCL. Potfile отключён, чтобы каждый запуск выполнял
проверку заново. Для положительного теста Status: Cracked,
для отрицательного — Exhausted (код завершения 1).

## Замер времени

На Linux я запускала команды через `time`:

```bash
time python3 check.py test_found.hash passwords.txt
time hashcat -m 18400 -a 0 -D 1 --potfile-disable --restore-disable test_found.hash passwords.txt
```

Сравниваем полное время выполнения (real), включая запуск процесса.
Сначала запускаем Hashcat для прогрева OpenCL, затем повторяем оба
теста три раза. В measurements.csv указаны фактические замеры
полного времени с помощью time.perf_counter() вокруг subprocess.run().
Сводка (медиана):

| Тест | Python, с | Hashcat, с | Результат |
| --- | ---: | ---: | --- |
| Есть пароль | 1.571 | 2.658 | LabODF0499 |
| Нет пароля | 1.553 | 2.690 | Не найден |

Среда: Linux x86_64, Intel Xeon Platinum 8573C, Python 3.12.16,
cryptography 50.0.0, Hashcat 6.2.6, PoCL 6.0 CPU (1 compute unit).
Из-за отсутствия sysfs в учебной виртуальной среде PoCL использовал
HWLOC_SYNTHETIC с описанием доступной топологии и ограничением памяти
4 ГиБ. Это особенность среды замера; на обычном компьютере не требуется.
Первый прогрев занял около 35 с и не вошёл в таблицу.

На маленьком списке Python завершался быстрее по полному времени,
поскольку Hashcat тратит время на инициализацию. Скорость ядра Hashcat
в примерах логов составляла 2596 и 2560 H/s. Это другая метрика,
не включающая полное время процесса. На другом оборудовании результаты
могут отличаться.
