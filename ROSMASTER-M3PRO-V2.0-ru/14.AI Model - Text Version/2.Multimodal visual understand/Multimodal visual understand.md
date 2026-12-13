# Мультимодальное визуальное понимание

Мультимодальное визуальное понимание

1. Содержание курса

2. Подготовка

2.1 Запуск агента

3. Запуск примеров

3.1 Запуск программы · 3.2 Тестовые примеры

3.2.1 Пример 1 · 3.2.2 Пример 2

4. Анализ исходного кода

# 1. Содержание курса

Запустите пример программы: робот наблюдает за окружением через текстовое взаимодействие в терминале и выполняет задачи по инструкциям.

[!NOTE]

Единственное отличие текстовой версии от голосовой — способ ввода инструкций; текстовая версия не включает распознавание речи и синтез речи для воспроизведения.

# 2. Подготовка

## 2.1 Запуск агента

Примечание: перед проверкой всех примеров необходимо запустить агент Docker. Если он уже запущен, повторно запускать его не нужно.

Введите следующую команду в терминале робота:

```
sh start_agent.sh
```

В терминале будет напечатана следующая информация — это означает успешное подключение:

![рисунок](assets/img_de7f1a21bccbc379.png)

# 3. Запуск примеров

## 3.1 Запуск программы

Откройте терминал на роботе и введите команду:

```
ros2 launch multi_brains llm_agent_control.launch.py text_chat_mode:=True
```

Запустите на роботе узел текстового взаимодействия:

```
ros2 run text_chat text_chat
```

![рисунок](assets/img_4320fe68b91b8b4f.png)

## 3.2 Тестовые примеры

Ниже приведены два примера тестовых запросов; пользователь может составлять собственные инструкции для тестов.

Скажи, какие объекты у тебя впереди, и опиши их назначение. Посмотри, нет ли перед тобой синего блока и упаковки салфеток. Если есть — кивни головой; если нет — покачай головой.

### 3.2.1 Пример 1

Введите тестовый пример в терминале текстового взаимодействия. После того как модель «подумает», она ответит пользователю и выполнит действия согласно его инструкциям.

![рисунок](assets/img_a0ff668e96ac0ade.png)

После выполнения задачи робот переходит в состояние ожидания. В этот момент можно продолжить разговор: инструкции будут переданы прямо в большую языковую модель слоя исполнения, а вся история диалога сохранится. Повторно введите команду «завершить текущую задачу», чтобы робот закончил текущий цикл задач и начал новый.

### 3.2.2 Пример 2

Аналогично примеру 1: ввод в терминале примера 2 заставит модель ответить и выполнить действия по инструкциям.

![рисунок](assets/img_91e65d40dc5b3529.png)

# 4. Анализ исходного кода

Путь к исходному коду действий робота:

```
~/M3Pro_ws/src/multi_brains/multi_brains/action_service.py
```

Исходный код сервиса модели:

```
~/M3Pro_ws/src/multi_brains/multi_brains/model_service.py
```

Основная программа, реализующая функцию визуального наблюдения робота, — метод `seewhat` в программе `action_service.py`: он сохраняет и отображает изображение с последней точки обзора, а затем отправляет запрос узлу (node) `model_service` с просьбой передать изображение агенту multi_brains в Dify в виде обратной связи.

```
    def seewhat(self):
        """
        Save the current view image and send it as feedback to the Dify agent.
        """
        self.save_single_image()
        msg=LlmRequest()
        msg.llm_request=self.actionlog.get_text("image_feedback")
        msg.robot_feedback=True
        self.llm_request_pub.publish(msg)
        return None
```

```
    def save_single_image(self):
        """保存一张图片 / Save a single image"""
        cv_image = self.bridge.imgmsg_to_cv2(self.image_msg, "bgr8")
        cv2.imwrite(self.image_cache_path, cv_image)
        time.sleep(0.05)
        display_thread = threading.Thread(target=self.__display_saved_image)
        display_thread.start()
```

```
    def __display_saved_image(self):
        """
        显示已保存的图片4秒后关闭窗口 / Display the saved image for 4 seconds before
closing the window
        """
        try:
            img = cv2.imread(self.image_cache_path)
            if img is not None:
                cv2.imshow("Saved Image", img)
                cv2.waitKey(4000)  # 等待4秒 / Wait for 4 seconds
                cv2.destroyAllWindows()
            else:
                self.get_logger().error(
                    "Failed to load saved image for display."
                )  # Failed to load the saved image for display...
        except Exception as e:
            self.get_logger().error(f"Error displaying image: {e}")  # An error
occurred while displaying the image...
```

Кроме того, функция `llm_request_callback` в `model_service.py` служит для приёма запросов к агенту `multi_brains`. Если поле `llm_request` в сообщении запроса указывает на запрос изображения, формируется список `[msg.llm_request, 'image_request', True]`, который добавляется в очередь обработки запросов модели.

```
    def llm_request_callback(self, msg:LlmRequest):
        '''
        话题回调函数,接收调用模型请求并放入队列中 / Topic callback function, receive
model request and put into queue
        '''
        if self.debug_mode: self.get_logger().info(f"robot_feedback:
{msg.robot_feedback},llm_request:{msg.llm_request}")
        if msg.robot_feedback:
            # Robot Feedback Request
            if msg.llm_request ==self.syslog.get_text("image_feedback"):
```

```
 self.llm_handler_queue.put([msg.llm_request,'image_request',True])
            elif msg.llm_request =="finish":
                # Upon receiving the `finish` command from dify-agent, the
current task cycle ends. This clears the historical context and starts a new task
cycle.
                self.clear_request_queue()  # Clear the request queue.
                self.dify_llmclient.reset_conversation()  # Reset session
            else:
                #Conventional robot feedback results
                if self.debug_mode:
self.get_logger().info(self.syslog.get_text("system_log_4"))
```

```
 self.llm_handler_queue.put([msg.llm_request,'text_request',True])
```

```
        else:# Model requests from other sources
            self.llm_handler_queue.put([msg.llm_request,'text_request',None])
```

В методе `handle_llm_thread` файла `model_service.py` режим ответа определяется переменной `self.text_chat_mode`: если включён только текстовый режим взаимодействия, предоставляются только текстовые ответы.

```
    def handle_llm_thread(self)->None:
        '''
        处理模型请求/ Handle model request
        '''
        while True:
            if not self.llm_handler_queue.empty():#The queue is not empty,
processing model requests.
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
                    if  not self.text_chat_mode:#Voice Reply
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

При инициализации движка модели модели распознавания речи и синтеза речи загружаются только в голосовом режиме взаимодействия.

```
    def init_largemodel(self):
      # Initialize Dify
```

```
 self.dify_llmclient=Dify_LLM_Client(api_key=self.dify_api_key,base_url=self.dif
y_base_url)
```

```
        result=self.dify_llmclient.test_connection()
        if result[0]:
            self.get_logger().info("Dify LLM connection successful")
        else:
            self.get_logger().error(Fore.RED+f"Dify LLM connection failed,\
                                    Please check whether DIY dify has been
started, API and BASE_URL settings\
                                    Error log:{result[1]}"+Fore.RESET)
        llm_handler_thread = threading.Thread(target=self.handle_llm_thread)#
Start the Dify thread to handle business logic related to large language model
requests.
        llm_handler_thread.daemon = True
        llm_handler_thread.start()
```

```
        if not self.text_chat_mode:  # Voice Chat Mode
           #Initialize ASR
            self.asr_detect=ASR_Detect(self.llm_handler_queue,self.config_file,
pygame_lock=self.pygame_lock)
            if not self.asr_detect.init_ASR_Detect() :
                self.get_logger().error(Fore.RED+"Failed to initialize
ASR_Engine"+Fore.RESET)
```

```
            asr_thread =
threading.Thread(target=self.asr_detect.asr_detect_run)#Start the ASR thread to
handle wake-up and speech recognition related tasks.
            asr_thread.daemon = True
            asr_thread.start()
```

```
            #Initialize TTS
```

```
 self.tts_out_path=os.path.join(os.path.expanduser('~'),'M3Pro_ws','multi_brains
_file','tts_output.wav')  # 语音合成输出路径 / TTS output path
```

```
            if self.config_param.get("USE_OLINE_TTS", False):
                tts_supplier=self.config_param.get("TTS_SUPPLIER")
```

```
                if tts_supplier=="aliyun":
                    self.tts_engine=TongyiTTS(self.config_file)
                    if self.tts_engine.init_tts_engine() :
                        self.get_logger().info(Fore.BLUE+"Tongyi TTS_Engine
initialized successfully"+Fore.RESET)
                    else:
                        self.get_logger().error(Fore.RED+"Tongyi TTS_Engine
initialized failed"+Fore.RESET)
                elif tts_supplier=="baidu":
                    self.tts_engine=BaiduTTS(self.config_file)
                    if self.tts_engine.init_tts_engine() :
                        self.get_logger().info(Fore.BLUE+"Baidu TTS_Engine
initialized successfully"+Fore.RESET)
                    else:
                        self.get_logger().error(Fore.RED+"Baidu TTS_Engine
initialized failed "+Fore.RESET)
```

```
                elif tts_supplier=="xunfei":
```

```
 self.tts_out_path=os.path.join(os.path.expanduser('~'),'M3Pro_ws','multi_brains
_file','xunfei_tts_output.mp3')
```

```
 key_path=os.path.join(os.path.expanduser('~'),self.config_param.get("XUNFEI_KEY
",""))
```

```
 xunfei_encrypted_key=os.path.join(os.path.expanduser('~'),self.config_param.get
("XUNFEI_ENCRYPTED",""))
```

```
 self.tts_engine=XunfeiTTS(key_path,xunfei_encrypted_key,self.config_file)
```

```
                    if self.tts_engine.init_tts_engine():
                        self.get_logger().info(Fore.BLUE+"Xunfei TTS_Engine
initialized successfully"+Fore.RESET)
                    else:
                        self.get_logger().error(Fore.RED+"Xunfei TTS_Engine
initialized failed"+Fore.RESET)
```

```
            else:
                self.tts_engine=PiperTTS(self.language)
                if self.tts_engine.init_tts_engine() is not False:
                    self.get_logger().info(Fore.BLUE+"Piper TTS_Engine
initialized successfully"+Fore.RESET)
                else:
                    self.get_logger().error(Fore.RED+"Piper TTS_Engine
initialized failed"+Fore.RESET)
```
