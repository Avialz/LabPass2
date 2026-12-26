# Лабораторная работа 2. OpenDocument Format 1.2

Азанова Алёна, Б23-502

Тема: вариант ODF 1.2 с SHA-256 и AES (режим Hashcat 18400)

## Файлы

- gen.py — генерация учебной записи ODF.
- check.py — проверка паролей из списка.
- passwords.txt — 500 учебных паролей от LabODF0000 до LabODF0499.
- hardware.txt — вывод hashcat -I.

Генератор формирует строку для режима 18400, а не полноценный файл .odt.
Моделируем первые 1024 байта зашифрованного сжатого компонента.
Для каждого запуска генерируются новые соль и IV (вектор инициализации).

## Установка

Нужны Python 3.11+ и библиотека cryptography:

```bash
python3 -m pip install cryptography
```

Hashcat устанавливается отдельно. Официальный сайт: https://hashcat.net/hashcat/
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

## Результаты измерений времени и сравнение python и Hashcat

https://docs.google.com/document/d/12djLd5dyiTT4r3gTHUoRuJW6vELLSOXvcpPpYgF-w8M/edit?usp=sharing
