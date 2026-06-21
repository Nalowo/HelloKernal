# HelloKernel

> Базовый модуль ядра Linux: каркас модуля и интерфейс параметров через sysfs с собственными обработчиками set/get.

Вводный модуль ядра, на котором отрабатываются основы: скелет загружаемого модуля и работа с параметрами через кастомные `kernel_param_ops`. Модуль хранит строку фиксированной длины; через параметры можно выбрать позицию (`INDEX`) и записать в неё символ (`CHVALUE`), а текущее содержимое строки доступно только на чтение (`STR`).

## Что демонстрирует

- **Каркас модуля ядра:** `module_init` / `module_exit`, `__init` / `__exit`, макросы `MODULE_LICENSE` / `MODULE_AUTHOR` / `MODULE_DESCRIPTION` / `MODULE_VERSION`.
- **Параметры с логикой:** `module_param_cb` с собственными `kernel_param_ops` (set / get) вместо простого `module_param` — параметр выполняет код при записи/чтении.
- **Валидация ввода:** `kstrtoint`, проверка диапазонов индекса и кода символа, возврат корректных кодов ошибок.
- **Права доступа sysfs:** разные режимы на параметры (`0664` / `0644` / `0444`) — чтение/запись против read-only.
- **Логирование:** `pr_fmt` с префиксом модуля, `pr_info` / `pr_err`.

## Сборка

```bash
make            # сборка -> hello.ko
make clean
```

## Проверка

```bash
sudo insmod hello.ko

# выбрать позицию и записать символ
echo 0  > /sys/module/hello/parameters/INDEX
echo 65 > /sys/module/hello/parameters/CHVALUE     # код 'A'

# прочитать состояние
cat /sys/module/hello/parameters/INDEX
cat /sys/module/hello/parameters/STR               # строка с подставленным символом

sudo rmmod hello
dmesg | tail                                       # init / exit
```
