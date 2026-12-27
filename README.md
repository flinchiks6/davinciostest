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

## Hardware-fix patch (experimental)

CI применяет [`patches/davinci-hardware-fixes.patch`](patches/davinci-hardware-fixes.patch)
к pinned scaffold `849f3f9d8b3afa64ab2aece128cfa401a4c28066`. Патч **не содержит
MIUI vendor blobs и не заменяет раздел `/vendor`**. Для него нужен совместимый
установленный Global MIUI Android 11 vendor; рассмотрена версия
`V12.1.4.0.RFJMIXM` (dump commit `bd5ec1b1d80663fca0a0233f4f55173193d938f5`).
Не смешивайте China, Global и Android 16 vendor-файлы.

Патч сохраняет рабочую конфигурацию экрана
`service vndservicemanager /vendor/bin/vndservicemanager /dev/vndbinder` с
`setenv LD_PRELOAD libselinux_stubs.so` и добавляет:

- полную копию Global `init.davinci.rc`: права `drv8846_dev` и `akm09970`, а
  `vendor.motor` отключён во время раннего `class_start hal` и запускается по
  `sys.boot_completed=1`;
- сгенерированные host udev-правила для `/dev/wlan`, `drv8846_dev` и `akm09970`;
- `device-hacks` с ограниченными ожиданиями property service,
  `vendor.wifi_hal_legacy` и `/dev/wlan`, после чего записывает `ON` в
  `/dev/wlan`.

Сопоставление overlay проверено по helper UBports `mount-halium-overlay` для
`24.04-2.x`: при `deviceinfo_use_overlaystore=true` файлы из
`overlay/system/` попадают в `/opt/halium-overlay/`, а путь
`android/vendor/...` соответствует `/android/vendor/...` до запуска LXC.
Широкий `.halium-overlay-dir` для `/usr/libexec` не нужен: stock-файл
`device-hacks` уже существует, поэтому bind-mount заменяет только его.

Это экспериментальные изменения, а не подтверждённое исправление. CI проверяет
их структуру и пути в device tarball и финальном rootfs; загрузка, Wi‑Fi и
pop-up camera ещё не проверены на телефоне.

## Waydroid kernel support (experimental)

CI также применяет [`patches/davinci-waydroid-kernel.patch`](patches/davinci-waydroid-kernel.patch)
к `kernel-fragments/halium.config` pinned scaffold. Hardware-fix overlay и его
display/motor/camera/Wi-Fi настройки не изменяются.

Kernel fragment добавляет отдельные статические Binder nodes
`anbox-binder`, `anbox-hwbinder` и `anbox-vndbinder`, сохраняя обычные
`binder`, `hwbinder` и `vndbinder` для Halium. В этом 4.14 `binder.c` статические
nodes создаются только при отключённом BinderFS, поэтому fragment явно задаёт
`CONFIG_ANDROID_BINDERFS` как disabled; это также согласуется с davinci
Droidian Halium configuration. Для HWC включаются `SYNC_FILE` и `SW_SYNC`
(символа `SW_SYNC_USER` в этом kernel нет). Сетевой fragment включает bridge,
cgroup classid и netfilter options, необходимые для LXC/IPv4 пути Waydroid;
IPv6 NAT не включается без отдельной настройки.

Workflow проверяет fragment до сборки и фактический merged `.config` после
сборки kernel, а не только текст patch. Это structural checks: они не
устанавливают Waydroid, не скачивают Android image и не доказывают запуск
контейнера. Для device test нужны совместимые Android 11 vendor/system files,
затем отдельно `waydroid init` и проверка Binder nodes, sync device и сети.

## Статус и артефакты

Новейшая experimental full-сборка с Waydroid kernel support:
[`52031832928`](https://github.com/flinchiks6/davinciostest/actions/runs/52031832928)
— успешно на commit `a49acfe` за `22m37s`. Прошли применение обоих patch,
проверки source и фактического merged kernel config, сборка kernel/boot/DTBO,
device tarball и финального raw rootfs, AVB/header/layout проверки и сборка
`system.img`. Display-конфигурация с vendor `vndservicemanager` и
`LD_PRELOAD libselinux_stubs.so` сохранена. Это структурные проверки в CI, а
не подтверждение загрузки, экрана, pop-up camera или запуска Waydroid на
телефоне.

| Артефакт Actions | ID / размер ZIP | Файлы |
| --- | --- | --- |
| `ut-davinci-boot` | `17944444161` / `20 751 132` байта | `boot.img`, `dtbo.img`, `vbmeta.img` |
| `ut-davinci-system` | `17945646396` / `1 180 213 057` байта | `system.img` |

Предыдущая full-сборка без Waydroid patch — run
[`52025555724`](https://github.com/flinchiks6/davinciostest/actions/runs/52025555724)
на commit `e0c96de`; её артефакты не включают новые kernel/Waydroid изменения.
Предыдущий boot-only run [`51951644651`](https://github.com/flinchiks6/davinciostest/actions/runs/51951644651)
также прошёл проверки, но там был `full=false` и `system.img` не собирался.

> **Важно:** run [`51875886932`](https://github.com/flinchiks6/davinciostest/actions/runs/51875886932)
> и его артефакты собраны **до** исправления boot geometry. Не используйте старый
> `boot.img` как исправленный образ: в нём может отсутствовать AVB footer,
> ожидаемый Android 11 davinci device trees.

Артефакты хранятся в Actions 14 дней. Для полного набора скачайте оба ZIP
из run `52031832928` на странице [Actions](https://github.com/flinchiks6/davinciostest/actions/workflows/ubports.yml).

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

Скачайте оба артефакта из full run `52031832928` и распакуйте их в одну папку.
Должны быть:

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
Workflow сам получает pinned scaffold и build-tools, применяет hardware-fix
и Waydroid kernel patch, собирает kernel/boot/DTBO, создаёт `system.img` и
запускает проверки исходных overlay, merged kernel config, device tarball,
raw rootfs и образов. Старые артефакты выше собраны до этих изменений и не
dоказывают работоспособность новых Wi‑Fi/camera/Waydroid настроек.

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
