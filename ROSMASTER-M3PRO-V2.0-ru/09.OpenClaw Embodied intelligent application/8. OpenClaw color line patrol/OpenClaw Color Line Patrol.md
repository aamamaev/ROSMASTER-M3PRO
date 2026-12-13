# Патрулирование по цветной линии OpenClaw (OpenClaw Color Line Patrol)

Патрулирование по цветной линии OpenClaw

1. Содержание курса
   - Цели обучения
2. Подготовка
3. Демонстрационный пример
4. Анализ исходного кода
   - Инструмент `FollowLine`
5. Настройка параметров
   - 5.1 Калибровка цвета

## 1. Содержание курса

## Цели обучения

В этой главе вы освоите следующие навыки:

- Освоите вызов инструмента (tool) FollowLine: научитесь использовать инструмент MCP для запуска задачи автоматического движения по линии заданного цвета (поддерживаются четыре цвета: красный, зелёный, синий и жёлтый).
- Получите навык калибровки цвета: сможете применять инструмент `colorSelect` для настройки параметров HSV с учётом реального освещения, повышая устойчивость распознавания.

## 2. Подготовка

Запустите агент шасси MicroROS (если он уже запущен, перезапускать не нужно)

```
sh start_agent.sh
```

![рисунок](assets/img_f7bbd68f5b5b9eb1.png)

Запустите узлы (nodes) одометрии (odometry), tf, вспомогательный узел манипулятора, камеры и т. д.

```
ros2 launch m3pro_bringup car_base.launch.py
```

Запустите сервис MCP

```
ros2 launch m3pro_bringup mcp_service.launch.py
```

Если нужен голосовой ответ, дополнительно запустите `openclaw_bridge`, иначе этот шаг можно опустить

```
ros2 run multi_brains_pre openclaw_bridge
```

## 3. Демонстрационный пример

**Совет:**

Команды можно свободно составлять в зависимости от собственных потребностей. Ниже приведён пример. Способ взаимодействия выберите любой; в качестве примера используется веб-чат WebChat.

| Команда | Параметры | Назначение |
| --- | --- | --- |
| `FollowLine` | `--color` — цвет линии, допустимые значения: red, green, blue, yellow | Движение по маршруту цветной линии на полу |

![рисунок](assets/img_3cdffef5c111d292.png)

При вызове инструмента `FollowLine` система откроет окно отображения, где в реальном времени показываются исходное изображение RGB и бинарная обработанная картинка — так удобно наблюдать за результатами распознавания.

![рисунок](assets/img_a457d5ec55c30acb.png)

## 4. Анализ исходного кода

Путь к исходному коду

```
$HOME/M3Pro_ws/src/multi_brains_pre/multi_brains_pre/action_controller.py
```

## FollowLine

Эта функция отвечает за запуск и мониторинг нижнеуровневого узла движения по цветной линии.

```
    def FollowLine(self,color:str) -> bool:
        import subprocess
        # 1. Adjust the robotic arm to the detection pose, ensuring the camera
faces the ground ahead
        self._pubSix_Arm(self.waste_detect_pose)
```

```
        self.follow_line_future = Future()
        color = color.strip("'\"")
```

```
        # 2. Map the natural language color description to the numeric code
recognized by the underlying node
        if color == 'red':
            target_color = float(1)
        elif color == 'green':
            target_color = float(2)
        elif color == 'blue':
            target_color = float(3)
        elif color == 'yellow':
            target_color = float(4)
        else:
            error_msg = f"Invalid color specified: '{color}'. Valid options are:
red, green, blue, yellow."
            self.get_logger().error(Fore.RED+error_msg+Fore.RESET)
            return [False, error_msg]
```

```
        # 3. Start the line-following node as a subprocess, passing the color
parameter
        self.follow_line_process = subprocess.Popen(['ros2', 'run',
'multi_brains_pre', 'follow_line','--ros-args','-p',f'colcor:={target_color}'])
```

```
        # 4. Block and wait for the line-following task to complete (status
feedback from underlying node via Future mechanism)
        while not self.follow_line_future.done():
            time.sleep(0.1)
        self.follow_line_clear_future = None
```

```
        # 5. After the task ends, clean up the subprocess and reset the robotic
arm
        kill_process_tree(self.follow_line_process.pid)
        self.InitArmPose()
        return [True, "Follow line finished"]
```

Описание основной логики:

1. Подготовка позы: сначала вызовите `_pubSix_Arm`, чтобы переместить манипулятор в заданную позицию наблюдения, обеспечив попадание дороги перед роботом в поле зрения камеры.
2. Сопоставление параметров: строка цвета, введённая пользователем (например, «red»), преобразуется в числовой идентификатор, согласованный с нижнеуровневым алгоритмом для подбора порогов HSV.
3. Управление процессами: низкоуровневый узел `follow_line` запускается отдельно через `subprocess.Popen`. Благодаря этому алгоритм движения по линии работает в отдельном процессе с высокой частотой и не влияет на скорость реакции основного контроллера.
4. Синхронизация и очистка: объект `Future` синхронизирует главную программу с дочерним процессом. Когда задача движения по линии завершается (например, обнаружен конец линии или выполнено ручное останов), дочерний процесс автоматически завершается, а манипулятор возвращается в исходное положение.

## 5. Настройка параметров

Путь к файлу параметров:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/followlineHSV.text
```

## 5.1 Калибровка цвета

Если распознавание цвета при движении по линии работает плохо и путь не удаётся отслеживать, пороговые значения HSV необходимо откалибровать заново. Заводская калибровка уже выполнена; если освещение существенно не изменилось, дополнительные действия обычно не требуются.

```
ros2 launch m3pro_bringup colorSelect.launch.py
```

После запуска программы появится окно Color Selector (выбор цвета).

![рисунок](assets/img_4494b79fd3537611.png)

С помощью мыши выделите область (в области должен быть только один цвет).

![рисунок](assets/img_b0a8ca6783393f1d.png)

Убедившись, что калибровка цвета выполнена правильно, нажмите пробел — красные значения HSV будут записаны в файл параметров. После завершения калибровки нажмите Ctrl+C, чтобы выйти из программы.

<!-- продолжение фразы со страницы 5: выход из программы -->
