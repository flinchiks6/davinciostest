<p align="center">
  <img src="assets/davinci-ut-logo.png" width="180" height="180" alt="Логотип Davinci Ubuntu Touch">
</p>

# Ubuntu Touch для Xiaomi Mi 9T / Redmi K20

<p align="center">
  <strong>davinci</strong> · Ubuntu Touch 24.04-2.x · Halium 11 · Android 11 vendor
</p>

<p align="center">
  <a href="https://github.com/flinchiks6/davinciostest/actions/workflows/ubports.yml">
    <img src="https://github.com/flinchiks6/davinciostest/actions/workflows/ubports.yml/badge.svg" alt="CI status">
  </a>
</p>

> **Экспериментальный порт.** Образы собираются и проверяются в GitHub Actions,
> но ещё не прошиты и не протестированы на телефоне. Не используйте устройство
> как основной телефон до аппаратной проверки.

## О проекте

Этот репозиторий собирает Ubuntu Touch для Xiaomi Mi 9T / Redmi K20
(Android codename `davinci`) по маршруту **UBports + Halium 11**.

- Ubuntu Touch `24.04-2.x`, архитектура `arm64`;
- Halium 11 / API 30 и совместимый Android 11 vendor;
- pinned scaffold [`intycat/ut-davinci`](https://github.com/intycat/ut-davinci/tree/849f3f9d8b3afa64ab2aece128cfa401a4c28066);
- отдельные образы `boot.img`, `dtbo.img`, `vbmeta.img` и `system.img`;
- автоматическая проверка headers и layout после сборки.

## Статус и артефакты

Последняя проверенная полная сборка:
[`51875886932`](https://github.com/flinchiks6/davinciostest/actions/runs/51875886932)
— сборка и `Verify image headers and layout` завершились успешно.

| Артефакт Actions | Файлы | Назначение |
| --- | --- | --- |
| `ut-davinci-boot` | `boot.img`, `dtbo.img`, `vbmeta.img` | Загрузка и настройки AVB |
| `ut-davinci-system` | `system.img` | Система Ubuntu Touch |
| `ut-davinci-failure-log` | логи сборки | Диагностика неудачной сборки |

Артефакты хранятся в Actions 14 дней. Скачайте их со страницы
[последнего успешного run](https://github.com/flinchiks6/davinciostest/actions/runs/51875886932)
и распакуйте оба ZIP-архива в одну папку.

## Перед установкой

**Сделайте резервную копию данных.** Разблокировка bootloader и очистка
`userdata` могут безвозвратно удалить файлы и приложения.

Для этого маршрута важны три проверки:

1. Точная модель и регион телефона; не используйте образ для другого устройства.
2. Совместимый **Android 11 vendor**. В инвентаризации рассматривается Global
   MIUI `V12.1.4.0.RFJMIXM`, но точная комбинация ROM/vendor и ARB на вашем
   телефоне ещё не подтверждена. Не смешивайте China, Global и Android 16
   vendor-файлы.
3. Индекс anti-rollback до любого downgrade. Не полагайтесь на утверждение,
   что у `davinci` его нет.

Не выполняйте `fastboot -w`, не форматируйте разделы и не прошивайте старый
recovery-образ без отдельной проверки инструкции.

## Установка через fastboot

### 1. Подготовьте компьютер

Установите Android Platform Tools и проверьте доступ к телефону:

```bash
fastboot --version
fastboot devices
```

Если устройство не отображается, установите драйверы, включите режим fastboot
и проверьте USB-кабель. Bootloader должен быть разблокирован:

```bash
fastboot getvar unlocked
```

### 2. Скачайте образы

Скачайте `ut-davinci-boot` и `ut-davinci-system` со страницы Actions выше.
После распаковки в текущей папке должны быть:

```text
boot.img
dtbo.img
vbmeta.img
system.img
```

### 3. Прошивка образов

Сначала `vbmeta`, затем `boot` и `system`:

```bash
fastboot flash vbmeta vbmeta.img
fastboot flash boot boot.img
fastboot flash system system.img
```

> `vbmeta.img` собран с отключённой проверкой AVB (`--flags 3`).
> Его прошивка меняет настройки безопасности загрузчика: используйте его
> только если вы понимаете последствия и уже сделали резервную копию.

`dtbo.img` можно прошить, если вы хотите использовать собранный overlay.
Иначе оставьте стоковый `dtbo`:

```bash
fastboot flash dtbo dtbo.img
```

### 4. Решение по `userdata`

Scaffold предполагает чистый `userdata` для первой загрузки. Если вы
переходите с Droidian/LVM, очистка удалит существующую систему и данные.
Выполняйте эту команду **только после резервного копирования и осознанного
выбора чистой установки**:

```bash
fastboot erase userdata
```

Если вы хотите сохранить данные, не выполняйте её; возможная несовместимость
с существующим `userdata` должна быть проверена отдельно.

### 5. Перезагрузка

```bash
fastboot reboot
```

Первая загрузка может занять больше времени. После неё проверьте базовые
функции по одному: сенсорный ввод, USB, Wi-Fi, звук, камеру и радио.
Bluetooth в исходном scaffold пока не включён.

## Сборка своими руками

Рекомендуемый путь — GitHub Actions: откройте
[workflow `ubports.yml`](.github/workflows/ubports.yml), запустите
**UBports Android 11 (davinci)** с `full = true` и скачайте готовые артефакты.
Workflow сам получает pinned scaffold и build-tools, собирает kernel/boot/DTBO,
создаёт `system.img` и запускает проверку образов.

Для локальной сборки нужны Ubuntu 22.04, зависимости из workflow, достаточно
места на диске и возможность работать с loop devices через `sudo`.
Hosted runner не имеет USB-доступа к телефону: flashing всегда выполняется
локально на вашем компьютере.

## Источники и документация

- [Pinned Ubuntu Touch scaffold](https://github.com/intycat/ut-davinci/tree/849f3f9d8b3afa64ab2aece128cfa401a4c28066)
- [Инвентаризация исходников и vendor](DAVINCI-SOURCE-INVENTORY.md)
- [Workflow сборки](.github/workflows/ubports.yml)
- [Документация UBports по standalone kernel](https://docs.ubports.com/en/latest/porting/build_and_boot/standalone_kernel_install.html)

> Проверка образов в CI не заменяет тест на устройстве. Порт остаётся
> экспериментальным, пока не подтверждены загрузка и основные функции телефона.
