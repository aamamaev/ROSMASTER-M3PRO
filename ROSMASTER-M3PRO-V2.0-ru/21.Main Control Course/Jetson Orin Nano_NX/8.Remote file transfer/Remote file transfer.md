# Удалённая передача файлов

Удалённая передача файлов

- 1. Программа MobaXterm
- 2. Установка MobaXterm
  - 2.1. Скачивание MobaXterm
  - 2.2. Установка MobaXterm
- 3. Использование MobaXterm
- 4. MobaXterm: удалённый доступ по SFTP

## 1. Программа MobaXterm

MobaXterm — мощный инструмент удалённого доступа, объединяющий SSH, VNC, FTP и другие удалённые инструменты.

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

## 4. MobaXterm: удалённый доступ по SFTP

Выберите `Session` → `FTP` и укажите IP-адрес удалённого устройства и имя пользователя:

```
Данные платы Jetson по умолчанию:
Имя пользователя: jetson
Пароль: yahboom
```

Примечание: если MobaXterm использует удалённый доступ по SSH, в боковой панели автоматически используется удалённый вход по SFTP.

![рисунок](assets/img_e78274e9d42c9bad.png)

![рисунок](assets/img_8eb77f2f2855c489.png)

![рисунок](assets/img_77b9277019543f73.png)

На скриншоте: окно MobaXterm с сессией SFTP к 192.168.2.199 (пользователь jetson): слева дерево файлов /home/jetson/, справа список файлов каталога (JEP, Pictures, fontconfig, Templates, .ssh, Downloads, .cache, .python, mediapipe, jupyter, .config, .local, keras, jetcam, .nv, .npm, Documents, jetson-gpio, opencv, .ollama, Videos, Music) с колонками Name, Size (KB), Last modified, Owner, Group, Access, Size (Bytes). В журнале внизу: «SFTP connection started», «SSH server name: OpenSSH_8.9p1 Ubuntu-3ubuntu0.10», «SFTP session started», «Opening directory /home/jetson...», «Directory content listed».
