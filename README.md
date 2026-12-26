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
> но такой CI-проверки недостаточно для доказательства загрузки. Я не выполнял
> прошивку или аппаратные тесты; не используйте устройство как основной телефон
> до проверок на нём.

## О проекте

Этот репозиторий собирает Ubuntu Touch для Xiaomi Mi 9T / Redmi K20
(Android codename `davinci`) по маршруту **UBports + Halium 11**.

- Ubuntu Touch `24.04-2.x`, архитектура `arm64`;
- Halium 11 / API 30 и совместимый Android 11 vendor;
- pinned scaffold [`intycat/ut-davinci`](https://github.com/intycat/ut-davinci/tree/849f3f9d8b3afa64ab2aece128cfa401a4c28066);
- отдельные образы `boot.img`, `dtbo.img`, `vbmeta.img` и `system.img`;
- автоматическая проверка headers и layout после сборки.

## Статус и артефакты

Текущая boot-only сборка:
[`51951644651`](https://github.com/flinchiks6/davinciostest/actions/runs/51951644651)
— успешно. Шаг `Verify davinci boot partition geometry` включил
`avbtool verify_image` и Python structural check; общий `Verify image headers
and layout` также завершился с `success`. Это не подтверждает загрузку на
телефоне.

Артефакт `ut-davinci-boot` (ID `17914317981`, ZIP `20 737 507` байт) содержит
`boot.img`, `dtbo.img` и `vbmeta.img`. В этом run был `full=false`, поэтому
`system.img` не собирался.

| Артефакт Actions | Файлы | Назначение |
| --- | --- | --- |
| `ut-davinci-boot` | `boot.img`, `dtbo.img`, `vbmeta.img` | Текущая boot-only сборка |
| `ut-davinci-system` | `system.img` | Только предыдущая full-сборка; нужен новый full run |
| `ut-davinci-failure-log` | логи сборки | Диагностика неудачной сборки |

> **Важно:** run [`51875886932`](https://github.com/flinchiks6/davinciostest/actions/runs/51875886932)
> и его артефакты собраны **до** исправления boot geometry. Не используйте старый
> `boot.img` как исправленный образ: в нём может отсутствовать AVB footer,
> ожидаемый Android 11 davinci device trees. Для полного `system.img` нужен новый
> run с `full=true`.

Артефакты хранятся в Actions 14 дней. Откройте
[Actions](https://github.com/flinchiks6/davinciostest/actions/workflows/ubports.yml)
и скачайте `ut-davinci-boot` из run `51951644651`.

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

Скачайте `ut-davinci-boot` из текущего boot-only run. `ut-davinci-system`
нужно взять из отдельного full run с `full=true`; в boot-only артефакте его нет.
После распаковки boot-only артефакта будут `boot.img`, `dtbo.img`, `vbmeta.img`;
для full-набора дополнительно потребуется `system.img`:

```text
boot.img
dtbo.img
vbmeta.img
system.img
```

### 3. Обязательная проверка перед прошивкой

**Не выполняйте `flash`, `erase`, `format` или `fastboot -w` только по
симптомам загрузки.** Для выбранного маршрута Global MIUI Android 11 сначала
получите read-only вывод fastboot:

```bash
fastboot getvar all
fastboot getvar partition-size:boot
fastboot getvar partition-size:super
fastboot getvar partition-size:vendor
fastboot getvar partition-size:system
```

Если доступен ADB или recovery, дополнительно проверьте:

```bash
adb shell getprop ro.boot.dynamic_partitions
adb shell getprop ro.boot.super_partition
adb shell getprop ro.vendor.build.version.sdk
adb shell getprop ro.vndk.version
adb shell mount | grep -E ' /system | /vendor '
```

Сравните `partition-size:boot` с `134217728` байтами (128 MiB). Если fastboot
сообщает другой размер или переменная отсутствует, не используйте этот образ:
нужно сначала проверить точную ROM/layout и пересобрать геометрию.

Для Halium 11 нужен совместимый Android 11 vendor (обычно API 30). Если
`ro.boot.dynamic_partitions=true`, `androidboot.super_partition=system`,
`/system` или `/vendor` являются `dm-*`, либо fastboot не видит обычный
physical `system`, **не используйте прямой `fastboot flash system system.img`**:
это может быть dynamic-partitions layout, требующим fastbootd и отдельной
инструкции. Пока layout не подтверждён, репозиторий не даёт универсальную
flash-последовательность.

> `vbmeta.img` собран с отключёнными верификацией AVB и hashtree (`--flags 3`).
> Его прошивка меняет настройки безопасности загрузчика; не выполняйте её до
> резервного копирования и проверки preflight выше. Это не доказывает
> совместимость с вашим layout. `dtbo.img` тоже нужно сопоставить с вашим
> вариантом устройства, прежде чем заменять стоковый overlay.

### 4. Локальная проверка образа

После скачивания `boot.img` можно проверить его структуру без подключения
телефона:

```bash
python3 scripts/verify-davinci-boot.py boot.img
```

Проверка требует размер boot partition 128 MiB и наличие AVB hash footer —
геометрию, указанную в Android 11 davinci device trees. В CI дополнительно
выполняется `avbtool verify_image`, проверяющий embedded VBMeta и hash
descriptor. Локальный Python-checker не выполняет криптографическую проверку.
`verify_image` проверяет внутренний hash, но не доказывает доверие OEM-подписи
и не заменяет аппаратный тест. Ни одна из проверок не доказывает совместимость
`system`, `vendor` или `userdata`.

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
