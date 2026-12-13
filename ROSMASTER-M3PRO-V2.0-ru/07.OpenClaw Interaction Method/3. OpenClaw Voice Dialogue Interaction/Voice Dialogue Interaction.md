# Голосовое взаимодействие с OpenClaw

Голосовое взаимодействие с OpenClaw

- 1. Содержание курса
- Обзор курса
- Цели обучения
- 2. Включение и выключение голосовых тегов
- 3. Настройка файлов параметров голосовой модели
- 3.1 Выбор файлов конфигурации параметров
- 3.2 Настройка API-KEY голосовой модели
- 4. Запуск программы голосового узла и службы MCP
- 5. Голосовой диалог
- 6. Типичные проблемы и их решение
- 7. Вопросы и ответы по функциям
- 1. Что за скрытые файлы `.multi_brains_pre_example_en.yaml` и `.multi_brains_pre_example_zh.yaml` в каталоге `config` пакета `m3pro_bringup`?
- 2. Я не хочу, чтобы OpenClaw выводил теги голосового ответа. Как это отключить?
- 3. Как включить облачное распознавание речи вместо локального?
- 4. Как посмотреть все параметры `multi_brains_pre_setting.yaml` и их назначение?
- 5. Как отключить голосовой ответ при пробуждении?
- 6. Как отключить функцию синтеза речи у узла `openclaw_bridge` и не выполнять синтез?
- 7. Нужно ли пересобирать пакет `m3pro_bringup` после изменения параметров конфигурации?
- 8. Почему `asr_detect` и `openclaw_bridge` нельзя запустить через launch-файл — их приходится запускать отдельно?
- 9. Почему текстовые ответы OpenClaw длинные, а голосовые — короткие?
- 10. В ответе OpenClaw нет голосового тега и нет голосового ответа. Как сделать, чтобы голосом озвучивалось всё содержимое?
- 11. Можно ли редактировать файл `multi_brains_pre_setting.yaml` напрямую, а не задавать параметры командой `robot_config`?

## 1. Содержание курса

## Обзор курса

В этом разделе — практическое руководство по использованию функции голосового диалога фреймворка OpenClaw на роботе ROSMASTER-M3Pro.

## Цели обучения

- Овладеть методом включения и выключения тегов голосового ответа OpenClaw.
- Освоить шаги настройки файлов параметров голосовой модели и API-KEY.
- Знать последовательность запуска службы MCP и голосовой программы узла (node) `multi_brains_pre`.
- Научиться вести голосовой диалог с помощью слова-триггера.

## 2. Включение и выключение голосовых тегов

[!NOTE]

На ROSMASTER-M3Pro с завода отключены теги голосового ответа OpenClaw. Когда понадобится голосовая функция, включите или выключите её с помощью команды `robot_config`.

Включение голосового тега (запускайте в том же терминале хоста на плате Raspberry Pi):

```
robot_config voice-tag add
```

![рисунок](assets/img_6c56c6395c6d4fe1.png)

Проверьте, прошло ли изменение успешно:

```
robot_config voice-tag status
```

Вывод «Voice Tag ON» означает, что голосовой тег включён.

![рисунок](assets/img_ddbae0cdc6b35354.png)

Перезапустите шлюз OpenClaw, чтобы применить конфигурацию:

```
openclaw gateway restart
```

![рисунок](assets/img_689a9a79d8247675.png)

Проверка ответа:

Здесь проверка выполняется на веб-странице. Сначала командой `/clear` очистите историю диалога, чтобы исключить влияние ранее загруженного старого `AGENTS.md`. Введите тестовое сообщение. В ответе будут видны теги `<tts>...</tts>`. Плагин `reply`-`bridge` OpenClaw автоматически разбирает этот тег, затем вызывает интерфейс MCP для синтеза речи и её воспроизведения.

![рисунок](assets/img_66b85fb2ebbadf67.png)

## 3. Настройка файлов параметров голосовой модели

На ROSMASTER-M3Pro с завода по умолчанию используется офлайн-движок потокового распознавания речи. Облачный синтез речи в регионах материкового Китая по умолчанию выполняется в Alibaba Cloud Bailian (параметры для материкового Китая по умолчанию используют синтез речи Alibaba Cloud Bailian), а в международных регионах — в iFlytek.

## 3.1 Выбор файлов конфигурации параметров

Настройка нужна только для международных пользователей; пользователям из материкового Китая пропустите шаг 3.1 (файлы конфигурации с завода используют китайский язык).

```
cd $HOME/M3Pro_ws/src/m3pro_bringup/config
cp .multi_brains_pre_example_en.yaml multi_brains_pre_setting.yaml
```

## 3.2 Настройка API-KEY голосовой модели

Если вам (пользователям из материкового Китая) нужны облачные службы распознавания и синтеза речи Alibaba Cloud Bailian, выполните этот шаг. API-KEY голосовой службы Alibaba Cloud Bailian настраивают только пользователи из материкового Китая (у международного Bailian голосовых служб пока нет; международные пользователи по умолчанию используют облачную службу iFlytek).

```
robot_config multi_brains_pre set ALIYUN_API_KEY <API-KEY>
```

Например:

![рисунок](assets/img_cfbe7ab3e8459602.png)

Проверка параметров:

```
robot_config multi_brains_pre status
```

![рисунок](assets/img_de8003e396856ce5.png)

## 4. Запуск программы голосового узла и службы MCP

Взаимодействие OpenClaw с роботом опирается на службу (service) MCP, поэтому сначала нужно запустить узел службы MCP.

```
ros2 launch m3pro_bringup mcp_service.launch.py
```

![рисунок](assets/img_1e90b3f7a9f8026f.png)

Запустите узел распознавания речи:

```
ros2 run multi_brains_pre asr_detect
```

После запуска в журнале появится сообщение о загруженной модели распознавания речи. С завода по умолчанию используется офлайн-движок потокового распознавания речи.

![рисунок](assets/img_6bb2f3d8fbce46c5.png)

Запустите узел воспроизведения голоса и `openclaw_bridge`:

```
ros2 run multi_brains_pre openclaw_bridge
```

После запуска в журнале появится сообщение о загруженной модели синтеза речи.

![рисунок](assets/img_15903f8aea8da7ac.png)

## 5. Голосовой диалог

С помощью слова-триггера «Hi,yahboom» разбудите робота и начните диалог.

С завода по умолчанию предусмотрены два способа пробуждения: голосовой модуль и клавиатура. Пробуждение с клавиатуры выполняется пробелом.

Если используется локальный движок распознавания речи, распознавание выполняется в потоковом режиме.

![рисунок](assets/img_6bb2f3d8fbce46c5.png)

Узел `openclaw_bridge` выводит текстовый ответ OpenClaw и выполняет синтез речи и воспроизведение для содержимого голосовых тегов.

![рисунок](assets/img_9d713f1bccf49e99.png)

## 6. Типичные проблемы и их решение

Подробности см. в главе [Типичные ошибки и их решение] настоящего документа.

## 7. Вопросы и ответы по функциям

## 1. Что за скрытые файлы `.multi_brains_pre_example_en.yaml` и `.multi_brains_pre_example_zh.yaml` в каталоге `config` пакета `m3pro_bringup`?

Ответ: эти два файла — шаблоны файлов параметров голосового модуля `multi_brains_pre`:

- `.multi_brains_pre_example_zh.yaml` — китайский шаблон конфигурации (по умолчанию с завода);
- `.multi_brains_pre_example_en.yaml` — английский шаблон конфигурации (для международных пользователей).

Чтобы файл вступил в силу, нужно скопировать соответствующий шаблон и переименовать его в `multi_brains_pre_setting.yaml`. Порядок действий см. в разделе 3.1 настоящего документа.

## 2. Я не хочу, чтобы OpenClaw выводил теги голосового ответа. Как это отключить?

Ответ: удалите тег голосового ответа следующей командой, чтобы отключить функцию:

1. Удалите голосовой тег:

```
robot_config voice-tag remove
```

2. Проверьте результат удаления (вывод «Voice Tag OFF» означает, что функция отключена):

```
robot_config voice-tag status
```

![рисунок](assets/img_c17f88e4d163e4b8.png)

## 3. Как включить облачное распознавание речи вместо локального?

Ответ: задайте параметру `USE_ONLINE_ASR` значение `True` командой `robot_config multi_brains_pre set`, чтобы включить облачное распознавание речи:

```
robot_config multi_brains_pre set USE_ONLINE_ASR True
```

После настройки выполните следующую команду, чтобы проверить, вступили ли параметры в силу:

```
robot_config multi_brains_pre status
```

Дополнительно: другие параметры в `multi_brains_pre_setting.yaml` (поставщик ASR, голосовая модель и т. д.) тоже можно изменять командой `robot_config multi_brains_pre set`:

```
<parameter name> <value> .
```

![рисунок](assets/img_9df7d58b16c8df50.png)

## 4. Как посмотреть все параметры `multi_brains_pre_setting.yaml` и их назначение?

Ответ: можно открыть содержимое файла `multi_brains_pre_setting.yaml`. У каждого параметра есть подробный комментарий с назначением и допустимым диапазоном значений:

```
cat $HOME/M3Pro_ws/src/m3pro_bringup/config/multi_brains_pre_setting.yaml
```

Полное содержимое файла конфигурации и назначение каждого параметра приведены ниже:

```
####################
#General Settings
####################
ALIYUN_API_KEY: 'sk-a87e1137b17b4a35af13aa4a12ac3473'                    #Aliyun
API_KEY
LANGUAGE: 'zh'
#Language
```

```
####################
# OPENCLAW Configuration Options
####################
OPENCLAW_BASE_URL: 'http://127.0.0.1:18789/v1'
OPENCLAW_API_KEY: 'yahboom'
OPENCLAW_SESSION: 'robot-session-001'
OPENCLAW_MODEL: 'default'
```

```
####################
# dify Configuration Options
####################
DIFY_BASE_URL: "http://localhost/v1"                                      #dify
Server Address
DIFY_API_KEY: "app-ob8wT8ubS6Gik7M6uQOdOyI5"                              #dify
Application API
####################
#Voice Recognition Function Settings
####################
USE_ONLINE_ASR : True
 #Whether to use online voice recognition
ASR_SUPPLIER  : 'aliyun'                                                  #Voice
recognition model supplier: aliyun, xunfei
ONLINE_ASR_MODEL : 'paraformer-realtime-v2'
 #Voice recognition model
SAMPLE_RATE: 16000                                                        #Voice
recognition audio sample rate, resampled by the program
NO_SPEECH_TIMEOUT: 5.0
 #Timeout after wake-up, exit wake-up state if no voice activity within
NO_SPEECH_TIMEOUT after wake-up
ASR_THRESHOLD : 3                                                        #ASR
recognition result threshold, unit: characters
TRAILING_SOUND: 1.5
#Trailing sound detection duration, unit: seconds
####################
#Local Voice Recognition Settings
####################
```

```
STREAMING_ASR: True
#Whether to start streaming voice recognition, only effective for offline voice
recognition
NUM_THREADS: 2
 #Offline model inference CPU threads: 2
####################
#Voice Synthesis Function Settings
####################
USE_ONLINE_TTS : True
 #Whether to use online voice synthesis
TTS_SUPPLIER  : 'aliyun'                                                  #Voice
synthesis model supplier: aliyun, xunfei, baidu
####################
#Baidu Voice Synthesis
####################
BAIDU_API_KEY : 'lQ3ybx9UsPMCvpqZKpgxxx'                                  #Baidu
Qianfan API_KEY
BAIDU_SECRET_KEY : 'KBT3iWvMu1QXUVUL0CeNrKDhc129xxxx'                     #Baidu
Qianfan SECRET_KEY
PER : 4
#Speaker
PIT : 5
#Pitch, 0-15, default 5
VOL : 5
#Volume, 0-9, default 5
CUID : 'IN7dAbz1thDJKVhLdypkpB6sDVGxxx'
#Device Identifier
```

```
####################
#Bailian (Tongyi) Voice Synthesis
####################
TONGYI_TTS_MODEL : "cosyvoice-v2"                                         #Voice
model name
VOICE_TONE : "longwan_v2"
#Speaker: Longwan, other voice colors refer to Bailian voice synthesis
documentation
```

```
####################
#MCP Function Settings
####################
MCP_PORT: 8000                                                            #MCP
port
MCP_HOST: "0.0.0.0"
#Listening network segment
MCP_TRANSPORT: "streamable-http"
 #Communication protocol
####################
#System Configuration Items (Modify with caution)
####################
DEVICE_SR_DEFAULT : 48000
#Microphone hardware sample rate, determined by hardware, cannot be modified
MIC_SERIAL_PORT : "/dev/mic"
 #Microphone serial port alias
```

## 5. Как отключить голосовой ответ при пробуждении?

Ответ: задайте параметр `enable_wakeup_voice` в файле конфигурации ROS-узла значение `False`, чтобы отключить голосовой ответ при пробуждении. Порядок действий:

1. Отредактируйте файл конфигурации ROS-узла:

```
nano $HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

2. Найдите раздел конфигурации узла `asr_detect` и измените параметры следующим образом:

```
asr_detect:
  ros__parameters:
    enable_wakeup_voice: False              #Enable voice reply during wake-
up (set True to enable, False to disable)
    enable_keyboard_wakeup: True                #Whether to enable keyboard
wake-up (spacebar)
    enable_kws_wakeup: True                 #Whether to enable voice module
wake-up ("Hi,yahboom")
```

3. При запуске узла `asr_detect` нужно передать этот файл конфигурации, чтобы изменения вступили в силу:

```
ros2 run multi_brains_pre asr_detect --ros-args --params-file
$HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

## 6. Как отключить функцию синтеза речи у узла `openclaw_bridge` и не выполнять синтез?

Ответ: задайте параметр `enable_voice_reply` в файле конфигурации ROS-узла значение `False`, чтобы отключить функцию синтеза речи. Порядок действий:

1. Отредактируйте файл конфигурации ROS-узла:

```
nano $HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

2. Найдите раздел конфигурации узла `openclaw_bridge` и установите параметр `enable_voice_reply` в значение `False`:

```
openclaw_bridge:
  ros__parameters:
    enable_voice_reply: False      #Enable voice synthesis reply (set False
to disable)
```

3. При запуске узла `openclaw_bridge` нужно передать этот файл конфигурации, чтобы изменения вступили в силу:

```
ros2 run multi_brains_pre openclaw_bridge --ros-args --params-file
$HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

## 7. Нужно ли пересобирать пакет `m3pro_bringup` после изменения параметров конфигурации?

Ответ: нет, пересборка не требуется. Пакет `m3pro_bringup` был собран командой `colcon build --symlink-install --packages-select m3pro_bringup` для установки через символические ссылки. Файлы в каталоге установки являются символическими ссылками на каталог исходников. Поэтому изменения в файлах конфигурации вступают в силу сразу, без пересборки.

## 8. Почему `asr_detect` и `openclaw_bridge` нельзя запустить через launch-файл — их приходится запускать отдельно?

Ответ: узлам `asr_detect` и `openclaw_bridge` нужно выводить потоковое содержимое в терминал (отображать текст в реальном времени в процессе распознавания речи и результаты диалога). Система запуска ROS 2 запускает узлы в фоновом режиме и блокирует поток стандартного вывода, из-за чего пользователь не видит потоковый текст. Поэтому эти два узла нужно запускать в отдельных окнах терминала.

## 9. Почему текстовые ответы OpenClaw длинные, а голосовые — короткие?

Ответ: голосовой ответ — это краткое резюме текста, в котором сообщается только ключевая информация. Робот озвучивает лишь текст внутри тегов `<tts>...</tts>`. Причины такого решения:

- сокращение времени на синтез речи: слишком длинный текст заметно увеличивает время синтеза;
- длинный синтез речи увеличивает стоимость расхода токенов голосовой модели;
- в большинстве сценариев достаточно короткого голосового ответа, а текстовый ответ и так подробный.

## 10. В ответе OpenClaw нет голосового тега и нет голосового ответа. Как сделать, чтобы голосом озвучивалось всё содержимое?

Во время диалога попросите OpenClaw обязательно формировать голосовой ответ. Если нужно, чтобы голосом озвучивалось всё содержимое ответа, прямо укажите это OpenClaw в ходе диалога.

## 11. Можно ли редактировать файл `multi_brains_pre_setting.yaml` напрямую, а не задавать параметры командой `robot_config`?

Да, `robot_config` по сути изменяет пары «ключ–значение» в файле

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/multi_brains_pre_setting.yaml
```
