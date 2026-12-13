# Воспроизведение аудио и видео

Воспроизведение аудио и видео

- Графический интерфейс
- Командная строка
- Воспроизведение видео
- Воспроизведение звука

Простейший способ воспроизвести аудио и видео на Raspberry Pi — использовать предустановленное приложение VLC; программа VLC использует аппаратное ускорение и может воспроизводить многие популярные форматы аудио- и видеофайлов.

## Графический интерфейс

Выберите нужный файл, щёлкните по нему правой кнопкой мыши и выберите «VLC Media Player».

![рисунок](assets/img_0ef1c72d6efde52a.png)

## Командная строка

Примечание: чтобы воспроизвести аудио или видео из командной строки, необходимо перейти в каталог, в котором находится файл.

## Воспроизведение видео

```
vlc <video_name>
```

Пример: воспроизвести файл Test.mp4

```
vlc Test.mp4
```

```
vlc --play-and-exit <video_name>
```

Пример: после воспроизведения файла Test.mp4 выйти из приложения

```
vlc --play-and-exit Test.mp4
```

```
vlc --play-and-exit --fullscreen <video_name>
```

Пример: воспроизвести файл Test.mp4 во весь экран и выйти из приложения после воспроизведения

```
vlc --play-and-exit --fullscreen Test.mp4
```

```
cvlc --play-and-exit <video_name>
```

Пример: воспроизвести файл Test.mp4 без отображения графического интерфейса VLC

```
cvlc --play-and-exit Test.mp4
```

```
cvlc --play-and-exit --drm-vout-display <video_name>
```

Замените `<video_name>` на нужное значение. Пример: вывод видео через HDMI1

```
cvlc --play-and-exit --drm-vout-display HDMI-A-1 Test.mp4
```

Получить список всех устройств DRM на Raspberry Pi: `kmsprint | grep Connector`

| Устройство DRM | Описание |
| --- | --- |
| Разъём HDMI-A-1 | Вывод HDMI на Raspberry Pi Zero или Raspberry Pi Model 1, 2 или 3; **или** вывод HDMI400 на Raspberry Pi 0 или 4 |
| Разъём HDMI-A-2 | Вывод HDMI400 на Raspberry Pi 1 или 4 |
| DSI-1 type | Сенсорный дисплей Raspberry Pi |

## Воспроизведение звука

Raspberry Pi 5 работает нормально только при подключённом аудиоустройстве.

Единственное отличие команды воспроизведения звука от команды воспроизведения видео — имя файла: воспроизвести файл Test.mp3

```
cvlc --play-and-exit Test.mp3
```

```
cvlc --play-and-exit -A alsa --alsa-audio-device <video_name>
```

Замените `<video_name>` на нужное значение. Пример: вывод звука через HDMI

```
cvlc --play-and-exit -A alsa --alsa-audio-device vc4hdmi0 Test.mp3
```

Получить аудиоустройство ALSA на Raspberry Pi: `aplay -L | grep sysdefault`

| Устройство ALSA | Описание |
| --- | --- |
| Системное по умолчанию: CARD=vc4hdmi0 | Вывод HDMI400 на Raspberry Pi 0 или 4 |
| Системное по умолчанию: CARD=vc4hdmi1 | Вывод HDMI400 на Raspberry Pi 1 или 4 |
