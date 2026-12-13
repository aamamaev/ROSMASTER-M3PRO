# OpenClaw: сортировка мусора

**OpenClaw: сортировка мусора**

1. Содержание курса
   - Цели обучения
2. Подготовка
3. Пример сортировки мусора манипулятором
4. Узел распознавания мусора yolov26-OBB
5. Разбор исходного кода
   - 5.1 GetWasteRecognitionResults — получение результатов распознавания мусора
   - 5.2 GraspWaste — захват целевого объекта отходов
   - 5.3 PlaceWaste — установка отходов
   - 5.6 Узел обнаружения waste_classify — поток инференса YOLO
6. Настройка параметров
   - 6.1 Параметры захвата при сортировке мусора
   - 6.2 Параметры обнаружения модели YOLO

# 1. Содержание курса

## Цели обучения

Понимать применение и настройку модели yolov26-OBB в обнаружении мусора; научиться использовать инструменты GetWasteRecognitionResults, GraspWaste, PlaceWaste для выполнения задач сортировки мусора; освоить настройку ключевых параметров waste_grasp_offset и waste_grasp_distance для повышения точности захвата.

# 2. Подготовка

Запустите агент шасси MicroROS (если он уже запущен, повторно запускать не нужно):

```
sh start_agent.sh
```

![рисунок](assets/img_f7bbd68f5b5b9eb1.png)

Запустите узлы одометрии, tf, вспомогательного управления манипулятором, камеры и т. д.

```
ros2 launch m3pro_bringup car_base.launch.py
```

Запустите сервис MCP:

```
ros2 launch m3pro_bringup mcp_service.launch.py
```

Если нужен голосовой ответ, дополнительно запустите openclaw_bridge, иначе этот шаг можно пропустить:

```
ros2 run multi_brains_pre openclaw_bridge
```

# 3. Пример сортировки мусора манипулятором

[!TIP]

Команды можно записывать в соответствии с собственными потребностями. Ниже приведён пример: выберите любой способ взаимодействия, здесь используется веб-страница WebChat.

| Инструмент | Параметры | Функция |
| --- | --- | --- |
| GetWasteRecognitionResults | нет | Получение результатов распознавания мусора моделью YOLO |
| GraspWaste | --waste- name | Захват объекта отходов |
| PlaceWaste | нет | Установка объекта отходов |

Возьмите перед собой перерабатываемый мусор (можно также сразу указать конкретный отход).

![рисунок](assets/img_d7f06ed128a71fbd.png)

Распознавание мусора здесь выполняется моделью yolov26-OBB. При первом запуске есть задержка «холодного старта»: сначала нужно загрузить модель yolo.

После загрузки модель автоматически выгружается через 240 секунд, чтобы сэкономить ресурсы памяти и процессора (длительность настраивается).

![рисунок](assets/img_9387f4bfe43f46e4.png)

После загрузки модели автоматически открывается окно обнаружения мусора, в котором отображаются результаты распознавания.

![рисунок](assets/img_956c537007c8b33e.png)

Сначала OpenClaw получает результаты распознавания мусора моделью yolo с помощью GetWasteRecognitionResults. При получении результатов изображение с рамками обнаружения автоматически сохраняется по пути:

```
$HOME/M3Pro_ws/multi_brains_file/yolo_detect.png
```

Результаты обнаружения мусора можно также посмотреть напрямую через CLI управления роботом (удобно для отладки):

```
robot_control call-tool GetWasteRecognitionResults
```

![рисунок](assets/img_e82c1aaa2124b31d.png)

Затем OpenClaw вызывает инструмент GraspWaste, чтобы захватить целевой объект отходов.

```
                                                        ┌─────────────┐
                                                        │ Get Waste   │
                                                        │ Recognition │
                                                        │ Results     │
                                                        └──────┬──────┘
                                                               │
                                                               ▼
                                                        ┌─────────────┐
                                                        │ Get Target  │
                                                        │ Coordinates │
                                                        └──────┬──────┘
                                                               │
                                                               ▼
                                                        ┌─────────────┐
                                                        │ Grasp Target│
                                                        │ Waste       │
                                                        └──────-──────┘
```

Навыки захвата цели

OpenClaw управляет роботом, захватывающим целевой объект, следующим образом: сначала читаются навыки захвата манипулятором и сортировки мусора, затем выполняется рабочий процесс по SOP. Справка по навыкам: [08-openclaw skills development]

Установка отходов: чтобы работать с разными мусорными вёдрами, инструмент установки выполняет действие установки с помощью групп действий (можно настроить параметрами конфигурации).

![рисунок](assets/img_e4a63fdc3d0f2869.png)

# 4. Узел распознавания мусора yolov26-OBB

Обнаружение мусора — отдельный программный узел (node). При запуске сервиса MCP узел обнаружения мусора запускается автоматически. Чтобы снизить нагрузку на процессор и память, обнаружение по умолчанию при запуске отключено.

```
    waste_classify=Node(
        package="waste_classify",
        executable="waste_detect",
        name="waste_detect",
        parameters=[commom_param_file,
                    {'image_save_path':
os.path.join(os.path.expanduser('~'),'M3Pro_ws','multi_brains_file','yolo_detect
.png')},
                    {'model_path': yolov26_model_path},
                    {'show_image': True},
                    {'detect_enable': False},
                    {'device': device}
                    ],
        emulate_tty=True,
        additional_env={'PYTHONPATH': venv_pythonpath + os.pathsep +
original_pythonpath
        },
        output='screen')
```

После запуска узла сервиса MCP включать и выключать функцию обнаружения можно вручную через сервисы ROS (удобно для отладки). Узел waste_classify предоставляет следующие три сервиса. Запрос текущего состояния (operation=0):

```
ros2 service call /waste_enable_srv waste_classify_msg/srv/WasteEnable "
{operation: 0}"
```

![рисунок](assets/img_c65a065d471455f0.png)

Включение обнаружения мусора (operation=1):

```
ros2 service call /waste_enable_srv waste_classify_msg/srv/WasteEnable "
{operation: 1}"
```

![рисунок](assets/img_5bac8d0c50ac8601.png)

Во время обнаружения узел waste_classify публикует результаты в топик /waste_detecttions. Посмотреть данные топика можно следующей командой:

```
ros2 topic echo /waste_detecttions --once
```

Пример данных топика:

```
header:
  stamp:
    sec: 1778052123
    nanosec: 473421724
  frame_id: ''
waste_detections:
- class_name: peach-pit
  classification: OtherWaste
  confidence: 0.8850700259208679
  center_x: 390.0876770019531
  center_y: 314.08135986328125
  width: 32.05992126464844
  height: 25.9763240814209
  angle: -0.02274312824010849
  points:
  - x: 406.40887451171875
    y: 326.7016296386719
  - x: 405.818115234375
    y: 300.7320251464844
  - x: 373.7664794921875
    y: 301.4610900878906
  - x: 374.35723876953125
    y: 327.4306945800781
```

Описание полей данных топика:

| Поле | Тип | Описание |
| --- | --- | --- |
| header.stamp | time | Метка времени результата обнаружения (sec: секунды, nanosec: наносекунды) |
| waste_detections | WasteItem[] | Список обнаруженных объектов отходов (может содержать несколько целей) |
| class_name | string | Конкретное название категории отходов (например, peach-pit, banana-peel и т. д.) |
| classification | string | Тип классификации отходов (Recyclable, KitchenWaste, OtherWaste, HazardousWaste) |
| confidence | float | Уверенность обнаружения (0.0~1.0); чем выше значение, тем увереннее модель |
| center_x | float | Координата X центра рамки обнаружения (в пикселях, отсчёт от левого верхнего угла изображения) |
| center_y | float | Координата Y центра рамки обнаружения (в пикселях, отсчёт от левого верхнего угла изображения) |
| width | float | Ширина рамки обнаружения (в пикселях) |
| height | float | Высота рамки обнаружения (в пикселях) |
| angle | float | Угол поворота рамки обнаружения (в радианах), специфический параметр модели OBB, указывающий ориентацию объекта |
| points | Point2D[] | Координаты 4 вершин повёрнутой рамки (по или против часовой стрелки); используются для точного описания границ объекта |

Пояснения ключевых понятий:

1. OBB (Oriented Bounding Box, ориентированная ограничивающая рамка): в отличие от обычных прямоугольных рамок OBB может поворачиваться и лучше повторяет реальную форму объекта, особенно хорошо подходит для нерегулярных объектов.

2. Angle (угол): указывает угол поворота объекта относительно горизонтали. При захвате манипулятор корректирует направление захвата по этому углу, чтобы удержать объект оптимально.

3. Points (координаты вершин): 4 вершины точно описывают границы повёрнутой рамки; по ним можно вычислить реальный размер и положение объекта.

Отключение обнаружения (operation=2):

```
ros2 service call /waste_enable_srv waste_classify_msg/srv/WasteEnable "
{operation: 2}"
```

![рисунок](assets/img_0adac1a592758675.png)

# 5. Разбор исходного кода

Путь к исходному коду:

```
$HOME/M3Pro_ws/src/multi_brains_pre/multi_brains_pre/action_controller.py
```

## 5.1 GetWasteRecognitionResults — получение результатов распознавания мусора

Описание функции: вызывает модель YOLO для обнаружения мусора и получает результаты распознавания всех отходов в текущем поле зрения, включая категорию, уверенность, положение и другую информацию.

```
def GetWasteRecognitionResults(self) -> list:
    '''Get YOLO waste recognition results'''
    from multi_brains_pre.message.mcp_message import waste_recognition_result
    if not self.waste_enable_client.wait_for_service(timeout_sec=8.0) or not
self.get_waste_client.wait_for_service(timeout_sec=8.0):
        msg = "GetWaste service not available"
        self.get_logger().error(Fore.YELLOW + msg + Fore.RESET)
        return [False, msg]
```

```
    self._pubSix_Arm([90,90,50,-30,90,0])
    time.sleep(3.0)
```

```
    #TODO: waste detection causes high CPU usage; enable detection only when
needed, and disable after getting results
    response:WasteEnable.Response =
self.waste_enable_client.call(WasteEnable.Request(operation=0))
    if not response.detect_enable:
        response:WasteEnable.Response =
self.waste_enable_client.call(WasteEnable.Request(operation=1)) #enable waste
detection
        if not response.success:
            msg = "Failed to enable waste detection"
            self.get_logger().error(Fore.RED + msg + Fore.RESET)
            return [False, msg]
        time.sleep(10.0)#wait for first waste detect
```

```
    response:GetWaste.Response=self.get_waste_client.call(GetWaste.Request())
    if not response.success:
        msg = response.message
        self.get_logger().error(Fore.RED + msg + Fore.RESET)
        return [False, msg]
```

```
    if len(response.waste_detections) == 0:
        msg = "No waste detected"
        self.get_logger().warn(Fore.YELLOW + msg + Fore.RESET)
        return [False, msg]
```

```
    result_lines = []
    for i, item in enumerate(response.waste_detections, 1):
        result_lines.append(
            f"{i}. {item.class_name} ({item.classification}), "
            f"confidence: {item.confidence:.2f}")
```

```
    result = waste_recognition_result(
        detections=result_lines,
        total_count=len(response.waste_detections),
        yolo_detect_image=response.image_path)
    return [True, result]
```

Описание хода выполнения:

1. Проверка сервисов: ожидание доступности сервисов `waste_enable_srv` и `get_waste_srv` (таймаут 8 секунд).

2. Корректировка позы обнаружения: вызывается `_pubSix_Arm([90,90,50,-30,90,0])`, манипулятор переходит в заранее заданную позу обнаружения и ждёт 3 секунды для стабилизации.

3. Включение/выключение обнаружения: запрашивается текущее состояние обнаружения (operation=0); если оно не включено, обнаружение включается (operation=1) и выполняется ожидание 10 секунд до завершения первого обнаружения.

4. Получение результатов: вызывается сервис `get_waste_srv` для получения результатов обнаружения.

5. Обработка результатов: перебираются все обнаруженные отходы и форматируется вывод (категория, классификация, уверенность).

6. Возврат результатов: возвращается структурированный результат, содержащий список обнаружений, общее количество и путь к изображению распознавания.

Примечания:

⚠ Обнаружение мусора сильно нагружает процессор, поэтому применена стратегия «включать по мере необходимости». После включения YOLO-обнаружение автоматически отключается через некоторое время. ⚠ После включения обнаружения дайте достаточно времени (10 секунд), чтобы модель завершила первый инференс. ⚠ Манипулятор сначала должен перейти в позу обнаружения, иначе результаты распознавания будут неточными.

## 5.2 GraspWaste — захват целевого объекта отходов

```
def GraspWaste(self, waste_name: str) -> list[bool, str]:
    '''Grasp waste object by name'''
    self._pubSix_Arm(self.waste_detect_pose)
    time.sleep(3.0)
    result = self._get_target_pose(waste_name, max_attempts=5)
    if not result[0]:
        return [False, result[1]]
```

```
    target_pose: Pose = result[1]
    target_item: WasteItem = result[2]
```

```
    # Adjust robot position if needed
    adjusted_flag = False
    if target_pose.position.x > self.waste_grasp_distance[0]:
        adjusted_flag = True
        delta_x = target_pose.position.x - self.waste_grasp_distance[0]
        self.move_by_odom(distance=abs(delta_x), direction='forward')
        self.get_logger().info("adjust x position finish")
        time.sleep(4.0) #wait for camera to stabilize after movement
```

```
    if abs(target_pose.position.y) > self.waste_grasp_distance[1]:
        adjusted_flag = True
        delta_y = target_pose.position.y
        direction = 'left' if delta_y > 0 else 'right'
        self.move_by_odom(distance=abs(delta_y), direction=direction)
        self.get_logger().info("adjust y position finish")
        time.sleep(4.0) #wait for camera to stabilize after movement
```

```
    #  Re-acquire target pose after adjustment
    if adjusted_flag:
        result = self._get_target_pose(waste_name, max_attempts=5)
        if not result[0]:
            return [False, result[1]]
```

```
        target_pose = result[1]
        target_item: WasteItem = result[2]
```

```
    item_rotation_angle=math.degrees(target_item.angle)
    self.get_logger().debug(f"target_item_angle: {item_rotation_angle}")
    if abs(item_rotation_angle) > 5:
        #TODO: 90 degrees is the neutral position of the end effector.
        arm_joint5_angle = 90+math.degrees(target_item.angle)
    else:
        arm_joint5_angle=90
```

```
    self._waste_grasp(grasp_x=target_pose.position.x,
                      grasp_y=target_pose.position.y,
                      grasp_z=target_pose.position.z,
                      joint_5_angle=arm_joint5_angle,
                      grasp_pitch=self.waste_grasp_offset[3])
```

```
    self.move_by_odom(direction='backward', distance=self.auto_back_dist)
    return [True, "Grasp waste successfully"]
```

Описание хода выполнения:

1. Переход в позу обнаружения: вызывается `_pubSix_Arm(self.waste_detect_pose)`, манипулятор переходит в заранее заданную позу обнаружения и ждёт 3 секунды.

2. Получение 3D-позы цели: вызывается `_get_target_pose()` для получения 3D-координат целевого отхода, до 5 повторных попыток.

3. Корректировка положения шасси:

Если координата X цели превышает `waste_grasp_distance[0]`, шасси перемещается вперёд/назад. Если координата Y цели превышает `waste_grasp_distance[1]`, шасси перемещается влево/вправо. После каждого перемещения ждите 4 секунды, чтобы камера стабилизировалась.

4. Повторное получение позы: если шасси перемещалось, повторно вызывается `_get_target_pose()` для получения обновлённых 3D-координат.

5. Расчёт угла поворота захвата: по углу `angle` рамки обнаружения вычисляется угол корректировки сочленения 5 (рыскание запястья). Если абсолютный угол больше 5°, то `arm_joint5_angle = 90 + angle` (90° — нейтральное положение); иначе нейтральное положение сохраняется (90°).

6. Выполнение захвата: вызывается `_waste_grasp()` для выполнения непосредственно действия захвата; передаются 3D-координаты и углы сочленений.

7. Автоматический откат: после захвата робот отъезжает назад на расстояние `auto_back_dist`.

Ключевые технические моменты:

Компенсация угла: направление захвата корректируется по углу поворота рамки обнаружения OBB, чтобы оптимально удерживать нерегулярные объекты. Координация с шасси: когда цель выходит за рабочую зону, положение шасси корректируется автоматически, чтобы манипулятор мог до неё дотянуться. Многократные повторы: при получении позы выполняется до 5 повторных попыток для повышения вероятности успеха.

## 5.3 PlaceWaste — установка отходов

```
def PlaceWaste(self):
    '''Place the grasped waste into the bin'''
    self.SingleJoint_pub.publish(ArmJoint(id=2, joint=135 , time=1200))
    self.SingleJoint_pub.publish(ArmJoint(id=4, joint=50 , time=1200))
    time.sleep(2.0)
    self._pubSix_Arm(self.waste_place_pose)
    time.sleep(3.0)
    self.SingleJoint_pub.publish(ArmJoint(id=6, joint=0 , time=1500))
    time.sleep(2.0)
    self._pubSix_Arm(self.init_arm_pose)
```

```
    self.move_by_odom(direction='backward', distance=self.auto_back_dist)
    return True
```

Описание хода выполнения:

1. Корректировка плечевого сочленения: joint2 переходит в 135°, манипулятор поднимается, ожидание 1.2 секунды.

2. Корректировка локтевого сочленения: joint4 переходит в 50°, подготовка позы установки, ожидание 1.2 секунды.

3. Переход в позу установки: вызывается `_pubSix_Arm(self.waste_place_pose)` — переход в полную позу установки, ожидание 3 секунд.

4. Отпускание объекта: сочленение 6 (захват) открывается до 0°, отходы отпускаются, ожидание 1.5 секунды.

5. Возврат в исходную позу: вызывается `_pubSix_Arm(self.init_arm_pose)` — возврат манипулятора в безопасное положение.

6. Автоматический откат: после установки робот отъезжает назад на расстояние `auto_back_dist`.

Конструкция групп действий:

Процесс установки выполняется пошаговыми группами действий, чтобы объект не упал и не произошло столкновения из-за резкого движения манипулятора. После каждого перемещения сочленения задаётся время ожидания, чтобы действие завершалось плавно.

## 5.6 Узел обнаружения waste_classify — поток инференса YOLO

Путь к исходному коду:

```
$HOME/M3Pro_ws/src/waste_classify/waste_classify/waste_classify.py
```

Поток распознавания и обнаружения отходов inference_worker

```
def inference_worker(model_config:Model_Configure,
                     frame_shm_name,
                     control_queue,
                     result_queue,
                     frame_shape,
                     ready_event,
                     show_image=False):
    """Inference subprocess"""
    from ultralytics import YOLO
    from ultralytics.engine.results import Results
    try:
        yolo_model = YOLO(model_config.model_path,task="obb")
    except Exception as e:
        print(Fore.RED+f"YOLO Model initialization error :{e} "+Fore.RESET)
        return False
```

```
    frame_shm = shared_memory.SharedMemory(name=frame_shm_name)
    frame_array = np.ndarray(frame_shape, dtype=np.uint8, buffer=frame_shm.buf)
    print(Fore.GREEN+'Subprocess: model loaded, waiting for inference
commands...'+Fore.RESET)
    ready_event.set()
```

```
    while True:
        try:
            cmd = control_queue.get(timeout=0.1)
            if cmd == 'exit':
                print(Fore.YELLOW+'Subprocess: exit command
received'+Fore.RESET)
                break
            elif cmd == 'infer':
                frame = frame_array.copy()
                results:list[Results] = yolo_model(frame,
                                     conf=model_config.conf,
                                     rect=model_config.rect,
                                     vid_stride=model_config.vid_stride,
                                     max_det=model_config.max_det,
                                     half=model_config.half,
                                     augment=model_config.augment,
                                     verbose=model_config.verbose,
                                     classes=model_config.classes,
                                     device=model_config.device
                                     )
                waste_items = []
                annotated_frame = frame
                for result in results:
                    if result.obb is None or len(result.obb) == 0:
                        continue
                    annotated_frame = result.plot()
```

```
                    xywhr = result.obb.xywhr
                    xyxyxyxy = result.obb.xyxyxyxy
                    names = [result.names[cls.item()] for cls in
result.obb.cls.int()]
                    confs = result.obb.conf
```

```
                    for i in range(len(names)):
                        item = {
                            'class_name': names[i],
```

```
                            'confidence': float(confs[i]),
                            'center_x': float(xywhr[i][0]),
                            'center_y': float(xywhr[i][1]),
                            'width': float(xywhr[i][2]),
                            'height': float(xywhr[i][3]),
                            'angle': float(xywhr[i][4]),
                            'points': xyxyxyxy[i].tolist()
                        }
                        waste_items.append(item)
```

```
                if show_image:
                    cv2.imshow('Inference Result', annotated_frame)
                    cv2.waitKey(1)
```

```
                # Always put result to queue, even if empty
                result_queue.put((waste_items, annotated_frame))
        except:
            pass
    cv2.destroyAllWindows()
    frame_shm.close()
```

Пояснение к коду:

1. Загрузка модели: модель YOLO OBB загружается с помощью библиотеки ultralytics (`task="obb"`).

2. Разделяемая память: изображения с камеры передаются основному процессу через `shared_memory`, что избавляет от копирования данных.

3. Цикл инференса: из `control_queue` принимаются команды управления (`'exit'` — выход, `'infer'` — инференс); по команде `'infer'` выполняется инференс текущего кадра.

4. Разбор результатов: извлекается рамка обнаружения OBB `xywhr` (центр, ширина, высота, угол), координаты 4 вершин `xyxyxyxy`, а также названия категорий и уверенность.

5. Возврат результатов: результаты обнаружения и кадр с разметкой помещаются в `result_queue`.

Параметры инференса YOLO:

| Параметр | Описание | Значение по умолчанию |
| --- | --- | --- |
| conf | Порог уверенности; результаты ниже него отфильтровываются | 0.1 |
| rect | Использовать ли прямоугольный вход (повышает скорость) | True |
| vid_stride | Шаг пропуска кадров видео (1 — обнаружение каждого кадра) | 1 |
| max_det | Максимальное число обнаруживаемых целей | 20 |
| half | Использовать ли полуточный инференс FP16 (повышает скорость) | True |
| augment | Использовать ли аугментацию при тестировании (повышает точность) | True |
| classes | Список категорий обнаружения (0-15 соответствуют 16 типам мусора) | [0,1,2,...,15] |
| device | Устройство инференса (cuda:0 — ГП) | "cuda:0" |

# 6. Настройка параметров

Путь к файлу параметров:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

## 6.1 Параметры захвата при сортировке мусора

```
mcp_service:
  ros__parameters:
    waste_grasp_offset: [0.0, 0.015, -0.02, 1.57]  # Garbage sorting grasp
offset
    waste_grasp_distance: [0.24, 0.09]              # Garbage sorting grasp
distance threshold
    waste_place_pose: [90, 50, 90, 50, 90, 140]    # Garbage sorting placing
pose
    waste_detect_pose: [90, 90, 50, -30, 90, 0]    # Garbage sorting detection
pose
```

Подробное описание параметров:

| Параметр | Тип | Описание | Значение по умолчанию | Рекомендация по настройке |
| --- | --- | --- | --- | --- |
| waste_grasp_offset | [x, y, z, angle] | Смещение позиции захвата; используется для точной подстройки координат захвата и угла захвата | [0.0, 0.015, -0.02, 1.57] | Корректируйте по фактическому отклонению захвата, за раз ±0.005 м |
| waste_grasp_distance[0] | float | Порог расстояния захвата по направлению X (в метрах); запускает корректировку шасси вперёд/назад | 0.24 | Увеличивайте, чтобы сократить частоту перемещений шасси |
| waste_grasp_distance[1] | float | Порог расстояния захвата по направлению Y (в метрах); запускает корректировку шасси влево/вправо | 0.09 | Увеличивайте, чтобы сократить частоту перемещений шасси |
| waste_place_pose | [j1, j2, j3, j4, j5, j6] | Целевые углы 6 сочленений для установки отходов (в градусах) | [90, 50, 90, 50, 90, 140] | Настройте с учётом высоты и положения мусорного ведра |
| waste_detect_pose | [j1, j2, j3, j4, j5, j6] | Целевые углы 6 сочленений для обнаружения отходов (в градусах) | [90, 90, 50, -30, 90, 0] | Обеспечьте, чтобы камера полностью захватывала столешницу |

Принципы настройки waste_grasp_offset:

В отличие от обычной логики захвата при сортировке мусора нужно учитывать угол поворота объекта:

1. Смещение по оси X (вперёд/назад): обычно 0.0, расстояние обеспечивается корректировкой шасси.

2. Смещение по оси Y (влево/вправо): по умолчанию 0.015 м, компенсирует боковое смещение между камерой и захватом.

3. Смещение по оси Z (вверх/вниз): по умолчанию -0.02 м, немного опускает высоту захвата, чтобы надёжно удержать объект.

4. Угол захвата (4-й параметр): по умолчанию 1.57 радиана (90°) — захват перпендикулярен столешнице.

## 6.2 Параметры обнаружения модели YOLO

```
waste_detect:
  ros__parameters:
    detect_enable: False              # Detection disabled by default at startup
    model_path: ''                    # YOLO model path
    conf: 0.1                         # Confidence threshold
    vid_stride: 1                     # Frame skip stride
```

```
    max_det: 20                       # Maximum detection count
    rect: True                        # Rectangular input
    half: True                        # Half-precision inference
    augment: True                     # Test-time augmentation
    verbose: False                    # Detailed logging
    classes: [0,1,2,...,15]          # Detection categories (16 garbage types)
    device: "cuda:0"                  # Inference device
    show_image: True                  # Show detection window
    image_save_path: ''               # Recognition image save path
    auto_shutdown_time: 240.0         # Auto shutdown time (seconds)
    always_on: False                  # Whether to keep always on
```

Подробное описание параметров:

| Параметр | Тип | Описание | Значение по умолчанию | Рекомендация по настройке |
| --- | --- | --- | --- | --- |
| detect_enable | bool | Включать ли обнаружение при запуске | False | Рекомендуется False: включайте по мере необходимости, чтобы экономить ресурсы |
| conf | float | Порог уверенности (0.0~1.0) | 0.1 | Увеличивайте, чтобы сократить ложные срабатывания, но можно что-то пропустить |
| max_det | int | Максимум целей за одно обнаружение | 20 | Настройте с учётом реального сценария |
| half | bool | Использовать полуточность FP16 | True | Рекомендуется для инференса на ГП, повышает скорость |
| augment | bool | Аугментация данных при тестировании | True | Повышает точность, но снижает скорость; для ускорения можно отключить |
| classes | list | Список ID категорий обнаружения | [0-15] | Можно сузить диапазон, чтобы повысить скорость |
| device | string | Устройство инференса | "cuda:0" | Замените на "cpu", если ГП недоступен |
| auto_shutdown_time | float | Время автоотключения после отсутствия действий (в секундах) | 240.0 | Настройте с учётом частоты использования |
| show_image | bool | Показывать ли окно обнаружения | True | Можно отключить при удалённой отладке |

Рекомендации по оптимизации производительности:

Если обнаружение работает медленно, попробуйте: отключить `augment`, уменьшить `max_det`, использовать `half=True`. Если ложных срабатываний слишком много, увеличьте `conf` до 0.2~0.3.

Если пропусков обнаружения слишком много, уменьшите `conf` до 0.05~0.08 или включите `augment`.
