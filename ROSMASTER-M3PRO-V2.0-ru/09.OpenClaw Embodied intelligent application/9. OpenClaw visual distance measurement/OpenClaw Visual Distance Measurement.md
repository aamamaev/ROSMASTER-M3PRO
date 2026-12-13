# Визуальное измерение расстояния OpenClaw (OpenClaw Visual Distance Measurement)

Визуальное измерение расстояния OpenClaw

1. Содержание курса
   - Цели обучения
2. Подготовка
3. Демонстрационный пример
4. Анализ исходного кода
   - Инструмент `GetTargetDist`

## 1. Содержание курса

## Цели обучения

- Освоите вызов инструмента GetTargetDist: научитесь описывать целевой объект естественным языком и получать его относительное расстояние до робота с помощью инструмента MCP.
- Разберётесь в процессе вычисления позы (pose): поймёте полную логику — от извлечения центральной точки ограничивающей рамки (bounding box) через вызов сервиса `GetTargetPose` до итогового вычисления евклидова расстояния.
- Приобретёте навык отладки и проверки: сможете подтверждать точность обнаруженной цели по сгенерированному изображению-подтверждению (`verify_image.png`) и уточнять текст запроса с учётом реального окружения.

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

OpenClaw может с помощью инструмента `GetTargetDist` автоматически определить объект в кадре по естественноязыковому описанию пользователя (например, «красная кружка впереди») и вычислить его расстояние до робота.

| Команда | Параметры | Назначение |
| --- | --- | --- |
| `GetTargetDist` | `--query` | Вычислить расстояние между целью и телом робота по описанию объекта |

![рисунок](assets/img_be3b5cf716f5c28f.png)

При вызове инструмента `GetTargetDist` система автоматически создаёт изображение-подтверждение и помечает на нём объект, для которого измеряется расстояние. Путь сохранения изображения:

```
$HOME/M3Pro_ws/multi_brains_file/verify_image.png
```

Так же, когда необходимо отладить и протестировать инструмент MCP, его можно вызвать через CLI:

```
robot_control call-tool GetTargetDist --query "the red block on the desktop"
```

![рисунок](assets/img_fea00c50ad266c11.png)

## 4. Анализ исходного кода

Путь к исходному коду

```
$HOME/M3Pro_ws/src/multi_brains_pre/multi_brains_pre/action_controller.py
```

## GetTargetDist

Эта функция реализует функцию визуального измерения расстояния по естественноязыковому описанию.

```
    def GetTargetDist(self, query:str):
        '''Get the distance to the target object'''
        # 1. Call the target detection service to get the bounding box of the
specified object
        res=self.GetBbox(query)
        if not res[0]:
            return [False, res[1]]
```

```
        # 2. Parse the bounding box string and calculate the center pixel
coordinates of the target in the image
        import ast
        bounding_box = ast.literal_eval(res[1])
        target_center_x = (bounding_box['x2'] + bounding_box['x1']) / 2
        target_center_y = (bounding_box['y2'] + bounding_box['y1']) / 2
```

```
        # 3. Check if the pose calculation service is available
        if not self.get_pose_client.wait_for_service(timeout_sec=8.0) :
            msg = "GetTargetPose service not available"
            self.get_logger().error(Fore.YELLOW + msg + Fore.RESET)
            return [False, msg]
```

```
        # 4. Call the GetTargetPose service to convert pixel coordinates to 3D
pose in the robot coordinate system
        request = GetTargetPose.Request(x=float(target_center_x),
y=float(target_center_y), radius=self.target_circle)
        result:GetTargetPose.Response = self.get_pose_client.call(request)
        if not result.success:
            error_msg=result.message
            self.get_logger().error(error_msg)
            return [False, error_msg]
```

```
        # 5. Calculate the horizontal Euclidean distance from the target point
to the robot origin
        import math
```

```
        distance = round(math.sqrt((result.pose.position.x ** 2) +
(result.pose.position.y ** 2)), 2)
        return [True, distance]
```

Описание основной логики:

1. Семантическая локализация: сначала с помощью интерфейса `GetBbox` цель находится на изображении по текстовому описанию `query`.
2. Преобразование координат: из ограничивающей рамки (Bounding Box) извлекается центральная точка `(center_x, center_y)`, которая служит опорной точкой для визуального измерения расстояния.
3. Пространственный расчёт: через сервис `GetTargetPose` с учётом данных калибровки камеры (внутренней и внешней) двумерная точка пикселя проецируется в трёхмерное пространство, получается перемещение относительно камеры.
4. Расчёт расстояния: наконец, с помощью теоремы Пифагора вычисляется прямое расстояние до цели на горизонтальной плоскости — это даёт данные для задач навигации или сближения с объектом.
