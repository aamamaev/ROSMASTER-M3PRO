# Навигация с визуальной релокализацией, ограниченной по позе

Навигация с визуальной релокализацией, ограниченной по позе

1. Содержание курса
   - Цели обучения
2. Предварительные требования
3. Построение сетчатой карты и карты позиций
4. Запись координат карты меток ArUco
   - 4.1 Подготовка меток ArUco
   - 4.2 Размещение меток ArUco
   - 4.3 Запуск узла записи меток
5. Запуск режима навигации с визуальной релокализацией
   - 5.1 Проверка функции релокализации
   - 5.2 Управление обнаружением меток через сервис
6. Разбор исходного кода
   - 6.1 Launch-файл узла записи меток
   - 6.2 Launch-файл навигации в режиме релокализации
   - 6.3 Структура файла aritag_relocation.yaml
   - 6.4 Принцип работы визуальной релокализации
   - 6.5 Параметры конфигурации меток
   - 6.6 Схема взаимодействия узлов

# 1. Содержание курса

Реализация навигации с визуальной релокализацией (visual relocalization) с помощью меток ArUco в сочетании с ограничением по позе.

Размещая метки ArUco в качестве пространственных якорей, при потере локализации робота или чрезмерно накопившейся ошибке визуальное обнаружение автоматически запускает релокализацию и корректирует глобальную позу робота на карте, повышая устойчивость и надёжность системы навигации.

## Цели обучения

- Освоить подготовку, развёртывание и способы записи положения меток ArUco
- Понимать принципы работы и области применения визуальной релокализации
- Научиться использовать режим навигации с ограничением по позе в сочетании с визуальной релокализацией

# 2. Предварительные требования

С помощью следующей команды запустите агент microROS и подключитесь к шасси:

```
sh start_agent.sh
```

![рисунок](assets/img_921dc68b96a965ee.png)

# 3. Построение сетчатой карты и карты позиций

Запустите узел построения карты методом SLAM:

```
ros2 launch slam_mapping slam_toolbox.launch.py
```

Управляйте перемещением робота с помощью клавиатуры или геймпада, чтобы построить карту.

![рисунок](assets/img_64fd067fe0bf2ed1.png)

Сохраните сетчатую карту (grid map):

```
ros2 launch slam_mapping save_slamtoolbox_map.launch.py
```

![рисунок](assets/img_3a8c504458fa0c12.png)

Примечание

Карта будет сохранена в каталог `$HOME/map`.

Проверка точек позиции

Отметьте вариант MarkerArray в панели Display в rviz, чтобы увидеть точки позиции карты позиций (pose map). Убедитесь, что в области карты есть достаточно точек позиции, равномерно распределённых для позиционирования при последующей навигации.

![рисунок](assets/img_8ae414d15cd68bf7.png)

Сохраните карту позиций:

```
ros2 launch slam_mapping save_slamtoolbox_map.launch.py map_type:=posegraph
```

![рисунок](assets/img_2b32f91c225ccb0f.png)

После сохранения сетчатой карты и карты позиций нажмите Ctrl+C в терминале узла построения карты, чтобы остановить построение карты.

# 4. Запись координат карты меток ArUco

## 4.1 Подготовка меток ArUco

Метки можно получить следующими способами:

- Метки из пакета карты песочницы
- Скачайте и распечатайте метки из приложенных материалов

Определите размер метки:

Измерите измерительными инструментами реальную длину стороны метки. Длина стороны меток из пакета карты песочницы составляет 0.048 м.

![рисунок](assets/img_fa8e5314bfbc7e73.png)

Измените файл конфигурации обнаружения ArUco:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

Задайте размер, равный реальному измерению. Если вы используете метки из пакета карты песочницы, заводское значение по умолчанию — 0.048, и менять его не нужно.

```
...
apriltag:                 # node name
  ros__parameters:
    image_transport: raw  # image format: "raw" or "compressed"
    family: 36h11         # tag family name: 16h5, 25h9, 36h11
    size: 0.048             # default tag edge size in meter
...
```

## 4.2 Размещение меток ArUco

Разместите метки ArUco в нужных местах на карте. Их можно разместить в любой позиции, видимой камерой: на полу, на стене или в любом другом месте.

**Важно**

**Советы по размещению:**

- Рекомендуется размещать метки вблизи точек начала или конца часто используемых маршрутов навигации, чтобы запускать релокализацию до выезда робота или после прибытия к цели.
- Не рекомендуется размещать их во время движения: когда робот движется, манипулятор может создавать механические вибрации, из-за которых кадры камеры часто трясутся, а расчёт позиции робота становится неточным.

![рисунок](assets/img_b2274061253a52a4.png)

## 4.3 Запуск узла записи меток

```
ros2 launch m3pro_bringup record_tag.launch.py
```

С помощью клавиатуры или геймпада переместите робота к метке, которую нужно записать, так, чтобы метка попала в поле зрения камеры. В поле ArUco ID панели aritag_recorder_panel введите ID метки, которую нужно записать, затем нажмите Save (перед записью убедитесь, что позиционирование робота точное).

![рисунок](assets/img_778103a26470e2e2.png)

Перед записью положения метки, если вы видите, что лазерный контур заметно отклоняется от контуров объектов среды, как на рисунке ниже, это означает ошибку позиционирования. В этом случае сначала выполните ручную релокализацию с помощью инструмента 2D Estimate и только затем записывайте положение.

![рисунок](assets/img_7ffd22ef09128078.png)

На рисунке ниже показано точное позиционирование: лазерный контур хорошо совпадает с контурами объектов среды.

![рисунок](assets/img_5494dbda16582e41.png)

Повторите описанные шаги, чтобы записать положения всех меток. Путь к файлу записи:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/aritag_relocation.yaml
```

![рисунок](assets/img_66d57116ebc196a9.png)

После записи положений меток нажмите Ctrl+C, чтобы закрыть узел записи.

# 5. Запуск режима навигации с визуальной релокализацией

```
ros2 launch M3Pro_navigation toolbox_location_nav.launch.py relocation:=True
detection_enabled:=True
```

После запуска интерфейс не отличается от обычной навигации.

![рисунок](assets/img_60ac926637024734.png)

## 5.1 Проверка функции релокализации

Вы можете вручную переместить робота (имитируя сильную ошибку одометрии или «потерю» позиционирования, как на рисунке выше).

Когда в поле зрения камеры появится метка из карты, релокализация будет запущена автоматически и скорректирует глобальное позиционирование робота на карте.

![рисунок](assets/img_347be13b30eda558.png)

## 5.2 Управление обнаружением меток через сервис

Поскольку узел обнаружения меток aritag часто нагружает ЦП, при ненадобности обнаружения его можно отключить. Узел предоставляет сервис control_detection, которым управляется, выполнять ли обнаружение меток.

Запрос состояния:

```
ros2 service call /control_detection apriltag_localization/srv/ControlDetection "{command:
0}"
```

![рисунок](assets/img_0c87d627972f0e6e.png)

Включить обнаружение:

```
ros2 service call /control_detection apriltag_localization/srv/ControlDetection "{command:
1}"
```

![рисунок](assets/img_ae7214c070b97246.png)

Отключить обнаружение (снизить нагрузку на ЦП):

```
ros2 service call /control_detection apriltag_localization/srv/ControlDetection "{command:
2}"
```

![рисунок](assets/img_14496943d3f0056c.png)

# 6. Разбор исходного кода

## 6.1 Launch-файл узла записи меток

```
$HOME/M3Pro_ws/src/m3pro_bringup/launch/record_tag.launch.py
```

```
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument,IncludeLaunchDescription, TimerAction,
ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
```

```
def generate_launch_description():
```

```
    # Step 1: Declare output file path parameter
    output_file_path_arg = DeclareLaunchArgument(
        'output_file_path',
```

```
 default_value=os.path.join(get_package_share_directory("m3pro_bringup"),"config","aritag_re
location.yaml"),
        description='Path to the output YAML file for saving AprilTag poses'
    )
```

```
    # Step 2: Declare target coordinate frame parameter
    target_frame_arg = DeclareLaunchArgument(
        'target_frame',
        default_value='map',
        description='Target coordinate frame for recording AprilTag poses'
    )
```

```
    # Step 3: Create ArUco recorder node
    apriltag_recorder_node = Node(
        package='apriltag_localization',
        executable='apriltag_recorder',
        name='apriltag_recorder',
        output='screen',
        parameters=[{
            'output_file_path': LaunchConfiguration('output_file_path'),
            'target_frame': LaunchConfiguration('target_frame'),
        }]
    )
```

```
    # Step 4: Start navigation and SLAM toolbox
    navigation_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('M3Pro_navigation'),
            'launch',
            'toolbox_location_nav.launch.py'
        )]),
        launch_arguments={
            "rviz_config": os.path.join(
                get_package_share_directory('m3pro_bringup'),
                'rviz',
                'aritag_record.rviz'
            ),
            "log_level": "info",
        }.items()
    )
```

```
    # Step 5: Enable ArUco detection service after 8 seconds delay
    call_detection_service = TimerAction(
        period=8.0,
        actions=[
            ExecuteProcess(
                cmd=['ros2', 'service', 'call', '/control_detection',
                     'apriltag_localization/srv/ControlDetection',
                     '{command: 1}'],
```

```
                output='screen'
            )
        ]
    )
```

```
    return LaunchDescription([
        output_file_path_arg,
        target_frame_arg,
        apriltag_recorder_node,
        navigation_launch,
        call_detection_service
    ])
```

Пояснение к коду:

1. Объявление параметров:

`output_file_path`: путь к файлу YAML для сохранения положений меток ArUco, по умолчанию `aritag_relocation.yaml`.

`target_frame`: целевая система координат (frame), по умолчанию `map` (система координат карты).

2. Узел apriltag_recorder:

- Назначение: слушает метки ArUco в поле зрения камеры и сохраняет их позы в системе координат карты в файл YAML.
- Вход: топик изображения камеры, преобразование координат tf.
- Выход: файл конфигурации `aritag_relocation.yaml`.

3. Блок navigation_launch:

- Запускает систему навигации SLAM toolbox, обеспечивающую точные позы робота.
- Загружает специальный файл конфигурации RViz `aritag_record.rviz`, включающий панель aritag_recorder_panel.

4. Блок call_detection_service:

- С помощью TimerAction вызывает сервис `/control_detection` с задержкой 8 секунд.
- Включает обнаружение ArUco (command: 1 — включить).

Задержка нужна, чтобы дождаться полного запуска системы перед включением обнаружения и избежать конфликта ресурсов.

## 6.2 Launch-файл навигации в режиме релокализации

```
$HOME/M3Pro_ws/src/M3Pro_navigation/launch/toolbox_location_nav.launch.py
```

Этот launch-файл — основная точка входа навигации с визуальной релокализацией: он координирует запуск шасси, локализации, навигации и других модулей. Ниже — подробный разбор:

```
def generate_launch_description():
    #Map folder and file detection
    map_folder_dir = os.path.join(os.path.expanduser('~'), 'map')
```

```
    # Declare arguments
    declared_arguments = []
    m3pronav_dir=os.path.join(get_package_share_directory('M3Pro_navigation'))
```

```
    #Map file
    declared_arguments.append(
        DeclareLaunchArgument(
            "map",
            default_value="map.yaml",
            description="map name",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "gui",
            default_value='True',
            description="if rviz is used, set to True. If False, rviz will not be
launched.",
        )
    )
    #slam_toolbox pose map file
    declared_arguments.append(
        DeclareLaunchArgument(
            "pose_map",
            default_value="map",
            description="",
        )
    )
```

```
    declared_arguments.append(
        DeclareLaunchArgument(
            'relocation',
            default_value='false'
        )
    )
```

```
    declared_arguments.append(
        DeclareLaunchArgument(
            'detection_enabled',
            default_value='false'
        )
    )
```

```
    #Navigation parameter file
    declared_arguments.append(
        DeclareLaunchArgument(
            "params_file",
            default_value= os.path.join(get_package_share_directory("M3Pro_navigation"),
"param", "yahboom_M3Pro.yaml"),
            description="Full path to param file to load",
        )
    )
```

```
    declared_arguments.append(
        DeclareLaunchArgument(
            "use_sim_time",
            default_value="False",
            description="Use simulation (Gazebo) clock if true",
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "rviz_config",
            default_value=os.path.join(m3pronav_dir,'rviz','nav2.rviz')
        )
    )
    declared_arguments.append(
        DeclareLaunchArgument(
            "log_level",
            default_value="info",
            description="log level"
        )
    )
```

```
    # Initialize Arguments
    map = LaunchConfiguration("map")
    map_dir=PathJoinSubstitution([map_folder_dir, map])
    pose_map=PathJoinSubstitution([map_folder_dir, LaunchConfiguration("pose_map")])
```

```
    params_file=LaunchConfiguration("params_file")
    use_sim_time=LaunchConfiguration("use_sim_time",default="false")
    rviz_config=LaunchConfiguration("rviz_config")
    log_level=LaunchConfiguration("log_level")
```

```
    carbase_launch=IncludeLaunchDescription(
```

```
 PythonLaunchDescriptionSource(os.path.join(get_package_share_directory('m3pro_bringup'),'la
unch','car_base.launch.py')),
                launch_arguments={'log_level': log_level,
                                  'relocation': LaunchConfiguration('relocation'),
                                  'detection_enabled':
LaunchConfiguration('detection_enabled'),
                                  }.items())
```

```
    #navigation2 modified launch file, blocking AMCL positioning function
    nav2_launch_mod = os.path.join(m3pronav_dir,
                                    'launch',
                                    'bringup_mod.launch.py'
                                    )
```

```
    # slamtoolbox positioning algorithm startup file
```

```
 slamtoolbox_localization_launch_file=os.path.join(get_package_share_directory('slam_mapping
'),'launch','localization_launch.py')
```

```
    #slamtoolbox positioning navigation
    slamtoolbox_localization_nav = GroupAction(
        actions=[
            # Start navigation2 navigation file (no global positioning)
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(nav2_launch_mod),
                launch_arguments={
                                "map": map_dir,
                                "params_file": params_file,
                                "use_sim_time":use_sim_time,
                                "log_level": log_level,
                                }.items()),
            #Start slamtoolbox positioning node
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(slamtoolbox_localization_launch_file),
                launch_arguments={
                    "pose_map": pose_map,
                    "use_sim_time":use_sim_time,
                }.items(),
            ),
            #Log Printing
            LogInfo(msg=['====================Robot-M3Pro Navigation Start with SlamToolbox
localization===================='])
        ]
    )
```

```
    #rviz node
    rviz_node = Node(
        package = 'rviz2',
        executable = 'rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': use_sim_time}],
        output='screen',
        condition=IfCondition(LaunchConfiguration('gui'))
    )
```

```
    return LaunchDescription(
        [
            *declared_arguments,                #Declare arguments
            rviz_node,                          #rviz node
            carbase_launch,
            slamtoolbox_localization_nav       #slamtoolbox positioning navigation
        ]
    )
```

Пояснение к коду:

1. Блок carbase_launch:

Запускает базовые узлы шасси, включая камеру, вспомогательные узлы манипулятора, объединение данных лидара и т. д.

Передаёт параметры `relocation` и `detection_enabled`, которыми управляется, включена ли визуальная релокализация.

2. Блок nav2_launch_mod:

Использует изменённый launch-файл Nav2 (`bringup_mod.launch.py`).

В этой версии отключена функция позиционирования AMCL, поскольку для позиционирования система использует SlamToolbox.

3. Блок slamtoolbox_localization_nav:

Это GroupAction, содержащий несколько взаимодействующих компонентов:

- Запускает изменённый стек навигации Nav2 (планирование пути, карты стоимости, контроллер и т. д.).
- Запускает узел позиционирования SlamToolbox и загружает карту позиций для позиционирования с ограничением.
- Печатает информацию в журнал о запуске.

4. Блок rviz_node:

- Запускает инструмент визуализации RViz2.
- Использует `IfCondition`, чтобы запускаться только при `gui=True`.
- Загружает указанный файл конфигурации RViz с панелями отображения, связанными с навигацией.

## 6.3 Структура файла aritag_relocation.yaml

Структура формируемого файла `aritag_relocation.yaml` после записи выглядит так:

```
tags:
  - id: 0                    # ArUco tag ID
    position:                # Position coordinates (relative to map coordinate system)
      x: 1.234               # X coordinate (meters)
      y: 0.567               # Y coordinate (meters)
      z: 0.0                 # Z coordinate (meters, usually 0 for floor height)
    orientation:             # Attitude (quaternion)
      x: 0.0
      y: 0.0
      z: 0.123
      w: 0.987
  - id: 1
    position:
      x: 2.345
      y: 1.234
      z: 0.0
    orientation:
      x: 0.0
      y: 0.0
      z: 0.456
      w: 0.890
```

Описание полей:

| Поле | Тип | Описание |
| --- | --- | --- |
| id | int | Уникальный идентификатор ID метки ArUco |
| position.x | float | X-координата метки в системе координат карты (метры) |
| position.y | float | Y-координата метки в системе координат карты (метры) |
| position.z | float | Z-координата метки в системе координат карты (метры) |
| orientation.x/y/z/w | float | Кватернион ориентации метки, задающий её поворот |

## 6.4 Принцип работы визуальной релокализации

1. Обнаружение меток ArUco: камера непрерывно обнаруживает метки ArUco в своём поле зрения.

2. Сопоставление с глобальными координатами: если метка обнаружена, её глобальные координаты считываются из файла

```
aritag_relocation.yaml
```

3. Расчёт отклонения: текущая позиция, оцениваемая по одометрии, сравнивается с фактической позицией, которую сообщает ArUco.

4. Коррекция позы: с помощью позиции ArUco корректируется глобальная поза робота.

**Преимущества релокализации:**

- ✅ Устранение накопленной ошибки: одометрия накапливает ошибку со временем, а ArUco даёт абсолютную привязку к позиции.
- ✅ Решение вырожденных сценариев: в длинных коридорах или областях со схожими признаками лазерный SLAM может «путать» позиционирование, а ArUco предоставляет надёжные якоря.

**Меры предосторожности:**

- ⚠️ Перед записью положений меток убедитесь, что лазерное позиционирование точное (лазерный контур совпадает с контурами объектов среды).
- ⚠️ Если положения меток изменились, их глобальные координаты нужно записать заново.

## 6.5 Параметры конфигурации меток

Путь к файлу конфигурационных параметров узла меток:

```
$HOME/M3Pro_ws/src/m3pro_bringup/config/common.yaml
```

Описание параметров:

| Параметр | Описание | Значение по умолчанию |
| --- | --- | --- |
| image_transport | Формат передачи изображения: raw — несжатое изображение, compressed — сжатое | raw |

| Параметр | Описание | Значение по умолчанию |
| --- | --- | --- |
| family | Тип семейства меток ArUco; разные семейства используют разные способы кодирования | 36h11 |
| size | Физическая длина стороны метки (единицы измерения — метры); должна совпадать с реальным размером | 0.048 |
| profile | Выводить ли информацию профилирования производительности | false |
| max_hamming | Максимально допустимое расстояние Хэмминга (биты коррекции ошибок), 0 — без коррекции | 0 |
| detector.threads | Количество потоков обнаружения | 1 |
| detector.decimate | Коэффициент уменьшения пирамиды: больше значение — быстрее обнаружение, но ниже точность | 2.0 |
| detector.blur | Значение сигма гауссова размытия для обнаружения четырёхугольников | 0.0 |
| detector.refine | Включать ли повышение резкости краёв для точного позиционирования | true |
| detector.sharpening | Интенсивность повышения резкости декодированного изображения | 0.25 |
| detector.debug | Выводить ли отладочные изображения в текущий рабочий каталог | false |
| pose_estimation_method | Метод оценки позы: pnp — использование алгоритма PnP | pnp |
| tag.ids | Список ID меток для обнаружения; обнаруживаются только метки из списка | [1-20] |
| tag.frames | Список имён систем координат TF, соответствующих этим ID | [tag1- tag20] |

**Важные рекомендации по настройке параметров:**

- `size`: необходимо точно измерить и задать; ошибки вызовут ошибки расчёта позы.
- `family`: должно совпадать с используемым семейством меток, иначе обнаружение не сработает.
- `tag.ids`: указывайте только реально используемые ID меток, чтобы снизить лишнюю публикацию TF.

```
...
apriltag:                 # node name
  ros__parameters:
    image_transport: raw  # image format: "raw" or "compressed"
    family: 36h11         # tag family name: 16h5, 25h9, 36h11
    size: 0.048             # default tag edge size in meter
    profile: false        # print profiling information to stdout
    # tuning of detection (defaults)
    max_hamming: 0        # maximum allowed hamming distance (corrected bits)
    detector:
```

```
      threads: 1          # number of threads
      decimate: 2.0       # decimate resolution for quad detection
      blur: 0.0           # sigma of Gaussian blur for quad detection
      refine: true        # snap to strong gradients
      sharpening: 0.25    # sharpening of decoded images
      debug: false            # write additional debugging images to current working
directory
    pose_estimation_method: "pnp" # method for estimating the tag pose
    tag:
      ids:    [1, 2, 3, 4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20]         # tag IDs for
which to publish transform
      frames: [tag1, tag2, tag3, tag4, tag5, tag6, tag7, tag8, tag9, tag10, tag11, tag12,
tag13, tag14, tag15, tag16, tag17, tag18, tag19, tag20]
...
```

## 6.6 Схема взаимодействия узлов

Запустите во время работы навигации с релокализацией:

```
ros2 run rqt_graph rqt_graph
```

Узел apriltag подписывается на топик камеры, обнаруживает метки и публикует топик `/detections`. Узел релокализации apriltag_relocation подписывается на `/detections`. Когда метка обнаружена, он вычисляет позицию base_link робота в системе координат карты по записанным якорным координатам метки на карте и публикует сообщение в `/initialpose`, запуская функцию позиционирования узла slam_toolbox: он вычисляет точные координаты робота на карте по графу ограничений позы.

![рисунок](assets/img_52ac0dce30452afb.png)
