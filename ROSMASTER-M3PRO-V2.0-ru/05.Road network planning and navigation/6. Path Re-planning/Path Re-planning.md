# Перепланирование пути

1. Содержание курса

2. Редактирование дорожной сети

3. Запуск примера перепланирования пути

3.1 Запуск агента

4. Порог стоимости препятствий

4.1 Просмотр значений стоимости препятствий
4.2 Изменение порога запуска перепланирования

5. Анализ исходного кода

5.1 Обнаружение препятствий и стратегия перепланирования
5.2 Способ получения значения стоимости карты

## 1. Содержание курса

Базовый уровень

Запустите пример программы. На основе планирования и навигации по дорожной сети при обнаружении препятствия на проезжем пути во время движения запускается перепланирование (re-planning) для поиска нового пути в дорожной сети.

Продвинутый уровень

1. Понять способ реализации перепланирования и то, как изменять стратегию перепланирования (стратегия не единственная и может быть реализована в соответствии с вашими потребностями).

2. Настроить порог обнаружения препятствий на основе полученного значения стоимости.

## 2. Редактирование дорожной сети

Чтобы продемонстрировать функцию перепланирования, добавим в пример дорожной сети из предыдущего урока несколько рёбер. Операции загрузки и редактирования дорожной сети описаны в разделе «03 — Разметка дорожной сети: загрузка и изменение описания дорожной сети».

![рисунок](assets/img_efe8669202be80ec.png)

Например, добавим двустороннее ребро между путевыми точками 1 и 6.

![рисунок](assets/img_1cfaa0c5100f4d8f.png)

Все операции фиксируются в терминале.

![рисунок](assets/img_423cc7230f0beb55.png)

Затем сохраните файл.

![рисунок](assets/img_b1974f0a8ffaa8c7.png)

## 3. Запуск примера перепланирования пути

### 3.1 Запуск агента

Запустите агент microROS и подключитесь к шасси следующей командой:

```
sh start_agent.sh
```

![рисунок](assets/img_921dc68b96a965ee.png)

Запустите контейнер дорожной сети

```
roadnet start
```

Откройте терминал на хост-машине и запустите узел объединения данных лидара и объединение одометрии (пользователям PI5 нужно запускать в контейнере `m3pro container`)

```
ros2 launch m3pro_bringup car_base.launch.py
```

Запустите узел планирования маршрута и навигации по дорожной сети (внутри контейнера roadnet)

```
roadnet bash
```

```
ros2 launch road_net_route roadnet_nav2.launch.py
rviz_config_file:=/root/volumes/code_ws/src/road_net_route/rviz/nav2_relocaton.rviz
```

![рисунок](assets/img_1160ae08f0de6126.png)

Сценарий тестирования здесь следующий: проехать по дорожной сети от путевой точки 8 к путевой точке 6, затем поставить препятствие на спланированный путь, чтобы запустить стратегию перепланирования

```
ros2 topic pub -1 /road_net_nav_id std_msgs/msg/Int16MultiArray "{data: [8, 6]}"
```

![рисунок](assets/img_640dde4aca300552.png)

Здесь видно, что в терминале появляется предупреждение о препятствии на пути, после чего запускается перепланирование.

![рисунок](assets/img_8a54afa3b641c493.png)

Здесь после обнаружения препятствия на пути становится ясно, что путь непроходим, и робот откатывается назад к ранее пройденной путевой точке 8.

![рисунок](assets/img_1c23cc0684945038.png)

Затем из путевой точки 8 снова пытаемся спланировать проходимый путь и добраться до целевой путевой точки 6.

![рисунок](assets/img_3547e03102f73fab.png)

## 4. Порог стоимости препятствий

Обнаружение препятствий на пути определяется по значению стоимости на глобальном пути и количеству точек с высокой стоимостью на глобальном пути. Порог запуска перепланирования можно задать самостоятельно.

**Примечание.** Порог обнаружения препятствий обычно устанавливают равным значению по умолчанию из заводской прошивки!!!

Если есть особые требования сценария, можно воспользоваться этой частью руководства и настроить порог запуска перепланирования.

Стоимость (cost) — это значение, которым в карте стоимости (costmap) обозначается занятая препятствием область. Чем ближе к препятствию, тем выше значение стоимости.

### 4.1 Просмотр значений стоимости препятствий

Нажмите инструмент Publish Point, затем щёлкните левой кнопкой мыши по месту на карте, стоимость которого нужно посмотреть.

![рисунок](assets/img_2beae422a3b478d3.png)

Видно, что в областях без препятствий значение стоимости равно 0, а в центре препятствия оно составляет 99–100.

![рисунок](assets/img_b223d1ba5c783dcd.png)

### 4.2 Изменение порога запуска перепланирования

Путь к файлу конфигурации:

```
$HOME/M3Pro_ws/RoadNetwork/volumes/code_ws/src/road_net_route/config/nav2_roadnet.yaml
```

Найдите в файле конфигурации параметры узла route_bridge: `COST_THRESHOLD` и `PATH_OBSTACLES_THRESHOLD` вместе определяют порог запуска.

```
route_bridge:
  ros__parameters:
    roadnet_file: '/root/map/map.geojson'
    COST_THRESHOLD: 60
    replace2id: True
    PATH_OBSTACLES_THRESHOLD: 5
```

Логика обнаружения препятствий подробно описана ниже:

Глобальный путь, спланированный функцией дорожной сети, имеет тип сообщения `nav_msgs/msg/Path` в ROS и состоит из нескольких точек позы. При выполнении навигации по дорожной сети для всех точек позы на глобальном пути проверяется, нет ли у них высокого значения стоимости в глобальной карте стоимости.

Если значение стоимости точки позы на пути превышает `COST_THRESHOLD`, эта точка

помечается как точка позы с высокой стоимостью. Наконец, подсчитывается, сколько точек позы на глобальном пути имеют высокую стоимость.

Если общее число точек позы с высокой стоимостью превышает `PATH_OBSTACLES_THRESHOLD`, путь считается непроходимым, и требуется перепланирование.

**Совет.** Если обнаружение препятствий недостаточно чувствительно, увеличьте `COST_THRESHOLD` и `PATH_OBSTACLES_THRESHOLD`. Если оно слишком чувствительно — уменьшите оба значения или настройте радиус раздувания препятствий (об изменении радиуса раздувания препятствий см. раздел «04 — Планирование и навигация по дорожной сети», 4.1 «Отладка контроллера навигации»).

![рисунок](assets/img_4b8cc2bd4422cc2b.png)

## 5. Анализ исходного кода

Путь к исходному коду реализации:

```
$HOME/M3Pro_ws/RoadNetwork/volumes/code_ws/src/road_net_route/road_net_route/route_bridge.py
```

### 5.1 Обнаружение препятствий и стратегия перепланирования

Перебираются все точки позы глобального пути: через глобальную карту стоимости проверяется, есть ли на пути препятствия выше порога, и возвращается логическое значение, указывающее, перекрыт ли путь.

Перевод мировых координат в координаты карты: вызывается метод `worldToMapValidated` карты стоимости, который преобразует мировые координаты `(wx, wy)` в координаты сетки `(mx, my)` карты стоимости (карта стоимости — это двумерная сетчатая карта, каждая ячейка соответствует значению стоимости).

Проверка корректности координат: если преобразованные координаты сетки равны `None`, точка пути находится вне области глобальной карты стоимости — выводится предупреждение в журнал, и эта точка пропускается.

Параметры: `path:Path` → тип сообщения `nav_msgs/msg/Path` в ROS2, хранит глобальный

путь робота и содержит серию точек позы (`poses`). Возвращаемое значение: `bool` → `True` означает, что число препятствий на пути превышает порог, `False` — что путь проходим.

```
def __check_path_obstacles(self, path:Path)->bool:
    """Check for obstacles on the global path."""
    pose_array=[]
    for pose in path.poses:
        wx=pose.pose.position.x
        wy=pose.pose.position.y
```

```
        mx, my = self.global_costmap.worldToMapValidated(wx,wy )
        if mx is None or my is None:
            self.get_logger().warn(f"Path point ({wx}, {wy}) is outside global costmap")
            continue
```

```
        cost = self.global_costmap.getCostXY(int(mx),int(my))
```

```
        if cost > self.COST_THRESHOLD:
            pose_array.append(pose)
    if len(pose_array) >self.PATH_OBSTACLES_THRESHOLD:
        self.get_logger().info(f"Path contains {len(pose_array)} potential obstacles.")
        return True
    return False
```

Обнаружив препятствия на глобальном пути, дайте роботу откатиться назад к предыдущей путевой точке и перепланировать путь.

```
def __reroute_strategy_1(self,last_id):
    '''Replanning Strategy 1: Go back to the previous waypoint and replan the drivable
path.'''
    navigator= BasicNavigator()
    goal_x,goal_y=self.__get_node_coordinates(last_id)
    if goal_x is not None and goal_y is not None:
        goal_pose = PoseStamped()
        goal_pose.header.frame_id = "map"
        goal_pose.pose.position.x = goal_x
        goal_pose.pose.position.y = goal_y
        back_lastid = navigator.goToPose(goal_pose)
        while not navigator.isTaskComplete(task=back_lastid):
            time.sleep(0.1)
        if navigator.getResult() == TaskResult.SUCCEEDED:
            self.get_logger().info("back to last id  success.")
        else:
            self.get_logger().info("back to last id  failed.")
```

Функции `handle_id_navigation` и `handle_pose_navigation` — основной код, отвечающий за планирование и навигацию по дорожной сети.

и навигацию по дорожной сети. В этих двух функциях следующие части содержат логику обнаружения путей и запуска перепланирования.

Когда путь обнаружен как непроходимый, вызывается стратегия перепланирования 1: робот откатывается назад к предыдущей путевой точке (координаты, соответствующие `last_node_id`). Основная логика этого метода уже пояснена: инициализация навигатора → получение координат `last_node_id` → отправка задачи навигации «откатиться к этой путевой точке» → ожидание завершения задачи и вывод результата. Робот выводится из текущей зоны препятствия к безопасной заданной путевой точке, обеспечивая надёжную отправную точку для последующего перепланирования пути.

Полный поток выглядит так:

1. Робот обычно выполняет слежение за путём, получая обратную связь навигации в реальном времени.

2. Проверяется, есть ли препятствия в пути (данные `feedback`):

- Препятствий нет: продолжаем выполнять исходный путь, обработка не нужна.

- Препятствия есть: запускается логика перепланирования.

3. Робот откатывается назад к предыдущей безопасной путевой точке (`last_node_id`).

4. Используя эту путевую точку как отправную, заново планируется путь к целевой путевой точке (`goal_id`).

5. Получается обратная связь по новому пути, и робот продолжает движение, следуя за новым путём.

```
if feedback is not None and self.__check_path_obstacles(feedback.path):
    self.__reroute_strategy_1(last_node_id)
    route_task = self.navigator.getAndTrackRoute(last_node_id, goal_id)
    feedback = self.navigator.getFeedback(task=route_task)
    follow_path_task = self.navigator.followPath(feedback.path)
```

```
    def handle_id_navigation(self, start_id:int, goal_id:int):
        '''Road network ID navigation'''
```

```
        route_task = self.navigator.getAndTrackRoute(start_id, goal_id)
        feedback=None
        follow_path_task=RunningTask.NONE
        last_feedback = None
        last_node_id =999
        while not self.navigator.isTaskComplete(task=route_task):
            feedback = self.navigator.getFeedback(task=route_task)
            if feedback is not None and self.__check_path_obstacles(feedback.path):
                self.__reroute_strategy_1(last_node_id)
                route_task = self.navigator.getAndTrackRoute(last_node_id, goal_id)
                feedback = self.navigator.getFeedback(task=route_task)
                follow_path_task = self.navigator.followPath(feedback.path)
            while feedback is not None:
                if  last_feedback is not None and (feedback.last_node_id !=
last_feedback.last_node_id or feedback.next_node_id != last_feedback.next_node_id):
                    self.get_logger().info(f'id:{feedback.last_node_id} ------> id:
{feedback.next_node_id} edge:{feedback.current_edge_id}')
                last_feedback = feedback
```

```
                last_node_id=feedback.last_node_id
                if feedback.rerouted :
                    self.get_logger().info('reroute a new path to follow!')
                    follow_path_task = self.navigator.followPath(feedback.path)
                feedback = self.navigator.getFeedback(task=route_task)
```

```
            if self.navigator.isTaskComplete(task=follow_path_task):
                print(follow_path_task)
                self.get_logger().info('Controller completed its task!')
                if follow_path_task != RunningTask.NONE :
                    self.navigator.cancelTask()
```

```
        result = self.navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            self.get_logger().info(Fore.GREEN+"navigation task completed."+Fore.RESET)
            self.action_feedback_pub.publish(String(data="road_net_nav_succeeded"))
        elif result == TaskResult.CANCELED:
            self.get_logger().warn("Navigation task canceled.")
        elif result == TaskResult.FAILED:
            self.get_logger().error("Navigation task failed.")
            self.action_feedback_pub.publish(String(data="road_net_nav_failed"))
```

```
    def handle_pose_navigation(self, goal_pose:PoseStamped):
        '''Arbitrary pose navigation'''
        transform = self.tf_buffer.lookup_transform("map", "base_footprint",
rclpy.time.Time(),rclpy.duration.Duration(seconds=5.0))
        if transform is None:
            self.get_logger().info(Fore.RED+"Failed to get TF transform "+Fore.RESET)
            return
```

```
        else:
            start_pose = PoseStamped()
            start_pose.header = transform.header
            start_pose.pose.position.x = transform.transform.translation.x
            start_pose.pose.position.y = transform.transform.translation.y
            start_pose.pose.orientation = transform.transform.rotation
            self.get_logger().info(Fore.CYAN + f"current:
{transform.transform.translation}"+Fore.RESET)
            nearest_start_node_id, nearest_start_distance =
self.__find_nearest_node(start_pose.pose.position.x, start_pose.pose.position.y)
            nearest_goal_node_id, nearest_goal_distance =
self.__find_nearest_node(goal_pose.pose.position.x, goal_pose.pose.position.y)
            if self.replace2id:
                self.get_logger().info(Fore.CYAN + f"nearest_start_node_id:
{nearest_start_node_id}, distance:{nearest_start_distance}"
                                    f"\nnearest_goal_node_id:{nearest_goal_node_id},
distance:{nearest_goal_distance}"+Fore.RESET)
                route_task =
self.navigator.getAndTrackRoute(start=nearest_start_node_id,goal=nearest_goal_node_id)
            else:
                route_task =
self.navigator.getAndTrackRoute(start=start_pose,goal=goal_pose,use_start=True)
```

```
            feedback=None
            follow_path_task=RunningTask.NONE
            last_feedback = None
            last_node_id =999
            while not self.navigator.isTaskComplete(task=route_task):
                feedback = self.navigator.getFeedback(task=route_task)
                if feedback is not None and self.__check_path_obstacles(feedback.path):
                    self.__reroute_strategy_1(last_node_id)
                    route_task = self.navigator.getAndTrackRoute(last_node_id,
nearest_goal_node_id)
                    feedback = self.navigator.getFeedback(task=route_task)
                    follow_path_task = self.navigator.followPath(feedback.path)
                while feedback is not None:
                    if  last_feedback is not None and (feedback.last_node_id !=
last_feedback.last_node_id or feedback.next_node_id != last_feedback.next_node_id):
                        self.get_logger().info(f'id:{feedback.last_node_id} ------> id:
{feedback.next_node_id} edge:{feedback.current_edge_id}')
                    last_feedback = feedback
                    last_node_id=feedback.last_node_id
                    if feedback.rerouted :
                        self.get_logger().info('reroute a new path to follow!')
                        follow_path_task = self.navigator.followPath(feedback.path)
                    feedback = self.navigator.getFeedback(task=route_task)
```

```
                if self.navigator.isTaskComplete(task=follow_path_task):
                    self.get_logger().info('Controller completed its task!')
                    if follow_path_task != RunningTask.NONE :
                        self.navigator.cancelTask()
```

```
            result = self.navigator.getResult()
            if result == TaskResult.SUCCEEDED:
                if self.__adjust_pose(goal_pose):
                    self.get_logger().info(Fore.GREEN+"navigation task
completed."+Fore.RESET)
                    self.action_feedback_pub.publish(String(data="road_net_nav_succeeded"))
```

```
            elif result == TaskResult.CANCELED:
                self.get_logger().info(Fore.YELLOW+"navigation task canceled."+Fore.RESET)
```

```
            elif result == TaskResult.FAILED:
                self.get_logger().info(Fore.RED+"navigation task failed."+Fore.RESET)
                self.action_feedback_pub.publish(String(data="road_net_nav_failed"))
```

## 5.2 Способ получения значения стоимости карты

Вызовите метод `worldToMapValidated` глобальной карты стоимости, чтобы преобразовать мировые координаты `(x, y)` в координаты сетки `(mx, my)` карты стоимости.

Карта стоимости — это двумерная сетчатая карта (каждая ячейка соответствует небольшой области в реальном мире, 0.05 м × 0.05 м). `worldToMapValidated` — безопасный метод преобразования: если координаты выходят за область карты стоимости, возвращается `None`, что исключает пограничные ошибки при прямом преобразовании.

Получение значения стоимости: вызовите метод `getCostXY` карты стоимости, передав целочисленные координаты сетки (координаты сетки — дискретные целые числа, это исключает ошибки из-за вещественного ввода) — так получается значение стоимости `cost` этой ячейки.

```
    def get_costmap_value(self, msg:PointStamped):
        '''In RViz, you can click to view the cost of a point on the global cost map.'''
        x=msg.point.x
        y=msg.point.y
        mx, my = self.global_costmap.worldToMapValidated(x, y)
        if mx is None or my is None:
            self.get_logger().warn(f"Path point ({x}, {y}) is outside local costmap")
            return
        cost = self.global_costmap.getCostXY(int(mx),int(my))
        self.get_logger().info(f"clicked_point in global_costmap cost:{cost}")
```
