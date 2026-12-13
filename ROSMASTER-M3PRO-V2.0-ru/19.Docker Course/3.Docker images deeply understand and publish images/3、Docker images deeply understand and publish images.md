# 3. Глубокое понимание образов Docker и публикация образов

3. Глубокое понимание образов Docker и публикация образов

3.1 Понимание образа · 3.2 Объединённая файловая система (UnionFS) · 3.3 Слои образов

3.3.1 Понимание послойной структуры · 3.3.2 Преимущества послойности образов Docker

3.4 Создание и публикация образов

3.4.1 Создание образа · 3.4.2 Публикация образа

Рекомендуемая конфигурация окружения и программно-аппаратного обеспечения:

ЭТАЛОННАЯ МОДЕЛЬ: робот ROSMASTER X3. Аппаратная конфигурация робота: контроллер управления серии Arm, лидар Silan A1, глубинная камера AstraPro Plus. Система робота: Ubuntu (версия не требуется) + docker (версия 20.10.21 и выше)

Виртуальная машина ПК: Ubuntu (20.04) + ROS2 (Foxy)

Сценарий использования: применение на относительно ровной 2D-поверхности

# 3.1 Понимание образа

1. Образ (image) — это лёгкий исполняемый автономный программный пакет, который содержит всё необходимое для запуска программного обеспечения. Мы упаковываем приложения и конфигурации в готовую к передаче и развёртыванию среду исполнения, включая код, библиотеки, переменные окружения и конфигурационные файлы, необходимые во время работы; вот эта большая упакованная среда исполнения и есть файл образа.

2. Экземпляры контейнеров Docker можно создавать только из файлов образов.

# 3.2 Объединённая файловая система (UnionFS)

1. Объединённая файловая система (UnionFS) — это иерархическая, лёгкая и высокопроизводительная файловая система; она лежит в основе образов Docker и поддерживает изменение файловой системы посредством послойного наложения слоёв, при этом разные каталоги могут монтироваться в одну виртуальную файловую систему.

2. Образ можно наследовать послойно: на основе базового образа создаются различные конкретные образы приложений.

Особенности объединённой файловой системы: одновременно загружается несколько файловых систем, но снаружи видна только одна; при объединённой загрузке слои файловых систем накладываются друг на друга, так что итоговая файловая система содержит файлы и каталоги всех слоёв.

# 3.3 Слои образов

При загрузке образа обратите внимание на журнал загрузки — видно, что скачивание идёт слой за слоем:

![рисунок](assets/img_70330c7e095da6de.png)

```
# The way to view image layering can be done with the command: docker image inspect
image name
jetson@ubuntu:~$ docker image inspect mysql:latest
[
    {
        "Id":
"sha256:5371f8c3b63eec64a33b35530be5212d6148e0940111b57b689b5ba1ffe808c8",
        .........
        "RootFS": {
            "Type": "layers",
            "Layers": [
```

```
"sha256:d6d4fc6aef875958d6186f85f03d88e6bb6484ab2dd56b30a79163baceff2f6d",
```

```
"sha256:05c3b0b311a02bc56ca23105a76d16bc9b8c1d3e6eac808f4efb1a2e8350224b",
```

```
"sha256:7b80f7f05642477ebc7d93de9539af27caab7c41a768db250fe3fe2b5506ca2c",
```

```
"sha256:50e037faefab22cb1c75e60abb388b823e96a845650f3abd6d0a27e07a5a1d5e",
```

```
"sha256:66040abb3f7201d2cc64531349a8225412db1029447a9431d59d999c941d56f6",
```

```
"sha256:857162425652837a362aa5f1c3d4974cc83702728793de52ba48176d5367a89b",
```

```
"sha256:7eebed3016f6b6ab68aa8e6be35f0689a3c18d331b7b542984a0050b859eaf26",
```

```
"sha256:2fc4c142633d57d795edc0f3fd457f99a35fa611eab8b8c5d75c66e6eb729bc2",
```

```
"sha256:7fde2d12d484f0c14dabd9ca845da0bcdaf60bd773a58ca2d73687473950e7fe",
```

```
"sha256:9319848a00d38e15b754fa9dcd3b6e77ac8506850d32d8af493283131b9745a3",
```

```
"sha256:5ff94d41f068ea5b52244393771471edb6a9a10f7a4ebafda9ef6629874a899b"
            ]
        },
        "Metadata": {
            "LastTagTime": "0001-01-01T00:00:00Z"
        }
    }
]
```

## 3.3.1 Понимание послойной структуры

Все образы Docker начинаются со слоя базового образа, а при изменениях или дополнениях поверх текущего слоя образа создаётся новый слой.

Простой пример: если создать новый образ на основе Ubuntu 20.04, это будет первый слой нового образа; если добавить в образ пакет Python, поверх базового слоя образа создаётся второй слой; если продолжить и добавить патч безопасности, создаётся третий слой образа.

Образы Docker — только для чтения, а при запуске контейнера поверх образа загружается новый слой, доступный на запись! Этот слой мы обычно называем слоем контейнера, а то, что находится под контейнером, — слоем образа!

## 3.3.2 Преимущества послойности образов Docker

Распределение ресурсов: например, если есть несколько образов, собранных из одного базового образа, хосту достаточно хранить на диске только один базовый образ и загружать в память только один базовый слой — и ими смогут пользоваться все контейнеры; при этом каждый слой образа переиспользуется.

# 3.4 Создание и публикация образов

## 3.4.1 Создание образа

Способ 1: создать образ из контейнера:

```
# command
docker commit -m="description of commit" -a="author" container id Target image name
to be created: [tag name] [You can also omit the -m -a parameter]
```

```
# Test
jetson@ubuntu:~$ docker ps -a
CONTAINER ID   IMAGE           COMMAND       CREATED       STATUS
PORTS     NAMES
c54bf9efae47   ubuntu:latest   "/bin/bash"   3 hours ago   Up 24 minutes
         funny_hugle
3b9c01839579   hello-world     "/hello"      3 hours ago   Exited (0) 3 hours ago
          jovial_brown
jetson@ubuntu:~$ docker commit c54bf9efae47 ubuntu:1.0
sha256:78ca7be949b6412f74ba12e8d16bd548aaa7c3fa25134326db3a67784f848f8f
jetson@ubuntu:~$ docker images   # Generated the ubuntu:1.0 image
REPOSITORY                   TAG       IMAGE ID       CREATED         SIZE
```

```
ubuntu                       1.0       78ca7be949b6   5 seconds ago   69.2MB
yahboomtechnology/ros-foxy   3.4.0     49581aa78b6b   5 hours ago     24.3GB
yahboomtechnology/ros-foxy   3.3.9     cefb5ac2ca02   4 days ago      20.5GB
yahboomtechnology/ros-foxy   3.3.8     49996806c64a   4 days ago      20.5GB
yahboomtechnology/ros-foxy   3.3.7     8989b8860d17   5 days ago      17.1GB
yahboomtechnology/ros-foxy   3.3.6     326531363d6e   5 days ago      16.1GB
ubuntu                       latest    bab8ce5c00ca   6 weeks ago     69.2MB
hello-world                  latest    46331d942d63   13 months ago   9.14kB
```

Способ 2: создать образ из dockerfile:

```
# command
docker build -f dockerfile file path -t new image name: TAG .  # The docker build
command has a .     Represents the current directory
# Test
docker build -f dockerfile-ros2 -t yahboomtechnology/ros-foxy:1.2 .
```

```
Подробнее о написании dockerfiles см. в руководстве:
https://docs.docker.com/develop/develop-images/dockerfile_best-practices/
```

## 3.4.2 Публикация образа

Репозиторий Docker — это место централизованного хранения файлов образов. Крупнейший публичный репозиторий — Docker Hub (https://hub.docker.com/), в котором собрано огромное количество образов для скачивания пользователями. Среди отечественных публичных репозиториев — Alibaba Cloud, NetEase Cloud и др.

Этапы публикации образа в Docker Hub:

1. Перейдите по адресу https://hub.docker.com/ и сначала зарегистрируйте аккаунт

2. Убедитесь, что в аккаунт можно нормально войти

![рисунок](assets/img_56d266555defc3c7.png)

3. С помощью команды tag измените имя образа

Спецификация публикации образа в Docker Hub:

```
docker push registration username/image name
```

Например, имя моего зарегистрированного аккаунта: pengan88, поэтому сначала нужно изменить имя образа:

```
# Command:
The name of the image after the docker tag image ID is modified
```

```
# Test
jetson@ubuntu:~$ docker images
REPOSITORY                   TAG       IMAGE ID       CREATED         SIZE
ubuntu                       1.0       78ca7be949b6   5 seconds ago   69.2MB
ubuntu                       latest    bab8ce5c00ca   6 weeks ago     69.2MB
```

```
hello-world                  latest    46331d942d63   13 months ago   9.14kB
jetson@ubuntu:~$ docker tag 78ca7be949b6 pengan88/ubuntu:1.0
jetson@ubuntu:~$ docker images
REPOSITORY                   TAG       IMAGE ID       CREATED          SIZE
pengan88/ubuntu              1.0       78ca7be949b6   23 minutes ago   69.2MB
ubuntu                       1.0       78ca7be949b6   23 minutes ago   69.2MB
ubuntu                       latest    bab8ce5c00ca   6 weeks ago      69.2MB
hello-world                  latest    46331d942d63   13 months ago    9.14kB
```

4. Войдите в Docker Hub и опубликуйте образ:

```
jetson@ubuntu:~$ docker login -u pengan88
Password:     # Enter the password of the account registered by Docker Hub here
WARNING! Your password will be stored unencrypted in
/home/jetson/.docker/config.json.
Configure a credential helper to remove this warning. See
https://docs.docker.com/engine/reference/commandline/login/#credentials-store
```

```
Login Succeeded
jetson@ubuntu:~$ docker push pengan88/ubuntu:1.0
The push refers to repository [docker.io/pengan88/ubuntu]
ca774712d11b: Pushed
874b048c963a: Mounted from library/ubuntu
1.0: digest: sha256:6767d7949e1c2c2adffbc5d3c232499435b95080a25884657fae366ccb71394d
size: 736
```

5. Откройте Docker Hub и убедитесь, что образ успешно опубликован

![рисунок](assets/img_fb062bf3176b5870.png)
