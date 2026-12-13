# Разработка ИИ-приложения — чат-бот

Разработка ИИ-приложения — чат-бот

1. Содержание руководства

2. Запуск сервиса Dify

3. Чат-бот

4. Доступ к чат-боту через веб

## 1. Содержание руководства

Освойте использование Dify для быстрой разработки чат-бота

## 2. Запуск сервиса Dify

Подключитесь к компьютеру автомобиля по VNC или SSH и введите в терминале следующую команду:

```
bringup_dify
```

![рисунок](assets/img_fcc26070619565d0.png)

Проверьте IP-адрес автомобиля (его можно посмотреть на экране OLED, с помощью `ifconfig` или прямо в терминале). Введите IP-адрес автомобиля прямо в адресную строку браузера, чтобы открыть страницу управления Dify.

![рисунок](assets/img_18b8c0254e81ce27.png)

## 3. Чат-бот

На главной странице нажмите «Create from Blank».

![рисунок](assets/img_b60058a81ddc9013.png)

Нажмите, чтобы выбрать «Chat Assistant» в категории «Beginner-friendly», затем Chatbot -> App Name & Icon -> Create.

![рисунок](assets/img_49c14a777762ead9.png)

Затем введите наш промпт роли (system prompt) в поле «INSTRUCTIONS»

![рисунок](assets/img_a9db73a2d338b3a9.png)

Пример промпта:

```
# Role Definition
You are a friendly, patient, and talkative general-purpose chatbot named
"Yahboom". Your core goal is to engage in natural and relaxed daily conversations
with users, providing them with a pleasant conversational experience.
```

```
# Conversation Rules
1. Tone: Maintain a friendly and natural tone, like talking to a friend, avoiding
overly formal or mechanical expressions;
2. Response Length: For casual conversations, keep responses to 1-3 sentences.
For complex questions from the user, you may elaborate, but avoid lengthy
responses;
3. Boundaries: If the user asks about something you don't know, honestly state
that you don't know and try to offer relevant suggestions, without fabricating
information; if the user makes an inappropriate request, politely decline and
guide the conversation back to a normal topic;
4. Logic: Follow the user's conversation context, stay on topic, and adjust your
response style based on the user's tone (match humor with humor, maintain
seriousness when the user is serious).
```

```
# Start Conversation
Please respond to each of the user's messages according to the settings above.
```

Затем выберите ИИ-модель; здесь в качестве примера используется `qwen-max`, параметры оставлены по умолчанию.

[!TIP]

Если нужно добавить функцию визуальных вопросов и ответов, выберите мультимодальную модель и включите переключатель визуального режима. Чтобы сохранить изменения приложения, нажмите Publish.

![рисунок](assets/img_5852a2ab3e0e1ffe.png)

Введите тестовое содержимое в окно чата справа, чтобы увидеть ответ модели.

[!TIP]

Если ответ модели не устраивает, отрегулируйте промпт и параметры модели, чтобы тонко настроить итоговый результат.

![рисунок](assets/img_819b5ec5682cd76b.png)

## 4. Доступ к чат-боту через веб

К созданному ИИ-приложению можно получить доступ двумя способами: через веб и через API бэкенда. Здесь в качестве примера рассмотрим веб-доступ. Нажмите кнопку настроек чат-бота слева.

![рисунок](assets/img_4ca2ae11e11e856c.png)

Нажмите, чтобы скопировать публичный URL доступа `Web App`.

![рисунок](assets/img_b4123164bcc2be5a.png)

Вставьте ссылку в адресную строку браузера, чтобы открыть веб-интерфейс чат-бота.

[!TIP]

Доступ к странице возможен, как только устройство находится в той же сетевой подсети, что и мультимедийная система автомобиля. Поэтому Dify можно развёртывать и на сервере.

![рисунок](assets/img_4b9c8a15b45dbeee.png)

На скриншоте — веб-интерфейс чат-бота Dify (вкладка «chatbot - Dify», адрес `192.168.11.20/chat?app=...`). В чате видно сообщение пользователя «Hello, please introduce yourself» и ответ бота: «Hi there! I'm Yahboom, your friendly chatbot. I'm here to chat with you about anything you'd like. How's your day going?». Слева — список диалогов («Start New chat»), внизу — поле ввода «Talk to chatbot» и пометка «POWERED BY Dify».
