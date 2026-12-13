# Захват по машинному коду OpenClaw (OpenClaw Machine Code Clip)

Захват по машинному коду OpenClaw

1. Содержание курса
   - Цели обучения
2. Подготовка
3. Демонстрационный пример
4. Анализ исходного кода
   - Функция `GetAprilTagIDs`
   - Функция `GraspArUcoTarget`
5. Настройка параметров
   - 5.1 Регулировка размера кода Aritag
   - 5.2 Регулировка позы обнаружения и смещения захвата

# 1. Содержание курса

## Цели обучения

В этой главе вы освоите следующие навыки:

- Освоите вызов инструментов OpenClaw MCP: научитесь использовать два ключевых инструмента MCP — `GetAprilTagIDs` и `GraspArUcoTarget` — для обнаружения и захвата по машинному коду.
- Приобретёте навык настройки параметров: сможете подбирать параметры обнаружения под реальные размеры используемых маркеров, улучшая результаты распознавания.
- Освоите задачи автономного захвата: сможете самостоятельно настроить и развернуть систему OpenClaw для автоматического распознавания и захвата указанных блоков с машинным кодом.

# 2. Подготовка

Запустите агент шасси MicroROS (если он уже запущен, перезапускать не нужно)

```
sh start_agent.sh
```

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

# 3. Демонстрационный пример

**Совет:**

Команды можно составлять в соответствии с собственными потребностями. Ниже приведён пример. Способ взаимодействия выберите любой; в качестве примера используется веб-чат WebChat.

OpenClaw с помощью `GetAprilTagIDs` получает все идентификаторы машинных кодов в кадре, а через `GraspArUcoTarget` захватывает блок с соответствующим ID (в демонстрации используются входящие в комплект блоки 3x3x6 см; на практике можно захватывать блоки любого размера — угол и высоту схватывания захвата (gripper) можно настраивать параметрами).

| Команда | Параметры | Назначение |
| --- | --- | --- |
| `GraspArUcoTarget` | `--target-id` | Захватить цель AprilTag с указанным ID |
| `GetAprilTagIDs` | нет | Получить ID маркеров AprilTag в поле зрения |

Посмотрите, какие машинные коды находятся перед вами

![рисунок](assets/img_c32ca0c7d47b4b27.png)

Когда OpenClaw вызывает инструмент `GraspArUcoTarget`, автоматически создаётся изображение-проверка; путь к изображению:

```
$HOME/jetson/M3Pro_ws/multi_brains_file/atitag_detect.png
```

![рисунок](assets/img_f182556a928a817a.png)

Захват машинного кода с указанным ID

![рисунок](assets/img_5f26985599e369e8.png)

Аналогично, когда нужно вручную отладить и протестировать инструменты MCP, их можно вызывать через CLI в терминале (terminal)

```
robot_control call-tool GetAprilTagIDs
```

![рисунок](assets/img_efebc0ffbf146fe5.png)

```
robot_control call-tool GraspArUcoTarget --target-id 1
```

![рисунок](assets/img_d1da6c8e262d3666.png)

# 4. Анализ исходного кода

Путь к исходному коду

```
$HOME/M3Pro_ws/src/multi_brains_pre/multi_brains_pre/action_controller.py
```

## GetAprilTagIDs

Эта функция получает информацию об идентификаторах, позе и угле всех машинных кодов AprilTag в текущем поле зрения.

```
    def GetAprilTagIDs(self)->list[bool, str | list[AritagDetectionResult]]:
        '''Get the detections of ArUco tags in the current scene'''
        # 1. Adjust the robotic arm to the detection pose, ensuring the camera
can clearly capture the target in front
        self._pubSix_Arm(self.waste_detect_pose)
        time.sleep(2.0)
```

```
        # 2. Call the underlying vision service to get detection results
        if not self.get_aritag_client.wait_for_service(timeout_sec=8.0):
            msg = "GetArUcoTagPose service not available"
            self.get_logger().error(Fore.YELLOW + msg + Fore.RESET)
            return [False, msg, []]
```

```
        aritags:GetAprilTag.Response =
self.get_aritag_client.call(GetAprilTag.Request())
        if not aritags.success:
            error_msg=aritags.message
            self.get_logger().error(error_msg)
            return [False, error_msg, []]
```

```
        # 3. Save the current image for subsequent visual annotation
        save_result=self.SeeWhat()
        if  not save_result[0]:
            return [False, f"SeeWhat error:{save_result[1]}", []]
```

```
        detect_result:list[AritagDetectionResult] = []
        img=cv2.imread(self.image_path)
```

```
        # 4. Iterate through each detected tag, calculate its spatial pose and
rotation angle
        for tag in aritags.detections:
            # Reverse calculate the 3D pose in the real-world coordinate system
from pixel coordinates (x, y)
            tagpose:GetTargetPose.Response
=self.get_pose_client.call(GetTargetPose.Request(x=tag.centre.x, y=tag.centre.y,
radius=self.target_circle))
            if not tagpose.success:
                self.get_logger().warn(f"Failed to get pose for tag ID:
{tag.id}, GetArUcoTagPose error: {tagpose.message}")
                continue
```

```
            cx, cy = int(tag.centre.x), int(tag.centre.y)
            cv2.circle(img, (cx, cy), 3, (0, 0, 255), -1)
```

```
            cv2.putText(img, f"{tag.id}", (cx + 10, cy -
10),cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
```

```
            for j in range(4):
                px, py = int(tag.corners[j].x), int(tag.corners[j].y)
                cv2.circle(img, (px, py), 4, (0, 255, 0), -1)
```

```
            # Calculate the rotation angle of the tag relative to the bottom
edge of the image (used for pose alignment during robotic arm grasping)
            dx = tag.corners[1].x - tag.corners[0].x
            dy = tag.corners[1].y - tag.corners[0].y
            angle_deg = math.degrees(math.atan2(dy, dx))
```

```
            # Package detection result: contains ID, 3D coordinates [x, y, z],
and rotation angle
            detect_result.append(AritagDetectionResult(tag.id,
[tagpose.pose.position.x, tagpose.pose.position.y, tagpose.pose.position.z],
angle_deg))
            self.get_logger().info(f"Tag ID: {tag.id}, Tag Pose: x=
{tagpose.pose.position.x:.4f}, y={tagpose.pose.position.y:.4f}, z=
{tagpose.pose.position.z:.4f}")
```

```
        # 5. Save the image with annotation information for user to review
recognition results
        cv2.imwrite(self.atitag_detect_path, img)
        return [True, "", detect_result]
```

Описание основной логики:

1. Регулировка позы обнаружения: сначала манипулятор перемещается в заранее заданную позицию обнаружения `waste_detect_pose`, обеспечивая оптимальный угол наблюдения камерой.
2. Вычисление позы: с помощью сервиса `GetTargetPose` по пиксельной центральной точке маркера на изображению и данным калибровки камеры (внутренней и внешней) вычисляются реальное расстояние и высота маркера в системе координат робота.
3. Вычисление угла: по пиксельным координатам четырёх углов маркера вычисляется угол рыскания (yaw). Это необходимо, чтобы манипулятор точно захватил блок.

## GraspArUcoTarget

Эта функция реализует полный контур регулирования от распознавания до захвата.

```
    def GraspArUcoTarget(self, target_id:int):
        '''Grasp the ArUco tag with the specified ID'''
        # 1. Perform a global scan to get all currently visible machine code
information
        aritags_result=self.GetAprilTagIDs()
        if not aritags_result[0]:
            return [False, f"Failed to get ArUco tag detections:
{aritags_result[1]}"]
        aritags:list[AritagDetectionResult] = aritags_result[2]
        if len(aritags) == 0:
            return [False, "No ArUco tags detected in the scene"]
```

```
        # 2. Find the specified target ID in the detection results
        for tag in aritags:
            if tag.id == target_id:
                break
        else:
            return [False, f"ArUco tag with ID {target_id} not found in current
detections,available tags: {[tag.id for tag in aritags]}"]
```

```
        # 3. Coarse adjustment: adjust chassis position based on visual feedback
to bring the target into the optimal grasping range of the robotic arm
        adjusted_flag = False
        # Check if X-axis distance (forward/backward) is too far
        if tag.pose[0] > self.waste_grasp_distance[0]:
            adjusted_flag = True
            delta_x = tag.pose[0] - self.waste_grasp_distance[0]
            self.move_by_odom(distance=abs(delta_x), direction='forward')
            self.get_logger().info("adjust x position finish")
            time.sleep(3.0) #wait for camera to stabilize after movement
```

```
        # Check if Y-axis offset (left/right deviation) is too large
        if abs(tag.pose[1]) > self.waste_grasp_distance[1]:
            adjusted_flag = True
            delta_y = tag.pose[1]
            direction = 'left' if delta_y > 0 else 'right'
            self.move_by_odom(distance=abs(delta_y), direction=direction)
            self.get_logger().info("adjust y position finish")
            time.sleep(3.0) #wait for camera to stabilize after movement
```

```
        # 4. Fine adjustment: after moving the chassis, re-call visual detection
to get more accurate target pose
        if adjusted_flag:
            aritags_result=self.GetAprilTagIDs()
            if not aritags_result[0]:
                return [False, f"Failed to get ArUco tag detections after
adjustment: {aritags_result[1]}"]
            aritags:list[AritagDetectionResult] = aritags_result[2]
            for tag in aritags:
                if tag.id == target_id:
                    break
            else:
```

```
                return [False, f"ArUco tag with ID {target_id} not found after
adjustment, available tags: {[tag.id for tag in aritags]}"]
```

```
        # 5. Angle normalization to ensure the robotic arm approaches the target
at the correct angle
        angle_normalized = self._normalize_angle_to_0_45(tag.angle_deg)
        self.get_logger().info(f"Tag ID: {tag.id}, Tag Angle:
{tag.angle_deg:.2f} -> Normalized Angle: {angle_normalized:.2f}")
```

```
        # 6. Execute grasping action
        self._grasp(tag.pose[0],
                    tag.pose[1],
                    tag.pose[2],
                    grasp_pitch=self.grasp_offset[3],
                    joint5_angle=int(angle_normalized))
```

```
        # 7. Optional: automatically back up a distance after grasping
        if self.enable_auto_back:
            self.move_by_odom(direction='backward',
distance=self.auto_back_dist)
```

```
        return [True, f"Grasped ArUco tag with ID {target_id} successfully"]
```

Описание основной логики:

1. Контур регулирования: применяется стратегия «наблюдение — перемещение — повторное наблюдение». Сначала визуально определяется, находится ли цель в диапазоне захвата; если она вне диапазона, шасси перемещается, затем снимок делается заново для уточнения позы — так устраняются накопленные ошибки.
2. Выравнивание по координатам: `waste_grasp_distance` задаёт относительный диапазон координат, в котором манипулятору удобно выполнять захват. Программа автоматически вычисляет разницу и управляет шасси для компенсации.
3. Подбор позы: угол поворота маркера обрабатывается функцией `_normalize_angle_to_0_45`, чтобы манипулятор при захвате был параллелен ребру блока — это повышает вероятность успеха.

Сервис обнаружения кода Aritag

```
$HOME/M3Pro_ws/src/multi_brains_pre/multi_brains_pre/common_service.py
```

```
from dt_apriltags import Detector
self.aritag_detector = Detector(searchpath=['apriltags'],
                    families='tag36h11',
                    nthreads=2,
                    quad_decimate=2.0,
                    quad_sigma=0.0,
                    refine_edges=1,
                    decode_sharpening=self.apriltag_size,
                    debug=0)
        # AprilTag detection service
        self.apriltag_service =
self.create_service(GetAprilTag,'/get_apriltag_detections',self.detect_apriltags
_callback)
    def detect_apriltags_callback(self, request:GetAprilTag.Request,
response:GetAprilTag.Response):
```

```
        from apriltag_localization.msg import AprilTagDetection
        if self.latest_image is None:
            error_msg = 'No images are currently available. Please check if your
camera is working properly.'
            response.success = False
            response.message = error_msg
            self.get_logger().warn(error_msg)
            return response
        try:
            gray_image = cv2.cvtColor(self.latest_image, cv2.COLOR_BGR2GRAY)
            tags: list = self.aritag_detector.detect(gray_image,
estimate_tag_pose=False, camera_params=None, tag_size=self.apriltag_size)
            response.success = True
            response.message = f'Detected {len(tags)} tags'
            for tag in tags:
                tag_info = AprilTagDetection()
                tag_info.id = tag.tag_id
                tag_info.centre.x = float(tag.center[0])
                tag_info.centre.y = float(tag.center[1])
                for j in range(4):
                    tag_info.corners[j].x = float(tag.corners[j][0])
                    tag_info.corners[j].y = float(tag.corners[j][1])
                response.detections.append(tag_info)
```

```
        except Exception as e:
            response.success = False
            response.message = f'AprilTag detection failed: {str(e)}'
            self.get_logger().error(f'AprilTag detection failed: {str(e)}')
```

```
        return response
```

# 5. Настройка параметров

## 5.1 Регулировка размера кода Aritag

Путь к файлу параметров:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

Сервис обнаружения кода Aritag по умолчанию ищет маркеры со стороной 0,02 метра. Если вы используете маркер другого размера, измените параметр в файле конфигурации.

```
...
common_service:
  ros__parameters:
    apriltag_size: 0.02  #Modify to actual tag code size
...
```

## 5.2 Регулировка позы обнаружения и смещения захвата

При обнаружении маркеров манипулятор переводится в «позу обнаружения» и разделяет параметры `waste_detect_pose` и `waste_grasp_distance` с примером сортировки мусора. Как отрегулировать позу обнаружения и дистанцию захвата, рассказывается в руководстве [OpenClaw: сортировка мусора].

Регулировка смещения захвата

Расчёт точки захвата для блока с машинным кодом выполняется по центральной точке плоскости кода; смещения (offset) разделяются с примером [OpenClaw: отслеживание и захват манипулятором].

![рисунок](assets/img_30313bb3467e7f87.png)

```
mcp_service:
  ros__parameters:
    #action_controller——Arm
    GraspKeepPose: [90,125,3,0,90,140]         #Robotic arm grasp keep pose, 140
is gripper open/close angle, 0-180, larger value means tighter grip
    grasp_offset: [0.015,0.015,-0.03,2.0]      # Grasp offset x,y,z, grasp angle
    auto_back_dist: 0.13                       # Auto back distance, unit:
meters, auto back after grasp/place to avoid collision and entering costmap禁区
```

```
    #auto back
    enable_auto_back: True          # Whether to enable auto backward function
```

**Важно:**

Функция автоназада `enable_auto_back` после захвата предусмотрена для того, чтобы при совместной работе с навигацией избежать столкновений с краями карты. Если нужно отключить автоназад, задайте в файле параметров `enable_auto_back` значение `False`.

Описание параметра grasp_offset:

Формат параметра `grasp_offset`: ``[смещение x, смещение y, смещение z, угол захвата]``; значение по умолчанию — ``[0.015, 0.015, -0.03, 2.0]``.

Принципы регулировки:

1. Смещение по оси X (вперёд/назад): положительное значение — точка захвата вперёд (от тела робота); отрицательное — точка захвата назад (к телу робота).
2. Смещение по оси Y (влево/вправо): положительное значение — точка захвата влево (в левую сторону от направления движения робота вперёд); отрицательное — точка захвата вправо (в правую сторону).
3. Смещение по оси Z (вверх/вниз): положительное значение — точка захвата вверх; отрицательное — вниз. Применяется, когда захват получается слишком высоким или низким; обычно компенсирует разницу высот между захватом и поверхностью объекта.
4. Угол захвата (угол поворота захвата): единица измерения — радианы (rad). Применяется, когда нужно захватить объект под определённым углом; менять не рекомендуется.

Шаги регулировки:

1. Выполните операцию захвата и запишите направление отклонения между фактическим и идеальным положением захвата.
2. Определите направление и знак корректировки по принципу правой системы координат.
3. Измените соответствующий параметр смещения в `common.yaml` — изменения вступают в силу сразу после сохранения.
4. Перезапустите сервис MCP, чтобы применить параметры:

```
ros2 launch m3pro_bringup mcp_service.launch.py
```

Пример:

- Ситуация: при захвате оранжевого блока манипулятор всегда оказывается примерно на 1 см правее.
- Анализ: направление по оси Y — вправо, нужна компенсация в положительном направлении (влево).
- Регулировка: измените значение `y` в `grasp_offset` с 0.015 на 0.025.
- Проверка: повторите захват и наблюдайте, улучшился ли результат.

Правая система координат

![рисунок](assets/img_4a69979055b075df.png)

Ориентация системы координат транспортного средства

![рисунок](assets/img_8ece36a62d40e6f1.png)
