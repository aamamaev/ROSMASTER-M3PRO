# ROSMASTER M3 Pro — документация на русском 🇷🇺

Неофициальный перевод раздела `ROSMASTER-M3PRO-V2.0` документации
[YahboomTechnology/ROSMASTER-M3PRO](https://github.com/YahboomTechnology/ROSMASTER-M3PRO).
Оригинальная документация (PDF, английский) сохранена в репозитории без изменений.

**Статистика:** 280 документов · 1934 страницы · 1717 изображений · 24 раздела.
Полный текст на русском (кроме кода, идентификаторов и текста на скриншотах).

## Структура

- Имена папок и файлов **английские** — точное зеркало оригинала (удобно сверяться и обновляться).
- Каждый .md-файл — перевод одного PDF-документа; картинки извлечены в `assets/` рядом.
- `index.html` — статический сайт со всем оглавлением (открывается локально, без сервера).

## Оглавление

См. [index.html](index.html) или список разделов:

| Раздел | Описание |
|---|---|
| 00.Configuration and Operation Guide | Настройка и эксплуатация, инструкция пользователя |
| 01.Chassis Control Course | Управление шасси |
| 02.Lidar Course | Лидар: SLAM, навигация |
| 03.Depth Camera Course | Глубинная камера |
| 04.Robotic Arm and 3D Space Gripping Course | Манипулятор и 3D-захват |
| 05.Road network planning and navigation | Планирование дорожной сети |
| 06–10. OpenClaw… | Основы, взаимодействие, разработка, приложения, песочница |
| 11–14. AI Model… | Основы ИИ-моделей, разработка, голосовая/текстовая версии |
| 15.Mediapipe Visual Course | Распознавание жестов MediaPipe |
| 16.MoveIt2 Simulation Course | Симуляция MoveIt2 |
| 17.Multi-vehicle Course | Многомашинные системы |
| 18.Control Board Course | Плата управления (STM32, micro-ROS) |
| 19.Docker Course | Docker |
| 20.Image Processing Basics Course | Основы обработки изображений (OpenCV) |
| 21.Main Control Course | Jetson Orin / Raspberry Pi |
| 22.Linux System Course | Linux |
| 23.ROS Basic Course | Основы ROS2 |

## Как пересобрать HTML

```bash
# зависимости: python-markdown (venv) + katex (node)
python3 tools/ru-docs/build_html.py --ru ROSMASTER-M3PRO-V2.0-ru \
  --katex /путь/к/каталогу/с/node_modules/katex
```

Скрипты пайплайна: `tools/ru-docs/` (extract.py → перевод → assemble.py → qa.py),
правила перевода: `tools/ru-docs/GLOSSARY.md`.

## Ограничения

- Текст **на скриншотах** остался английским (изображения не редактировались).
- `9.instruction manual` — PDF без текстового слоя: под каждой страницей-картинкой
  помещён русский перевод её содержимого.
- Перевод выполнен автоматически; при расхождении с оригиналом верен оригинал.
