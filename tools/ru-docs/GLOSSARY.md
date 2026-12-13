# Глоссарий и правила перевода · ROSMASTER-M3PRO V2.0 (RU)

Этот файл — обязательные правила для всех переводчиков (и ИИ, и человек).
Оригинал: YahboomTechnology/ROSMASTER-M3PRO, раздел `ROSMASTER-M3PRO-V2.0` (EN).

## 1. Не переводить (оставлять как есть)

- **Код и команды**: всё внутри ```fenced-блоков``` и инлайн-`кода`: shell/ROS2-команды,
  Python/C-код, пути, имена файлов, значений конфигов.
- **Имена сущностей ROS**: топики (`/cmd_vel`), узлы (`/YB_Node`), пакеты
  (`yahboomcar_ctrl`), параметры (`start_test`), классы, функции, типы сообщений
  (`std_msgs/msg/Twist`), пространства имён.
- **Программы и платформы**: Docker, ROS2, rviz2, rqt, Gazebo, MoveIt2, slam_toolbox,
  Cartographer, Dify, OpenClaw, MediaPipe, YOLOv8, rqt_reconfigure, colcon, apt, vim.
- **Аббревиатуры**: ROS, SLAM, PID, IMU, TF, DDS, QoS, USB, UART, CAN, SSH, VNC, OLED,
  RGB, SSD, VNC, YOLO, RAG, LLM, API, API-KEY, CLI, TUI, MCP, MQTT, SBUS, SSH, JWT.
- **Бренды и железо**: Yahboom, Jetson Orin Nano/NX, Raspberry Pi 5, STM32, Dabai DCW2,
  OpenClaw, WhatsApp, Arduino, Meccano/меканум (колёса — «меканум-колёса»).
- **Единицы и числа**: 360°, м/с, Гц, дБ, мм/с — как в оригинале.

## 2. Ключевые термины (EN → RU)

| EN | RU | EN | RU |
|---|---|---|---|
| node | узел | map | карта |
| topic | топик | mapping | построение карты |
| publish / subscribe | публиковать / подписываться | localization | локализация |
| message | сообщение | relocalization | релокализация |
| service | сервис | waypoint | путевая точка |
| action (ROS2) | action (действие) | obstacle avoidance | обход препятствий |
| parameter | параметр | costmap | карта стоимости |
| launch file | launch-файл | odometry | одометрия |
| package | пакет | transform / TF | преобразование / TF |
| workspace | рабочая область | frame (TF) | система координат |
| bag / rosbag | rosbag | lidar | лидар |
| QoS | QoS | point cloud | облако точек |
| node graph | граф узлов | depth camera | глубинная камера |
| environment | окружение | structured light | структурированный свет |
| command | команда | gripper | захват (механизм хвата) |
| terminal | терминал | robotic arm | манипулятор |
| tutorial | руководство (урок) | joint | сочленение (сустав) |
| course | курс | servo | сервопривод |
| screenshot | скринот (снимок экрана) | chassis | шасси |
| GUI | графический интерфейс (GUI) | firmware | прошивка |
| app (mobile) | мобильное приveillance (приложение) | encoder | энкодер |
| agent | агент | battery level | уровень заряда батареи |
| skill | навык (skill) | buzzer | зуммер (пьезозвенец) |
| prompt / system prompt | промпт / системный промпт | light strip | световая лента |
| embedding | векторное представление (embedding) | gesture | жест |
| fine-tuning | дообучение | object detection | детекция объекта |
| training samples | обучающие примеры | tracking | отслеживание (трекинг) |
| dataset | набор данных | sorting | сортировка |
| inference | инференс | color block | цветной блок |
| multimodal | мультимодальный | patrol | патрулирование (объезд) |
| speech recognition | распознавание речи | line patrol | движение по линии |
| wake word | слово-триггер | re-planning | перепланирование пути |
| timed task | задача по расписанию | road network | дорожная сеть |
| vector memory | векторная память | scenario sandbox | сценарная песочница |
| multi-agent | мультиагентный | visual marker | визуальный маркер |
| bridge (plugin) | мост (плагин) | volume measurement | измерение объёма |
| API-KEY | API-KEY | pseudo-color | псевдоцвет |

**Первое упоминание** ROS-термина в разделе — с английским в скобках:
«узел (node)», «топик (topic)». Далее — только русский вариант.

## 3. Правила оформления

1. **Структуру сохранять**: номера пунктов (`3.2.1 ...`), порядок, таблицы,
   нумерованные шаги. Заголовки-нумерация не переименовывать.
2. **Картинки**: текст вокруг и подписи — переводить; **текст на скриншоте
   остаётся английским** (изображения не редактируем). Ссылки на картинки
   `![рисунок](assets/...)` не менять.
3. **Страницы-оглавления** (TOC в начале PDF) — можно оформить маркированным
   списком вместо абзацев, текст пунктов перевести.
4. **Таблицы**: переводить текстовые ячейки; значения-идентификаторы
   (`/cmd_vel`, `std_msgs/msg/Float32`) — как есть.
5. **Ссылки на другие документы**: текст ссылки переводить, путь/URL — не менять.
   Ссылки вида `[Configuration and Operation Guide] -- [Enter the Docker ...]`
   переводить как «[Руководство по настройке и эксплуатации] → [Вход в Docker ...]».
6. **Стиль**: нейтральный инструктивный, «вы»; короткие предложения; сохранять
   тон и степень формальности оригинала.
7. **Формулы**: если встретится уравнение — записывать LaTeX: инлайн `$E=mc^2$`,
   блок `$$...$$`. (В корпусе формул почти нет.)
8. **Инлайн-код в абзаце**: сохранять обратные кавычки: «запустите `ros2 topic list`».

## 4. Известные дефекты источника (чинить по смыслу)

- `--build-type \`ment_python\`` → `--build-type ament_python` (в PDF пропала буква «a»).
- `\`rclpy\` --node-name \`helloworld\`` → убрать лишние обратные кавычки в командах.
- `ls /dev.myserial` → вероятно `ls /dev/myserial`.
- Маркеры git-конфликта `<<<<<<< HEAD` / `=======` / `>>>>>>> ...` в тексте PDF —
  удалить, восстановив осмысленный текст по контексту.
- Разорванные фразы вроде «Delete the original helloworld.py Write the following code:» —
  соединить в одно предложение («Удалите исходный файл helloworld.py и напишите следующий код:»).

## 5. Английские имена файлов и папок

Имена папок/файлов в `ROSMASTER-M3PRO-V2.0-ru/` остаются **английскими**
(зеркало апстрима). Переводится только содержимое .md-файлов.
