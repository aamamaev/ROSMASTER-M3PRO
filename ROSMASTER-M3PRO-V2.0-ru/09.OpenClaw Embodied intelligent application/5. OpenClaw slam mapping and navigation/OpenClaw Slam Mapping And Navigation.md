# OpenClaw: построение карты SLAM и навигация

**OpenClaw: построение карты SLAM и навигация**

1. Содержание курса
   - Цели обучения
2. Подготовка
3. Запись файла построения карты
4. Умная навигация OpenClaw
5. Разбор исходного кода
   - 5.1 Navigation — функция навигации
   - 5.2 PreciseAdjustPosition — точная корректировка позиции
6. Настройка параметров
   - 6.1 Параметры переключения режимов навигации
   - 6.2 Параметры PID точной корректировки

# 1. Содержание курса

## Цели обучения

Научиться использовать инструмент RecordMapLocation для записи файла построения карты и установления соответствия между названиями мест и координатами; понять логику переключения между навигацией по дорожной сети и обычной навигацией (Nav2); освоить принцип управления PID и метод настройки параметров PreciseAdjustPosition; понять, как визуальная релокализация (ArUco-маркер) повышает точность навигации.

# 2. Подготовка

[!IMPORTANT]

Для навигации под управлением OpenClaw сначала нужно построить сетчатую карту, карту поз и размеченный файл дорожной сети. Подробности приведены в руководстве [Road Network Planning Navigation - Building Pose Maps and Road Network Annotation]. Если нужна функция визуальной релокализации, на карте также следует разметить глобальные позиции маркеров ArUco. Подробные действия описаны в руководстве [Lidar - Pose Constraint Combined with Visual Relocalization Navigation] или [OpenClaw Open Transfer Sandbox Map - Visual Relocalization Markers].

Запустите контейнер дорожной сети:

```
roadnet start
```

Запустите агент шасси MicroROS (если он уже запущен, повторно запускать не нужно):

```
sh start_agent.sh
```

![рисунок](assets/img_f7bbd68f5b5b9eb1.png)

Запустите узлы одометрии, tf, вспомогательного управления манипулятором, камеры и т. д. Если нужно включить визуальную релокализацию, добавьте параметр запуска relocation:=True.

Запуск с релокализацией (запуск с хоста):

```
ros2 launch m3pro_bringup car_base.launch.py relocation:=True
```

Запуск навигации по дорожной сети (запуск внутри контейнера roadnet):

```
roadnet bash #enter roadnet container terminal
```

```
ros2 launch road_net_route roadnet_nav2.launch.py
rviz_config_file:=/root/volumes/code_ws/src/road_net_route/rviz/nav2_relocaton.r
viz
```

Запустите сервис MCP:

```
ros2 launch m3pro_bringup mcp_service.launch.py
```

Если нужен голосовой ответ, дополнительно запустите openclaw_bridge, иначе этот шаг можно пропустить:

```
ros2 run multi_brains_pre openclaw_bridge
```

# 3. Запись файла построения карты

[!TIP]

Записывать позиции и символы можно с помощью CLI-инструмента robot_control или просто попросив об этом OpenClaw во время взаимодействия. В демонстрации ниже в качестве примера используется CLI-инструмент для записи

файла построения карты.

| Инструмент | Параметры | Функция |
| --- | --- | --- |
| RecordMapLocation | --name , --symbol | Сохранить текущую позицию в файл построения карты |

С помощью CLI-инструмента robot_control можно записать позицию base_link машины в системе координат карты (map frame):

```
robot_control call-tool RecordMapLocation --name "Shipping Area" --symbol B
```

`--name` задаёт имя записываемой точки, `--symbol` — символ записываемой точки, чтобы OpenClaw было проще её опознавать и различать.

![рисунок](assets/img_aa4c30e1b8bd3c36.png)

Если запись прошла успешно, отображается содержимое, показанное выше. Если в файле построения карты уже есть символ с тем же именем, прежнее содержимое символа автоматически перезаписывается.

![рисунок](assets/img_39df4419517e9820.png)

Посмотрите файл построения карты map_mapping.yaml, путь к файлу:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/map_mapping.yaml
```

Откройте map_mapping.yaml — там будет только что записанная локация.

![рисунок](assets/img_1604f7f8e7383ea1.png)

# 4. Умная навигация OpenClaw

[!TIP]

Команды можно записывать в соответствии с собственными потребностями. Ниже приведён пример: выберите любой способ взаимодействия, здесь используется веб-страница WebChat.

Инструменты функции навигации

| Инструмент | Параметры | Функция |
| --- | --- | --- |
| GetMapMapping | нет | Получить соответствие всех названий мест и соответствующих им идентификаторов |
| Navigation | --location | Перейти к целевой локации по идентификатору целевой точки |

Перейдите в Shipping Area.

![рисунок](assets/img_7fb71a8d3c9ba7bf.png)

# 5. Разбор исходного кода

Путь к исходному коду

```
$HOME/M3Pro_ws/src/multi_brains_pre/multi_brains_pre/action_controller.py
```

## 5.1 Navigation — функция навигации

Описание функции: по названию целевой локации ищет соответствующие координаты в файле построения карты, затем выбирает подходящий режим навигации (обычная навигация или навигация по дорожной сети), выполняет задачу навигации и после прибытия производит точную корректировку позиции.

```
def Navigation(self, location: str) -> list[bool,str]:
    '''Use road network navigation'''
    location = location.strip("'\"")
    try:
        with open(self.map_mapping_file, 'r', encoding='utf-8') as file:
            map_data = yaml.safe_load(file) or {}
```

```
        target_data = None
        for symbol, data in map_data.items():
            if symbol == location or (isinstance(data, dict) and
data.get('name') == location):
                target_data = data
                break
        if target_data is None:
            error_info = f"The map mapping file has no coordinate record for
'{location}'."
            self.get_logger().error(error_info)
            return [False,error_info]
    except Exception as e:
        self.get_logger().error(str(e))
        return [False,str(e)]
```

```
    goal_msg = PoseStamped()
    goal_msg.header.frame_id = "map"
    goal_msg.header.stamp = self.get_clock().now().to_msg()
```

```
    position = target_data.get('position', {})
    goal_msg.pose.position.x = float(position.get('x', 0.0))
    goal_msg.pose.position.y = float(position.get('y', 0.0))
    goal_msg.pose.position.z = float(position.get('z', 0.0))
```

```
    orientation = target_data.get('orientation', {})
    goal_msg.pose.orientation.x = float(orientation.get('x', 0.0))
    goal_msg.pose.orientation.y = float(orientation.get('y', 0.0))
    goal_msg.pose.orientation.z = float(orientation.get('z', 0.0))
    goal_msg.pose.orientation.w = float(orientation.get('w', 1.0))
```

```
    #calculate distance to target
    current_pose = self._get_current_map_pose()
    if current_pose is None:
        self.get_logger().error(Fore.RED + "Failed to get current pose" +
Fore.RESET)
        return [False, "Failed to get current pose"]
    distance=math.sqrt((current_pose.transform.translation.x -
goal_msg.pose.position.x) ** 2 +
                        (current_pose.transform.translation.y -
goal_msg.pose.position.y) ** 2)
```

```
    if distance < self.nav_mode_threshold:
        #use common navigation
```

```
        if not self.nav_to_pose_client.wait_for_server(timeout_sec=10.0):
            return [False, "Nav2 action server not available"]
        goal = NavigateToPose.Goal()
        goal.pose.header.frame_id = "map"
        goal.pose.header.stamp = self.get_clock().now().to_msg()
        goal.pose.pose.position.x = float(position.get('x', 0.0))
        goal.pose.pose.position.y = float(position.get('y', 0.0))
        goal.pose.pose.position.z = float(position.get('z', 0.0))
        goal.pose.pose.orientation.x = float(orientation.get('x', 0.0))
        goal.pose.pose.orientation.y = float(orientation.get('y', 0.0))
        goal.pose.pose.orientation.z = float(orientation.get('z', 0.0))
        goal.pose.pose.orientation.w = float(orientation.get('w', 1.0))
```

```
        send_goal_future = self.nav_to_pose_client.send_goal_async(goal)
        while rclpy.ok() and not send_goal_future.done():
            time.sleep(0.1)
```

```
        if not send_goal_future.done():
            return [False, "Failed to send navigation goal"]
```

```
        goal_handle = send_goal_future.result()
        if not goal_handle.accepted:
            return [False, "Navigation goal rejected"]
```

```
        result_future = goal_handle.get_result_async()
```

```
        while rclpy.ok() and not result_future.done():
            time.sleep(0.1)
```

```
        if result_future.done():
            result = result_future.result().result
            time.sleep(3.0)#TODO: why do this? wait for camera to stabilize
after navigation
            self._control_aritag_detect(sign='enable')
            time.sleep(3.0)
            self.PreciseAdjustPosition(goal_msg)
            self._control_aritag_detect(sign='disable')# disable aritag
detection,decrease CPU usage
            return [True, "Navigation succeeded"]
        else:
            self._control_aritag_detect(sign='disable')# disable aritag
detection
            return [False, "Navigation failed"]
```

```
    else:
        #use road network navigation
        self.road_net_nav_future = Future()
        self.road_net_nav_pub.publish(goal_msg)
        while not self.road_net_nav_future.done() and rclpy.ok():
            time.sleep(0.1)
        result= self.road_net_nav_future.result()
        if result.data == "road_net_nav_succeeded":
            time.sleep(3.0)#TODO: why do this? wait for camera to stabilize
after navigation
```

```
            self._control_aritag_detect(sign='enable')#TODO: why do this?
aritag detection causes high CPU usage; enable detection only during
PreciseAdjustPosition
            time.sleep(5.0)
            self.PreciseAdjustPosition(goal_msg)
            self._control_aritag_detect(sign='disable')# disable aritag
detection,decrease CPU usage
            return [True, result.data]
        else:
            self.get_logger().warn(Fore.YELLOW+f"Navigation to '{location}'
failed "+Fore.RESET)
            self._control_aritag_detect(sign='disable')# disable aritag
detection
            return [False, result.data]
```

Описание хода выполнения:

1. Разбор целевой локации: строка локации очищается, кавычки удаляются.

2. Чтение файла построения карты: из `map_mapping.yaml` ищутся координатные данные целевой локации; поддерживается поиск по символу или по имени.

3. Построение целевой позы: найденные координатные данные преобразуются в формат сообщения `PoseStamped`.

4. Расчёт расстояния: получается текущая поза и вычисляется евклидово расстояние до целевой точки.

5. Переключение режима навигации:

Если расстояние < `nav_mode_threshold` (по умолчанию 0.8 м) — обычная навигация (Nav2); если расстояние >= `nav_mode_threshold` — навигация по дорожной сети.

6. Выполнение навигации:

Обычная навигация: вызывается action Nav2 `NavigateToPose` и ожидается завершение навигации. Навигация по дорожной сети: целевая поза публикуется в топик навигации по дорожной сети и ожидается результат.

7. Точная корректировка позиции: после завершения навигации включается обнаружение ArUco и вызывается `PreciseAdjustPosition()` для точной подстройки с точностью до сантиметров.

8. Отключение обнаружения: после точной корректировки обнаружение ArUco отключается, чтобы снизить нагрузку на процессор.

Ключевые технические моменты:

Двухрежимная навигация: на короткие расстояния используется обычная навигация Nav2, на длинные — навигация по дорожной сети; это повышает эффективность и надёжность. Визуальная релокализация: после прибытия к цели выполняется глобальная релокализация по визуальному распознаванию кодов ArUco, чтобы откалибровать ошибки одометрии и т. п. Оптимизация процессора: обнаружение ArUco включается только на этапе точной корректировки, чтобы не расходовать ресурсы процессора постоянно.

## 5.2 PreciseAdjustPosition — точная корректировка позиции

Описание функции: использует регулятор PID для точной корректировки позиции с точностью до сантиметров, обеспечивая точное достижение роботом целевых позиции и угла.

```
def PreciseAdjustPosition(self,precise_pose:PoseStamped):
    '''Precise position adjustment'''
    target_x = precise_pose.pose.position.x
```

```
    target_y = precise_pose.pose.position.y
    target_yaw = get_yaw_from_quaternion(precise_pose.pose.orientation)
```

```
    # init PID controller
    xy_kp, xy_ki, xy_kd = self.precise_adjust_xy_pid
    theta_kp, theta_ki, theta_kd = self.precise_adjust_theta_pid
    xy_integral = 0.0
    theta_integral = 0.0
    xy_prev_error = 0.0
    theta_prev_error = 0.0
```

```
    start_time = time.time()
    last_time = start_time
```

```
    consecutive_success = 0
    required_success = 5
```

```
    for attempt in range(self.precise_adjust_max_iteration):
        current_time = time.time()
        dt = current_time - last_time
        last_time = current_time
```

```
        transform=self._get_current_map_pose()
        if transform is None:
            self.get_logger().error(self.log.get_text("no_tf"))
            return False
```

```
        current_x = transform.transform.translation.x
        current_y = transform.transform.translation.y
        current_yaw = get_yaw_from_quaternion(transform.transform.rotation)
```

```
        dx = target_x - current_x
        dy = target_y - current_y
        error_x = dx * math.cos(current_yaw) + dy * math.sin(current_yaw)
        error_y = -dx * math.sin(current_yaw) + dy * math.cos(current_yaw)
        error_theta = normalize_angle(target_yaw - current_yaw)
        pos_error = math.sqrt(dx * dx + dy * dy)
```

```
        # Check whether the target has been reached
        pos_reached = pos_error < self.precise_adjust_pos_tolerance
        angle_reached = abs(error_theta) < self.precise_adjust_angle_tolerance
```

```
        if pos_reached and angle_reached:
            consecutive_success += 1
            if consecutive_success >= required_success:
                self.cmd_pub.publish(Twist())
                msg_info=self.log.get_text("sys_log_2",
pos_error=round(pos_error, 3), error_theta=round(math.degrees(error_theta)))
                self.get_logger().info(Fore.GREEN + msg_info + Fore.RESET)
                return
        else:
            consecutive_success = 0
```

```
        # PID Calculation - X Direction
        if dt > 0:
            xy_integral += error_x * dt
            xy_integral = max(-1.0, min(1.0, xy_integral))
```

```
            xy_derivative = (error_x - xy_prev_error) / dt
        else:
            xy_derivative = 0.0
```

```
        vx = xy_kp * error_x + xy_ki * xy_integral + xy_kd * xy_derivative
        vx = max(-self.precise_adjust_max_linear_vel,
min(self.precise_adjust_max_linear_vel, vx))
```

```
        # PID Calculation - Y Direction
        # Separate integral term is used for Y direction
        if dt > 0:
            vy_integral = error_y * dt
            vy_integral = max(-1.0, min(1.0, vy_integral))
            vy_derivative = (error_y - (xy_prev_error if abs(error_x) >
abs(error_y) else 0)) / dt
        else:
            vy_derivative = 0.0
        vy = xy_kp * error_y + xy_ki * vy_integral + xy_kd * vy_derivative
        vy = max(-self.precise_adjust_max_linear_vel,
min(self.precise_adjust_max_linear_vel, vy))
```

```
        # PID Calculation - Angular Direction
        if dt > 0:
            theta_integral += error_theta * dt
            theta_integral = max(-1.0, min(1.0, theta_integral))
            theta_derivative = (error_theta - theta_prev_error) / dt
        else:
            theta_derivative = 0.0
```

```
        omega = theta_kp * error_theta + theta_ki * theta_integral + theta_kd *
theta_derivative
        omega = max(-self.precise_adjust_max_angular_vel,
min(self.precise_adjust_max_angular_vel, omega))
```

```
        # When the position error is small, reduce the rotation speed to improve
stability
        if pos_error < self.precise_adjust_pos_tolerance * 2:
            omega *= 0.5
```

```
        #----------------publish twist----------
        twist = Twist()
        twist.linear.x = vx
        twist.linear.y = vy
        twist.angular.z = omega
        self.cmd_pub.publish(twist)
```

```
        # ----------update PID error-------------
        xy_prev_error = error_x
        theta_prev_error = error_theta
        time.sleep(0.1)  # 10Hz
```

```
    self.cmd_pub.publish(Twist())
    self.get_logger().warn(Fore.YELLOW +
self.log.get_text("sys_log_3")+Fore.RESET)
```

Описание хода выполнения:

1. Инициализация регулятора PID:

Из конфигурации считываются параметры Kp, Ki, Kd для PID по позиции X/Y и PID по углу; интегральная и производная составляющие инициализируются нулями.

2. Цикл корректировки (до `precise_adjust_max_iteration` итераций):

Получается текущая поза (через преобразование TF); вычисляются позиционная ошибка (dx, dy) и угловая ошибка (error_theta); ошибка в глобальной системе координат преобразуется в систему координат тела робота (error_x, error_y).

3. Проверка прибытия:

Если позиционная ошибка меньше `precise_adjust_pos_tolerance` и угловая ошибка меньше `precise_adjust_angle_tolerance`, причём это выполнено 5 раз подряд, считается, что цель достигнута, и корректировка останавливается.

4. Расчёт PID:

Направление X: вычисляются пропорциональная, интегральная и производная составляющие, на выходе — линейная скорость vx. Направление Y: отдельная интегральная составляющая, на выходе — боковая скорость vy (для меканум-шасси). Направление угла: вычисляется угловая скорость omega. Все выходы ограничены диапазоном максимальных скоростей.

Преобразование системы координат:

```
# Global coordinate system error converted to robot body coordinate system
error_x = dx * cos(current_yaw) + dy * sin(current_yaw)  # forward/backward
error_y = -dx * sin(current_yaw) + dy * cos(current_yaw) # left/right
```

# 6. Настройка параметров

Путь к файлу параметров:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

## 6.1 Параметры переключения режимов навигации

```
mcp_service:
  ros__parameters:
    # Navigation
    nav_mode_threshold: 0.8  # Navigation mode switching threshold, unit: meters
```

Описание параметров:

| Параметр | Тип | Описание | Значение по умолчанию | Рекомендация по настройке |
| --- | --- | --- | --- | --- |
| nav_mode_threshold | float | Порог расстояния переключения режима навигации (в метрах) | 0.8 | Расстояния ниже порога — обычная навигация, выше — навигация по дорожной сети |

## 6.2 Параметры PID точной корректировки

```
mcp_service:
  ros__parameters:
    # precise_adjust
    precise_adjust_xy_pid: [0.5, 0.0, 0.1]        # X/Y position PID parameters
[Kp, Ki, Kd]
    precise_adjust_theta_pid: [1.0, 0.0, 0.2]     # Angle PID parameters [Kp,
Ki, Kd]
    precise_adjust_max_linear_vel: 0.1            # Precision adjustment maximum
linear velocity, unit: m/s
    precise_adjust_max_angular_vel: 0.5           # Precision adjustment maximum
angular velocity, unit: rad/s
    precise_adjust_pos_tolerance: 0.01            # Precision adjustment
position tolerance, unit: meters
    precise_adjust_angle_tolerance: 0.05          # Precision adjustment angle
tolerance, unit: radians
    precise_adjust_max_iteration: 500             # Precision adjustment maximum
iterations
```

Подробное описание параметров:

| Параметр | Тип | Описание | Значение по умолчанию | Рекомендация по настройке |
| --- | --- | --- | --- | --- |
| precise_adjust_xy_pid[0] (Kp) | float | Пропорциональный коэффициент позиции | 0.5 | Увеличивайте для более быстрой реакции, но может появиться колебательное перерегулирование |
| precise_adjust_xy_pid[1] (Ki) | float | Интегральный коэффициент позиции | 0.0 | Служит для устранения установившейся ошибки; обычно оставляйте 0 |
| precise_adjust_xy_pid[2] (Kd) | float | Дифференциальный коэффициент позиции | 0.1 | Увеличивайте, чтобы подавить перерегулирование и повысить устойчивость |
| precise_adjust_theta_pid[0] (Kp) | float | Пропорциональный коэффициент угла | 1.0 | Управлению углом нужна более быстрая реакция, обычно Kp больше, чем для позиции |
| precise_adjust_theta_pid[1] (Ki) | float | Интегральный коэффициент угла | 0.0 | Обычно оставляйте 0 |
| precise_adjust_theta_pid[2] (Kd) | float | Дифференциальный коэффициент угла | 0.2 | Подавляет угловые колебания |
| precise_adjust_max_linear_vel | float | Максимальная линейная скорость (м/с) | 0.1 | При точной корректировке скорость должна быть небольшой, чтобы обеспечить точность |
| precise_adjust_max_angular_vel | float | Максимальная угловая скорость (рад/с) | 0.5 | Управляет скоростью поворота |
| precise_adjust_pos_tolerance | float | Допуск позиции (в метрах) | 0.01 | При этой точности (1 см) позиция считается достигнутой |
| precise_adjust_angle_tolerance | float | Допуск угла (в радианах) | 0.05 | При этой точности (около 2.86°) угол считается достигнутым |

| Параметр | Тип | Описание | Значение по умолчанию | Рекомендация по настройке |
| --- | --- | --- | --- | --- |
| precise_adjust_max_iteration | int | Максимальное число итераций | 500 | Не даёт зациклиться; 500 итераций — примерно 50 секунд |

Шаги настройки параметров PID:

1. Начальная установка: используйте параметры по умолчанию, задайте Ki = 0.

2. Настройка Kp:

Постепенно увеличивайте Kp, пока система не начнёт быстро реагировать с небольшим перерегулированием. Если появятся колебания — уменьшите Kp.

3. Настройка Kd:

Постепенно увеличивайте Kd, чтобы подавить перерегулирование и колебания. Если реакция станет медленной — уменьшите Kd.

4. Настройка Ki (необязательно):

Если есть установившаяся ошибка (постоянное отклонение в несколько миллиметров),умеренно увеличьте Ki.

Частые проблемы и решения:

| Проблема | Возможная причина | Решение |
| --- | --- | --- |
| Непрерывные колебания после достижения цели | Kp слишком велик или Kd слишком мал | Уменьшите Kp или увеличьте Kd |
| Слишком медленная корректировка | Kp слишком мал | Увеличьте Kp |
| Постоянное фиксированное смещение | Ki=0 или слишком мал | Увеличьте Ki (например, 0.01~0.05) |
| Нестабильная корректировка угла | Неразумные параметры theta_pid | Увеличьте theta_kp или theta_kd |
| Таймаут точной корректировки | Слишком маленький допуск или мало итераций | Увеличьте допуск или max_iteration |
