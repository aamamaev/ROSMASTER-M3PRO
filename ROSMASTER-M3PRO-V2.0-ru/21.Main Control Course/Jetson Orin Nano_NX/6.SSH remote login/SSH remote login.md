# Удалённый вход по SSH

Удалённый вход по SSH

- 1. Программа MobaXterm
- 2. Установка MobaXterm
  - 2.1. Скачивание MobaXterm
  - 2.2. Установка MobaXterm
- 3. Использование MobaXterm
- 4. MobaXterm: удалённый доступ по SSH

## 1. Программа MobaXterm

MobaXterm — это мощный инструмент удалённого доступа, объединяющий SSH, VNC, FTP и другие удалённые инструменты.

## 2. Установка MobaXterm

Официальный сайт: https://mobaxterm.mobatek.net/

![рисунок](assets/img_58ad9760f1aee51f.png)

## 2.1. Скачивание MobaXterm

Выберите бесплатную версию для скачивания:

Выберите версию установки для скачивания:

![рисунок](assets/img_5f7a7e68ad323f41.png)

## 2.2. Установка MobaXterm

Распакуйте архив, скачанный с официального сайта, и откройте файл `MobaXterm_installer_24.4.msi` для установки:

![рисунок](assets/img_8c791710ea2b4cab.png)

Примите соглашение:

![рисунок](assets/img_210f0a38f7794ef7.png)

Выберите место установки программы: рекомендуется оставить расположение по умолчанию.

![рисунок](assets/img_a33f5972f51b6d96.png)

Обычная установка:

![рисунок](assets/img_e3da57847a084a1c.png)

![рисунок](assets/img_6051ecf432ebd3e5.png)

Установка завершена:

![рисунок](assets/img_ba5de43711919122.png)

## 3. Использование MobaXterm

Найдите значок `MobaXterm` на рабочем столе и откройте его:

![рисунок](assets/img_ba29900c96d8f8de.png)

![рисунок](assets/img_8f462040dd52f682.png)

## 4. MobaXterm: удалённый доступ по SSH

Выберите `Session` → `SSH` и укажите IP-адрес удалённого устройства и имя пользователя:

```
Данные платы Jetson по умолчанию:
Имя пользователя: jetson
Пароль: yahboom
```

Примечание: при удалённом доступе по SSH в MobaXterm в боковой панели автоматически используется удалённый вход по SFTP.

![рисунок](assets/img_d979ba4b50cf43ca.png)

![рисунок](assets/img_10a1b84e19d22b92.png)

Введите пароль пользователя: окно с вводом пароля не отображается — после ввода пароля нажмите Enter!

![рисунок](assets/img_ef4fcca8d399528a.png)

Сохранение пароля: рекомендуется не сохранять.

![рисунок](assets/img_e93af3f4fab645c9.png)

Удалённый доступ по SSH завершён:

![рисунок](assets/img_9bdee69f60a21d62.png)

На скриншоте: окно MobaXterm с открытой сессией SSH к 192.168.2.199 (пользователь jetson): запрос пароля `jetson@192.168.2.199's password:`, баннер MobaXterm Personal Edition v24.4 (SSH client, X server and network tools), параметры сессии Direct SSH, SSH compression, SSH-browser, X11-forwarding (все отмечены ✓), приветствие «Welcome to Ubuntu 22.04.5 LTS (GNU/Linux 5.15.148-tegra aarch64)», строка «Last login: Sat Jan 11 16:20:14 2025 from 192.168.2.87» и приглашение командной строки `jetson@yahboom:~$`; слева — дерево файлов /home/jetson/.
