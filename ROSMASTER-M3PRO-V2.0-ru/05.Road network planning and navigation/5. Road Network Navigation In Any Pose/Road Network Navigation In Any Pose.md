# Навигация по дорожной сети в произвольную позу

1. Содержание курса

2. Предварительные требования

3. Навигация по дорожной сети в произвольную позу

3.1 Пример применения

4. Анализ исходного кода

4.1 Анализ route_bridge.py

## 1. Содержание курса

На основе навигации между путевыми точками в сочетании с функцией планирования навигации по дорожной сети — реализовать навигацию в произвольную позу.

**Примечание.** Когда route_server из navigation2 выполняет навигацию по дорожной сети, возможна только навигация в фиксированную позу: после прибытия к целевой путевой точке робот всегда смотрит в направлении ребра дорожной сети. В реальных приложениях часто нужно, чтобы робот после прибытия к целевой точке разворачивался в заданную позу (pose) для выполнения конкретной задачи. Планирование навигации по дорожной сети мы используем только как промежуточный глобальный путь.

## 2. Предварительные требования

Запустите агент microROS и подключитесь к шасси следующей командой:

```
sh start_agent.sh
```

![рисунок](assets/img_921dc68b96a965ee.png)

Запустите контейнер дорожной сети:

```
roadnet start
```

Откройте терминал на хост-машине и запустите узел объединения данных лидара и объединение одометрии на транспортном средстве (пользователям PI5 нужно запускать в контейнере `m3pro container`):

```
ros2 launch m3pro_bringup car_base.launch.py
```

Запустите узел планирования навигации по дорожной сети (внутри контейнера roadnet):

```
roadnet bash
```

```
ros2 launch road_net_route roadnet_nav2.launch.py
rviz_config_file:=/root/volumes/code_ws/src/road_net_route/rviz/nav2_relocaton.rviz
```

![рисунок](assets/img_f4b9c6d7808685b0.png)

## 3. Навигация по дорожной сети в произвольную позу

Здесь навигация по дорожной сети выполняется публикацией сообщения в топик `/road_net_nav` из терминала. Этот топик принимает целевую позу `PoseStamped`:: робот движется по дорожной сети до окрестности целевой позы, а затем точно выставляется в целевую позу. Формат публикации в топик приведён ниже:

```
ros2 topic pub -1 /road_net_nav geometry_msgs/PoseStamped "{
    pose: {
      position: {x: xx, y: xx, z: 0.0},
      orientation: {x: 0.0, y: 0.0, z: xx, w: xx}
  }
}"
```

**Примечание.** Поза состоит из положения и ориентации. Для наземных мобильных роботов положение включает только плоскостные координаты x, y, а ориентация — только вращение вокруг собственной оси z. В позе:

`position: {x: xx, y: xx, z: 0.0}` — информация о положении;
`orientation: {x: 0.0, y: 0.0, z: xx, w: xx}` — вращение робота, заданное кватернионом.

### 3.1 Пример применения

Допустим, нужно, чтобы транспортное средство-робот двигалось только по дорожной сети, а затем перешло к позиции над путевой точкой 8 на карте с заданной ориентацией (направление ориентации показано стрелкой). Сначала нужно узнать координаты этой точки позы в глобальной карте.

![рисунок](assets/img_ed64c5e292a8a1ca.png)

Сначала переместите робота в целевую позу:

![рисунок](assets/img_7675517d998d35f3.png)

Используйте следующую команду, чтобы получить текущие координаты робота на карте:

```
ros2 run tf2_ros tf2_echo map base_footprint
```

![рисунок](assets/img_c70fb3c3181fb3ab.png)

`Translation` и `Rotation` — это поза транспортного средства-робота в глобальной карте.

Затем верните робота в исходную позицию и опубликуйте целевую позу в терминале:

```
ros2 topic pub -1 /road_net_nav geometry_msgs/PoseStamped "{
  header: {frame_id: 'map'},
    pose: {
      position: {x: 2.383, y: -1.352, z: 0.0},
      orientation: {x: 0.0, y: 0.0, z: -0.052, w: 0.999}
  }
}"
```

![рисунок](assets/img_3d714eaad9b6b645.png)

После этого транспортное средство-робот сначала проедет по дорожной сети к путевой точке рядом с целевой точкой:

![рисунок](assets/img_81e781d650c23395.png)

Наконец, оно выставится в целевую позу, а в терминале появится сообщение `navigation task completed`.

![рисунок](assets/img_b567fea73b65cb9a.png)

![рисунок](assets/img_a1ac27633c8bb50c.png)

## 4. Анализ исходного кода

Путь к исходному коду реализации:

```
$HOME/M3Pro_ws/RoadNetwork/volumes/code_ws/src/road_net_route/road_net_route/route_bridge.py
```

### 4.1 Анализ route_bridge.py

В функции инициализации класса Route_Bridge создаётся подписчик (subscriber) на топик `road_net_nav`, который принимает данные `PoseStamped` из топика `road_net_nav` (формат: `[start_id, goal_id]`) и напрямую вызывает `getAndTrackRoute` для запуска навигации по дорожной сети:

```
self.road_net_nav_sub= self.create_subscription(PoseStamped, "road_net_nav",
self.nav_callback, 10)
```

`PoseStamped` — тип сообщения, содержащий информацию о целевом положении и ориентации.

`"road_net_nav"` — имя топика, через которое выдаются целевые позы для навигации.

`self.nav_callback` — функция обратного вызова, обрабатывающая основную логику команд навигации.

`10` — размер очереди сообщений. Если обработка обратного вызова медленная, кэшируется до 10 сообщений, чтобы избежать их потери.

Шаг 1. Получение текущей позы робота (преобразование TF): с помощью `Buffer` и `TransformListener` из `tf2_ros` получаем преобразование координат из системы координат робота (`base_footprint`) в глобальную систему координат карты (`map`) — так получается текущая поза робота на карте.

Шаг 2. Формирование текущей позы робота: результат преобразования TF (смещение + поворот) оборачивается в позу типа `PoseStamped` `start_pose`, которая служит начальной позой для навигации.

Шаг 3. Преобразование позы в идентификатор путевой точки дорожной сети — основная логика преобразования для навигации по дорожной сети:

- Вызывается метод `__find_nearest_node`, который сопоставляет и начальную, и целевую позу с ближайшим идентификатором узла дорожной сети (поиск ближайшего соседа через KDTree).

- Вызывается интерфейс `getAndTrackRoute` у `BasicNavigator`, в который передаются идентификатор начального узла и идентификатор конечного узла — так запускается навигация по узлам дорожной сети.

Шаг 4. Финальная корректировка позы: навигация по дорожной сети гарантирует только прибытие робота к путевой точке рядом с целевой позой. Для точного выставления в целевую позу используется интерфейс `goToPose`.

```
    def nav_callback(self, msg:PoseStamped):
        ''' 任意位姿路网导航回调函数Arbitrary Pose Road Network Navigation Callback Function'''
```

```
        transform = self.tf_buffer.lookup_transform("map", "base_footprint",
rclpy.time.Time(),rclpy.duration.Duration(seconds=5.0))
        if transform is None:
            self.get_logger().info(Fore.RED+"Failed to get TF transform "+Fore.RESET)
            return
        else:
            start_pose = PoseStamped()
            start_pose.header = transform.header
            start_pose.pose.position.x = transform.transform.translation.x
            start_pose.pose.position.y = transform.transform.translation.y
            start_pose.pose.orientation = transform.transform.rotation
            self.get_logger().info(Fore.CYAN + f"current:
{transform.transform.translation}"+Fore.RESET)
```

```
            if self.replace2id:
                nearest_start_node_id, nearest_start_distance =
self.__find_nearest_node(start_pose.pose.position.x, start_pose.pose.position.y)
                nearest_goal_node_id, nearest_goal_distance =
self.__find_nearest_node(msg.pose.position.x, msg.pose.position.y)
                self.get_logger().info(Fore.CYAN + f"nearest_start_node_id:
{nearest_start_node_id}, distance:{nearest_start_distance}"
                                       f"\nnearest_goal_node_id:{nearest_goal_node_id},
distance:{nearest_goal_distance}"
                                       +Fore.RESET)
                route_tracking_task =
self.navigator.getAndTrackRoute(start=nearest_start_node_id,goal=nearest_goal_node_id)
```

```
            else:
                route_tracking_task =
self.navigator.getAndTrackRoute(start=start_pose,goal=msg,use_start=False)
            task_canceled = False
            last_feedback = None
            follow_path_task = RunningTask.NONE
            while not self.navigator.isTaskComplete(task=route_tracking_task):
                feedback = self.navigator.getFeedback(task=route_tracking_task)
                while feedback is not None:
                    if not last_feedback or (feedback.last_node_id !=
last_feedback.last_node_id or feedback.next_node_id != last_feedback.next_node_id):
                        self.get_logger().info('Passed node ' + str(feedback.last_node_id) +
                            ' to next node ' + str(feedback.next_node_id) +
                            ' along edge ' + str(feedback.current_edge_id) + '.')
                    last_feedback = feedback
                    if feedback.rerouted:  # or follow_path_task == RunningTask.None
                        self.get_logger().info('Passing new route to controller!')
                        follow_path_task = self.navigator.followPath(feedback.path)
                    feedback = self.navigator.getFeedback(task=route_tracking_task)
                if self.navigator.isTaskComplete(task=follow_path_task):
                    self.get_logger().info('Controller or waypoint follower server completed
its task!')
                    self.navigator.cancelTask()
                    task_canceled = True
            while not self.navigator.isTaskComplete(task=follow_path_task) and not
task_canceled:
                time.sleep(0.1)
```

```
            result = self.navigator.getResult()
            if result == TaskResult.SUCCEEDED:
                if self.__adjust_pose(msg):
                    self.get_logger().info(Fore.GREEN+"navigation task
completed."+Fore.RESET)
                    self.action_feedback_pub.publish(String(data="road_net_nav_succeeded"))
            elif result == TaskResult.CANCELED:
                self.get_logger().info(Fore.YELLOW+"navigation task canceled."+Fore.RESET)
            elif result == TaskResult.FAILED:
                self.get_logger().info(Fore.RED+"navigation task failed."+Fore.RESET)
                self.action_feedback_pub.publish(String(data="road_net_nav_failed"))
            else:
                self.get_logger().info(Fore.RED+"navigation task failed."+Fore.RESET)
                self.action_feedback_pub.publish(String(data="road_net_nav_failed"))
```

```
    def __adjust_pose(self,final_pose)->bool:
        '''调整到目标姿态Adjust to target posture'''
        self.get_logger().info("adjusting final orientation...")
        final_orientation_task = self.navigator.goToPose(final_pose)
        while not self.navigator.isTaskComplete(task=final_orientation_task):
            time.sleep(0.1)
```

```
        orientation_result = self.navigator.getResult()
        if orientation_result == TaskResult.SUCCEEDED:
            return True
```

```
        else:
            self.get_logger().info("final orientation adjustment failed.")
            return False
```

```
    def __find_nearest_node(self, x, y):
        '''使用KDTree查找最近节点Use KDTree to find the nearest node'''
        distance, index = self.tree.query([x, y])
        nearest_node_id = self.node_ids[index]
        return nearest_node_id, distance
```

Метод `__load_roadnet_nodes` используется при инициализации программы: он разбирает файл дорожной сети в формате GeoJSON, извлекает узлы типа `Point` (топологические узлы дорожной сети), сохраняет координаты и идентификаторы узлов и строит индекс `KDTree`.

```
def __load_roadnet_nodes(self):
    '''加载路网节点用于KDTree搜索Load road network nodes for KDTree search'''
    with open(self.road_net_file, 'r') as f:
        data = json.load(f)
```

```
    self.node_coords = []   # [[x, y], ...]
    self.node_ids = []      # Corresponding node IDs
```

```
    for feat in data['features']:
        if feat['geometry']['type'] == 'Point':
            x, y = feat['geometry']['coordinates']
            self.node_coords.append([x, y])
            self.node_ids.append(feat['properties'].get("id", None))
```

```
    self.tree = KDTree(self.node_coords)
    self.get_logger().info(f"Loaded {len(self.node_coords)} nodes into KDTree")
```
