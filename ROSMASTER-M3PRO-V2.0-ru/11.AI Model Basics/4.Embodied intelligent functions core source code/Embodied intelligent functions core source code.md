# Разбор исходного кода фреймворка multi_brains

**Разбор исходного кода фреймворка multi_brains**

1. Содержание курса
2. Структура пакета исходного кода
   - 2.1 Структура файлов функционального пакета
3. Функция распознавания речи
   - 3.1 Динамическая запись с обнаружением активности речи
   - 3.3 Распознавание речи ASR
4. Функция сервиса моделей
5. Функция сервера действий
6. Функция прерывания
   - 6.1 Прерывание на этапе записи
   - 6.2 Прерывание на этапе диалога
   - 6.3 Прерывание на этапе действий
     - 6.3.1 Обычное прерывание действий
     - 6.3.2 Прерывание действий с подпроцессами

# 1. Содержание курса

В этом разделе анализируются ключевые функции архитектуры функционального пакета multi_brains. В последующих уроках каждая новая функция действия, представленная в руководствах, будет разбираться отдельно.

[!TIP]

Этот курс — чисто аналитический, он предназначен для пользователей, которым нужно более глубоко понять функциональность. Если вам нужно только познакомиться с функциональностью на практике, этот раздел можно пропустить.

# 2. Структура пакета исходного кода

## 2.1 Структура файлов функционального пакета

```
├── config
│   ├── map_mapping.yaml
│   ├── multi_brains_setting.yaml
│   └── README.MD
├── language
│   ├── en.yaml
│   └── zh.yaml
├── launch
│   └── llm_agent_control.launch.py
├── multi_brains
│   ├── action_service.py
│   ├── asr_detect.py
│   ├── __init__.py
│   ├── model_service.py
│   └── utils
```

```
├── package.xml
├── resource
│   └── multi_brains
├── setup.cfg
├── setup.py
├── system_vioce
│   ├── en
│   ├── notify.mp3
│   ├── test_en.wav
│   ├── test_zh.wav
│   └── zh
└── test
    ├── test_copyright.py
    ├── test_dify_connection.py
    ├── test_flake8.py
    ├── test_pep257.py
    ├── test_PiperTTS.py
    ├── test_SenseVoiceSmall.py
    ├── test_TongyiASR.py
    ├── test_TongyiTTS.py
    ├── test_xunfeiASR.py
    └── test_xunfeiTTS.py
```

**config** — папка конфигурации, в которой хранятся шаблоны файлов настроек.

**multi_brains** — папка с исходным кодом.

**asr_detect.py** — файл программы распознавания речи.

**model_service.py** — файл программы сервиса моделей; вызывает различные модельные интерфейсы и реализует архитектуру инференса моделей.

**action_service.py** — файл программы сервера действий; принимает список действий, запрошенный сервисом моделей, и управляет движением робота.

**launch** — папка для хранения launch-файлов узлов ROS2.

**language** — пакет языков, хранит файлы на разных языках.

**system_voice** — системные аудиофайлы.

# 3. Функция распознавания речи

Путь к исходному коду:

```
~/M3Pro_ws/src/multi_brains/multi_brains/asr_detect.py
```

## 3.1 Динамическая запись с обнаружением активности речи

1. Непрерывно считывайте кадры аудио и выполняйте обнаружение активности речи (VAD).

2. Если обнаружена речь, добавляйте кадры в буфер; если зафиксирована непрерывная тишина дольше порога (90 кадров, около 1,5 секунды), запись завершается.

3. После завершения записи хвостовая тишина отбрасывается, а действительная речь сохраняется в файл WAV.

4. Если действительная речь не обнаружена, файл не сохраняется.

```
    def listen_for_speech(self):
        ''' Dynamic recording with VAD'''
        self.record_flag = True
        PRE_SPEECH_FRAMES  = 5         #150ms voice start compensation
        PRINT_EVERY_N_FRAMES = 5
```

```
        recording_active = False
        silence_counter  = 0
        print_counter    = 0
```

```
        audio_buffer = []
        pre_speech_buffer = deque(maxlen=PRE_SPEECH_FRAMES)
        stream = self.pyaudio.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=self.sample_rate,
            input=True,
            frames_per_buffer=self.frame_bytes,
        )
        self.play_audio(self.notify_audio)
        try:
            while not self.stop_event.is_set():
                frame = stream.read( self.frame_bytes,
exception_on_overflow=False)
                is_speech = self.vad.is_speech(frame, self.sample_rate)
                print_counter += 1
                if print_counter >= PRINT_EVERY_N_FRAMES:
                    print("1-1-1" if is_speech else "-----")
                    print_counter = 0
                if not recording_active:
                    # ---- IDLE ----
                    pre_speech_buffer.append(frame)
                    if is_speech:
                        #  RECORDING
                        recording_active = True
                        audio_buffer.extend(pre_speech_buffer)
                        pre_speech_buffer.clear()
                        audio_buffer.append(frame)
                        silence_counter = 0
                else:
                    # ---- RECORDING ----
                    audio_buffer.append(frame)
                    if is_speech:
                        silence_counter = max(0, silence_counter - 1)
                    else:
                        silence_counter += 1
                        if silence_counter >= self.MAX_SILENCE_FRAMES:
```

```
                            break
        finally:
            stream.stop_stream()
            stream.close()
            self.record_flag = False
```

```
        if recording_active and audio_buffer:
            with wave.open(self.user_speech_dir, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(self.pyaudio.get_sample_size(pyaudio.paInt16) )
                wf.setframerate(self.sample_rate)
                wf.writeframes(b"".join(audio_buffer))
            return True
        return False
```

## 3.3 Распознавание речи ASR

Для распознавания речи вызывается метод `recognize` звукового движка. Звуковой движок предоставляется объектами-экземплярами классов `Tongyi_ASR`, `SenseVoiceSmall_ASR` и `XUNFEI_ASR`.

```
    def kws_handler(self) -> None:
        ''' Wake-up handling function'''
        if self.stop_event.is_set():
            self.logger.info("Wake-up processing thread interrupted  no handle
user speech.!!!!!")
            return
        if self.listen_for_speech():
            asr_result=self.asr_engine.recognize(self.user_speech_dir)  #
Perform ASR conversion
            if not asr_result[0]:
                self.logger.error(Fore.RED+f"Speech recognition failed because
the audio segment is empty or the speech model is unavailable.ASR_OUT:
{asr_result[1]}"+Fore.RESET)
            else:
                if len(asr_result[1]) > self.asr_threashold:
                    self.logger.info(Fore.GREEN+"ASR Result:
"+asr_result[1]+Fore.RESET)
```

```
 self.asr_result_queue.put([asr_result[1],'text_request',False])#  Put the ASR
result into the queue
                else:
                    self.logger.info(Fore.YELLOW+"The voice recognition result
is too short. Could it be that the user woke it up by mistake
"+asr_result[1]+Fore.RESET)
```

# 4. Функция сервиса моделей

Путь к исходному коду:

```
~/M3Pro_ws/src/multi_brains/multi_brains/model_service.py
```

Пояснение ключевой функции:

В отдельном потоке проверяется очередь `llm_handler_queue` на наличие запросов к модели. Как только в очередь помещается элемент, вызывается функция `chat` интерфейса подключения `Dify` с параметрами, зависящими от типа запроса. Получив ответ агента ИИ с платформы Dify, программа разбирает соответствующее содержимое для озвучивания и отправляет список действий серверу действий на выполнение.

```
    def handle_llm_thread(self)->None:
        '''
         Handle model request
        '''
        while True:
            if not self.llm_handler_queue.empty():#The queue is not empty,
processing model requests.
                if  not self.text_chat_mode and self.asr_detect.record_flag :
continue
                request_query = self.llm_handler_queue.get()
                if self.debug_mode: self.get_logger().info(f"Processing LLM
request: {request_query}")
```

```
                if request_query[1]=='text_request':
                    '''text request'''
```

```
 result=self.dify_llmclient.chat(request_query[0],robot_feedback=request_query[2
])
                elif request_query[1]=='image_request':
                    '''vision + text request'''
```

```
 result=self.dify_llmclient.chat(request_query[0],image_path=self.image_cache_pa
th,robot_feedback=request_query[2])
```

```
                if result[0]:
                    if  not self.text_chat_mode and self.asr_detect.record_flag
: continue
                    split_result=self.extract_actions(result[1])
                    if split_result is None: continue
```

```
 action_list,llm_response,decision_plan=self.extract_actions(result[1])
                    if decision_plan is not None:
```

```
 self.get_logger().info(Fore.YELLOW+self.syslog.get_text("system_log_3",decision
_plan=decision_plan)+Fore.RESET)
                    self.get_logger().info(Fore.YELLOW+f'"action":
{action_list},"response": {llm_response}'+Fore.RESET)
```

```
                    if  not self.text_chat_mode:#Voice reply
                        if
self.tts_engine.synthesize(llm_response,self.tts_out_path) :
                            self.play_audio(self.tts_out_path)
                        else:
                            self.get_logger().error(Fore.RED+"Speech synthesis
failed. Check whether the TTS model is available"+Fore.RESET)
                    else:#Text Reply
                        if decision_plan is not None:
```

```
 self.text_pub.publish(String(data=self.syslog.get_text("system_log_3",decision_
plan=decision_plan)))
                        self.text_pub.publish(String(data=f'"action":
{action_list}, "response": {llm_response}'))
```

```
                    if action_list!=[]: self.send_action_service(action_list,
llm_response)
                else:
                    self.get_logger().error(Fore.RED+f"The model request failed.
Check whether the dify or AI model is normal.\
                                            Error Log:{result[1]}"+Fore.RESET)
            else:
                time.sleep(1.0)#Sleep for 1 second when there are no requests.
```

# 5. Функция сервера действий

Здесь реализованы все базовые функции действий, которые может выполнять робот. Сервер принимает запросы со списком действий и выполняет соответствующие действия. Он также умеет прерывать выполнение и возобновлять его после повторной активации.

Пояснение ключевой функции обратного вызова `execute_callback`:

Принимает строку, представляющую список действий.

```
    def execute_callback(self, goal_handle):
        """action execution callback function"""
        actions = goal_handle.request.actions
        feedback_result = None
        if self.debug_mode:
self.get_logger().info(self.actionlog.get_text("debug_log_1",actions=actions))
        self.action_runing = True
        for action in actions:
            if self.interrupt_event.is_set():
                break
            match = re.match(r"(\w+)\((.*)\)", action)
            action_name, args_str = match.groups()
            args = [arg.strip() for arg in args_str.split(",")] if args_str else
[]
            if not hasattr(self, action_name):
                self.get_logger().error(Fore.RED+f"action_service: {action} is
invalid action, skip execution"+Fore.RESET)
            else:
                method = getattr(self, action_name)
                feedback_result = method(*args)
```

```
        if not self.interrupt_event.is_set():#Provide feedback to the Dify agent
on the action execution results
            msg=LlmRequest()
            if feedback_result==False:
               #Action failed
```

```
 msg.llm_request=self.actionlog.get_text("action_feedback_2",action_name=actions
)
                msg.robot_feedback=True
```

```
                self.llm_request_pub.publish(msg)
            elif feedback_result==True:
                #Action executed successfully
```

```
 msg.llm_request=self.actionlog.get_text("action_feedback_1",action_name=actions
)
                msg.robot_feedback=True
                self.llm_request_pub.publish(msg)
            elif feedback_result==None:
              #No operation, no feedback
                if self.debug_mode:
self.get_logger().info(self.actionlog.get_text("system_log_1"))
```

```
            if self.debug_mode: self.get_logger().info(msg.llm_request)
```

```
        if self.debug_mode:
self.get_logger().info(self.actionlog.get_text("system_log_2"))
        self.action_runing = False
        self.interrupt_event.clear()
        goal_handle.succeed()
        result = Rot.Result()
        result.success = True
        return result
```

# 6. Функция прерывания

Робот поддерживает прерывание на любом этапе; конкретно выделяют прерывания на этапе записи, на этапе диалога и на этапе действия. Ниже описаны принципы прерывания на каждом этапе.

## 6.1 Прерывание на этапе записи

Если вы поняли, что ошиблись во время записи, или содержимое записи вас не устраивает и нужно перезаписать, можно прервать предыдущую запись: повторно активируйте робота во время записи — и он начнёт говорить и записывать заново.

Логика реализована в методе `asr_detect_run` файла `asr.py`: каждый раз при активации робота, если поток записи по слову-триггеру уже запущен, он прерывается через событие потока `stop_event` и ожидает завершения; после очистки флага события остановки запускается новый поток записи.

```
    def asr_detect_run(self):
        while True:
            #  Process only the most recent wake-up request to prevent
duplicates
            if self.wakeup_event.wait(timeout=0.1):
                self.wakeup_event.clear()
                self.extern_wakeup.set()
                self.publisher.wakeup_pub.publish(Bool(data=True))
```

```
                self.logger.info("I'm here🌟")
                self.wake_up_voice() #  Respond to the user
                if self.current_thread and self.current_thread.is_alive():   #
Interrupt the previous wake-up handling thread
```

```
                    self.stop_event.set()
                    self.current_thread.join()  # Wait for the current thread to
finish
                    self.stop_event.clear()  #  Clear the event
                self.current_thread = threading.Thread(target=self.kws_handler)
                self.current_thread.daemon = True
                self.current_thread.start()
            time.sleep(0.5)
```

## 6.2 Прерывание на этапе диалога

Если ответ робота вас не устраивает или вы не хотите, чтобы он продолжал говорить, можно прервать его речь словом-триггером и начать запись своей голосовой команды. В этот момент можно дать роботу новую команду (всё ещё в рамках текущего цикла задач) или произнести «Завершить текущую задачу», чтобы сразу завершить текущую задачу и начать новый цикл задач.

Логика реализована в методах `wakeup_callback` и `play_audio` класса `CustomActionServer` файла `action_service.py`: `wakeup_callback` — это обратный вызов обработки пробуждения. В программе `asr.py` при каждом обнаружении сигнала пробуждения публикуется сигнал пробуждения через общение по топику; `wakeup_callback` подписывается на этот сигнал и обрабатывает его. При каждом пробуждении проверяется, не воспроизводит ли сейчас `pygame.mixer` аудио. Если воспроизводит, через событие потока `self.stop_event` потоку воспроизведения подаётся команда остановиться. Если после пробуждения обнаруживается выполняющееся действие, устанавливается флаг `self.interrupt_flag`, который используется для последующего прерывания действия.

```
def wakeup_callback(self, msg):
    if msg.data:
        if pygame.mixer.music.get_busy():
            self.stop_event.set()
        if self.action_runing:
            self.interrupt_flag = True
            self.stop()
            self.pubSix_Arm(self.init_joints)
```

При воспроизведении аудио функцией `play_audio` проверяется, не установлен ли `self.asr_detect.extern_wakeup`. Если он установлен, текущее воспроизведение немедленно останавливается.

```
    def play_audio(self,file_path: str) -> None:
        '''Play audio'''
        self.asr_detect.extern_wakeup.clear()
        with self.pygame_lock:
            pygame.mixer.init()
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()
            while pygame.mixer.music.get_busy():
                if self.asr_detect.extern_wakeup.is_set():
                    pygame.mixer.music.stop()
                    self.asr_detect.extern_wakeup.clear()
                    break
                pygame.time.Clock().tick(10)
            pygame.mixer.quit()
```

## 6.3 Прерывание на этапе действий

Если робот прерван во время выполнения действия, он останавливает текущее действие и возвращается в исходную позу. Выделяют два случая: обычное прерывание действия и прерывание действия с подпроцессами.

### 6.3.1 Обычное прерывание действий

Движением шасси и манипулятора робота управляют публикацией топиков скоростей и топиков углов сочленений манипулятора. Функция управления шасси `_execute_action` непрерывно проверяет флаг прерывания `self.interrupt_event`; если он установлен, движение шасси немедленно останавливается. Аналогично функция управления манипулятором `pubSix_Arm` проверяет флаг прерывания `self.interrupt_event` и публикует топики углов сочленений манипулятора только в том случае, если флаг не установлен.

```
def _execute_action(self, twist, num=1, durationtime=3.0):
    for _ in range(num):
        start_time = time.time()
        while (time.time() - start_time) < durationtime:
            if self.interrupt_flag:
                self.stop()
                return
            self.publisher.publish(twist)
            time.sleep(0.1)
```

```
def pubSix_Arm(self, joints, id=6, angle=180.0, runtime=2000):
    arm_joint = ArmJoints()
    arm_joint.joint1 = joints[0]
    arm_joint.joint2 = joints[1]
    arm_joint.joint3 = joints[2]
    arm_joint.joint4 = joints[3]
    arm_joint.joint5 = joints[4]
    arm_joint.joint6 = joints[5]
    arm_joint.time = runtime
    if not self.interrupt_flag:
        self.TargetAngle_pub.publish(arm_joint)
```

### 6.3.2 Прерывание действий с подпроцессами

Например, такие действия, как захват объекта манипулятором и сортировка машинных кодов, требуют запуска внешних программ в подпроцессах. Возьмём в качестве примера функцию действия захвата манипулятором `grasp_obj`.

Пока захват не завершён, выполняется непрерывное ожидание в цикле `while not self.grasp_obj_future.done():`. В течение этого ожидания, если обнаруживается установленный флаг `self.interrupt_event`, сначала вызывается соответствующая функция `__reset_grasp_obj()`, которая рекурсивно завершает дерево подпроцессов, а затем действие останавливается.

```
    def grasp_obj(self, x1, y1, x2, y2) -> None:
        """grasp_obj: Grasping objects x1,y1,x2,y2: Object outer border
coordinates """
```

```
        def __reset_grasp_obj():
            kill_process_tree(self.grasp_obj_process_1.pid)
            kill_process_tree(self.grasp_obj_process_2.pid)
            kill_process_tree(self.grasp_obj_process_3.pid)
            self.grasp_obj_future = Future()
```

```
        cmd_1=['ros2', 'run', 'largemodel_arm', 'grasp_desktop']
        cmd_2=['ros2', 'run', 'largemodel_arm', 'KCF_follow']
        cmd_3=['ros2', 'run', 'M3Pro_KCF', 'ALM_KCF_Tracker_Node']
```

```
        self.grasp_obj_process_1=subprocess.Popen(cmd_1)
        time.sleep(5.0) #Waiting for grasp_desktop to finish starting up
        self.grasp_obj_process_2=subprocess.Popen(cmd_2)
        self.grasp_obj_process_3=subprocess.Popen(cmd_3)
        x1 = int(x1)
        y1 = int(y1)
        x2 = int(x2)
        y2 = int(y2)
        while not self.object_position_pub.get_subscription_count():
            time.sleep(0.5)
        self.object_position_pub.publish(Int16MultiArray(data=[x1, y1, x2, y2]))
```

```
        while not self.grasp_obj_future.done():
            if self.interrupt_event.is_set():
                __reset_grasp_obj()
                self.pubSix_Arm(self.init_joints)
                return None
            time.sleep(0.1)
```

```
        result = self.grasp_obj_future.result()
        if not self.interrupt_event.is_set():
            if result.data == "grasp_obj_done":
                res = True
            else:
                res = False
```

```
        __reset_grasp_obj()
        if self.interrupt_event.is_set():
            time.sleep(0.5)
            self.pubSix_Arm(self.init_joints)  # Robotic arm retracted
        return res
```
