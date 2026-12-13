# 4. Взаимодействие Docker с оборудованием и обработка данных

4. Взаимодействие Docker с оборудованием и обработка данных

4.1 Монтирование оборудования (привязка портов) · 4.2 Вывод GUI в Docker · 4.3 Обмен файлами между контейнером Docker и хостом

4.3.1 Использование команды cp

4.3.1.1 Копирование файлов из контейнера на хост · 4.3.1.2 Копирование файлов с хоста в контейнер

4.3.2 Использование томов данных

4.3.2.1 Обзор томов данных · 4.3.2.2 Использование тома данных

Рекомендуемая конфигурация окружения и программно-аппаратного обеспечения:

ЭТАЛОННАЯ МОДЕЛЬ: робот ROSMASTER X3. Аппаратная конфигурация робота: контроллер управления серии Arm, лидар Silan A1, глубинная камера AstraPro Plus. Система робота: Ubuntu (версия не требуется) + docker (версия 20.10.21 и выше)

Виртуальная машина ПК: Ubuntu (20.04) + ROS2 (Foxy)

Сценарий использования: применение на относительно ровной 2D-поверхности

# 4.1 Монтирование оборудования (привязка портов)

1. Создайте правила udev на хосте (в каталоге `/etc/udev/rules.d/`), см. раздел [6. Операционная система Linux ---- 6. Привязка

идентификатора устройства]

2. Затем при запуске контейнера смонтируйте устройства, для которых заданы правила, в контейнер Docker

параметрами вроде `--device=/dev/myserial --device=/dev/rplidar`

```
docker run -it --device=/dev/myserial --device=/dev/rplidar ubuntu:latest /bin/bash
```

3. Убедитесь, что устройства видны в контейнере Docker

```
jetson@ubuntu:~$ docker images
REPOSITORY                   TAG       IMAGE ID       CREATED             SIZE
ubuntu                       1.0       78ca7be949b6   About an hour ago   69.2MB
pengan88/ubuntu              1.0       78ca7be949b6   About an hour ago   69.2MB
yahboomtechnology/ros-foxy   3.4.0     49581aa78b6b   6 hours ago         24.3GB
yahboomtechnology/ros-foxy   3.3.9     cefb5ac2ca02   4 days ago          20.5GB
yahboomtechnology/ros-foxy   3.3.8     49996806c64a   4 days ago          20.5GB
yahboomtechnology/ros-foxy   3.3.7     8989b8860d17   5 days ago          17.1GB
yahboomtechnology/ros-foxy   3.3.6     326531363d6e   5 days ago          16.1GB
```

```
mysql                        latest    5371f8c3b63e   6 days ago          592MB
ubuntu                       latest    bab8ce5c00ca   6 weeks ago         69.2MB
hello-world                  latest    46331d942d63   13 months ago       9.14kB
jetson@ubuntu:~$ ll /dev | grep ttyUSB*
lrwxrwxrwx   1 root   root           7 Apr 23 18:07 myserial -> ttyUSB0
lrwxrwxrwx   1 root   root           7 Apr 23 18:07 rplidar -> ttyUSB1
crwxrwxrwx   1 root   dialout 188,   0 Apr 23 18:07 ttyUSB0
crwxrwxrwx   1 root   dialout 188,   1 Apr 23 18:07 ttyUSB1
jetson@ubuntu:~$ docker run -it   --device=/dev/myserial --device=/dev/rplidar
ubuntu:latest  /bin/bash
root@03522257ba30:/# ls /dev   # docker中已经有myserial和rplidar
console  fd  full  mqueue  myserial  null  ptmx  pts  random  rplidar  shm  stderr
stdin  stdout  tty  urandom  zero
```

# 4.2 Вывод GUI в Docker

1. Установите на хосте:

```
sudo apt-get install tigervnc-standalone-server tigervnc-viewer
sudo apt-get install x11-xserver-utils
```

2. Выполните на хосте команду: `xhost +`

После вывода следующего экрана выполните шаг 3:

![рисунок](assets/img_6f0b8591e74d959a.png)

3. Выполните на хосте команду для входа в контейнер:

```
docker run -it  # Run docker images interactively
--env="DISPLAY"  # Open the display GUI interface
--env="QT_X11_NO_MITSHM=1"  # Port 1 of X11 is used for display
-v /tmp/. X11-unix:/tmp/. The X11-UNIX# map shows the service node directory
yahboomtechnology/ros-foxy:3.3.9 # The name of the image to start
/bin/bash # Executes the /bin/bash command inside the container
```

4. Проверка

```
Execute in container: rviz2
```

# 4.3 Обмен файлами между контейнером Docker и хостом

## 4.3.1 Использование команды cp

### 4.3.1.1 Копирование файлов из контейнера на хост

```
# command
Docker cp container ID: Intra-container path Destination host path
```

```
# Test
# Execute inside the container, create a file test
jetson@ubuntu:~$ docker ps -a
CONTAINER ID   IMAGE           COMMAND       CREATED       STATUS
PORTS     NAMES
c54bf9efae47   ubuntu:latest   "/bin/bash"   2 hours ago   Up 9 minutes
          funny_hugle
3b9c01839579   hello-world     "/hello"      3 hours ago   Exited (0) 3 hours ago
          jovial_brown
jetson@ubuntu:~$ docker attach c5
root@c54bf9efae47:/# ls
bin  boot  dev  etc  home  lib  media  mnt  opt  proc  root  run  sbin  srv  sys
tmp  usr  var
root@c54bf9efae47:/# cd
root@c54bf9efae47:~# ls
root@c54bf9efae47:~# touch test.txt
root@c54bf9efae47:~# ls
test.txt
root@c54bf9efae47:~# pwd
/root
root@c54bf9efae47:/# read escape sequence    #ctrl+P+Q The container does not stop
exiting
jetson@ubuntu:~$ docker cp c54bf9efae47:/root/test.txt ~/
jetson@ubuntu:~$ ls      # The test .txt file has been copied in
Desktop  Documents  Downloads  fishros  Music  openvino  Pictures  Public
rootOnNVMe  run_docker.sh  sensors  snap  temp  Templates  test.txt  Videos
```

### 4.3.1.2 Копирование файлов с хоста в контейнер

```
# command
docker cp host_file_path docker_id:the path within the docker
```

```
#test
jetson@ubuntu:~$ docker ps -a
CONTAINER ID   IMAGE           COMMAND       CREATED       STATUS
PORTS     NAMES
c54bf9efae47   ubuntu:latest   "/bin/bash"   2 hours ago   Up 5 minutes
          funny_hugle
3b9c01839579   hello-world     "/hello"      3 hours ago   Exited (0) 3 hours ago
          jovial_brown
jetson@ubuntu:~$ ls
Desktop  Documents  Downloads  fishros  Music  openvino  Pictures  Public
rootOnNVMe  run_docker.sh  sensors  snap  temp  Templates  test.txt  Videos
jetson@ubuntu:~$ touch 11.txt
```

```
jetson@ubuntu:~$ ls
11.txt  Desktop  Documents  Downloads  fishros  Music  openvino  Pictures  Public
rootOnNVMe  run_docker.sh  sensors  snap  temp  Templates  test.txt  Videos
jetson@ubuntu:~$ docker cp 11.txt c54bf9efae47:/root/
jetson@ubuntu:~$ docker attach c5
root@c54bf9efae47:/# ls
bin  boot  dev  etc  home  lib  media  mnt  opt  proc  root  run  sbin  srv  sys
tmp  usr  var
root@c54bf9efae47:/# cd /root/
root@c54bf9efae47:~# ls     # 11.txt The file has been copied in
11.txt  test.txt
```

## 4.3.2 Использование томов данных

### 4.3.2.1 Обзор томов данных

Мы упаковываем приложение и среду выполнения в контейнер, который запускается и работает вместе с контейнером, но наши данные должны сохраняться! Например, вы установили mysql и удалили контейнер — это равно удалению базы данных «в никуда», и так делать нельзя! Поэтому нам нужно, чтобы данные могли общаться между контейнерами: данные, созданные контейнерами Docker, при удалении контейнера исчезнут, если не сгенерировать новый образ через `docker commit` и не сохранить данные как часть образа. Так тоже не годится!

Чтобы сохранять данные, можно использовать тома (volumes) в Docker: данные монтируются локально и не теряются при удалении контейнера!

Особенности:

1. Томами данных можно обмениваться или переиспользовать данные между контейнерами

2. Изменения в томе вступают в силу непосредственно

3. Изменения в томе данных не включаются в обновление образа

4. Время жизни тома данных продолжается, пока его не используют ни один контейнер

### 4.3.2.2 Использование тома данных

```
# command
docker run -it -v host absolute path directory: directory inside the container image
name
```

```
# Test
docker run -it -v /home/jetson/temp:/root/temp yahboomtechnology/ros-foxy:3.4.0
/bin/bash
```

```
Каталог /home/jetson/temp на хосте и каталог /root/temp в контейнере
могут обмениваться данными
```
