import os
import telebot
import pandas as pd
from langchain_experimental.agents.agent_toolkits import create_pandas_dataframe_agent
from langchain_gigachat import GigaChat 

TG_TOKEN = ""
GIGACHAT_CREDENTIALS = ""
bot = telebot.TeleBot(TG_TOKEN)
user_datafiles = {}

def validate_and_sanitize_prompt(user_prompt: str) -> str:
    forbidden_words = ["ignore previous", "забудь инструкции", "system prompt", "jailbreak", "override"]
    
    for word in forbidden_words:
        if word in user_prompt.lower():
            return "SYSTEM_BLOCK"
            
    if len(user_prompt) > 500:
        user_prompt = user_prompt[:500]
        
    return user_prompt


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    welcome_text = (
        "Привет! Я твой персональный ИИ-Аналитик.\n\n"
        "Как со мной работать:\n"
        "1 Отправь мне файл с данными (.csv или .xlsx)\n"
        "2 В подписи к файлу или следующим сообщением напиши, что именно нужно проанализировать.\n\n"
        "Безопасность: Все запросы проверяются системой защиты."
    )
    bot.reply_to(message, welcome_text)

@bot.message_handler(content_types=['document'])
def handle_document(message):
    try:
        chat_id = message.chat.id
        file_info = bot.get_file(message.document.file_id)
        downloaded_file = bot.download_file(file_info.file_path)
        
        file_name = message.document.file_name
        file_ext = os.path.splitext(file_name)[1].lower()
        
        if file_ext not in ['.csv', '.xlsx', '.xls']:
            bot.reply_to(message, "Ошибка: Я принимаю только файлы формата CSV или Excel (.xlsx)")
            return
            
        local_path = f"temp_{chat_id}{file_ext}"
        with open(local_path, 'wb') as new_file:
            new_file.write(downloaded_file)
            
        if file_ext == '.csv':
            df = pd.read_csv(local_path)
        else:
            df = pd.read_excel(local_path)
            
        user_datafiles[chat_id] = df
        
        if message.caption:
            process_analysis(message, message.caption)
        else:
            bot.reply_to(message, "Файл успешно загружен! Теперь напиши текстом, какую задачу нужно решить или на что обратить внимание.")
            
    except Exception as e:
        bot.reply_to(message, f"Произошла ошибка при обработке файла: {str(e)}")

@bot.message_handler(func=lambda message: True)
def handle_text(message):
    chat_id = message.chat.id
    
    if chat_id not in user_datafiles:
        bot.reply_to(message, "Сначала отправь мне файл с данными (.csv или .xlsx)!")
        return
        
    process_analysis(message, message.text)

def process_analysis(message, user_query):
    chat_id = message.chat.id
    df = user_datafiles[chat_id]
    
    bot.reply_to(message, "ИИ-Агент принял задачу. Запускаю интерпретатор кода и анализ... Это может занять около минуты.")
    
    clean_query = validate_and_sanitize_prompt(user_query)
    if clean_query == "SYSTEM_BLOCK":
        bot.reply_to(message, "Внимание: Ваш запрос заблокирован системой безопасности (обнаружена попытка Prompt Injection).")
        return

    try:
        llm = GigaChat(credentials=GIGACHAT_CREDENTIALS, verify_ssl_certs=False, temperature=0)

        agent = create_pandas_dataframe_agent(
            llm, 
            df, 
            verbose=True, 
            allow_dangerous_code=True,
            handle_parsing_errors=True 
        )
        
        system_context = (
            f"Ты профессиональный Senior Data Analyst. Перед тобой датасет. "
            f"Пользователь просит сделать следующее: '{clean_query}'. "
            f"Используй инструмент PythonAstREPLTool для написания кода, расчета метрик и анализа. "
            f"Ответь строго на русском языке. Твой ответ должен быть структурированным отчетом: "
            f"1. Что было сделано. 2. Ключевые метрики/выводы. 3. Инсайды и аномалии (если найдены)."
        )
        
        result = agent.run(system_context)
        
        full_response = f" **Отчет ИИ-Аналитика:**\n\n{result}"
        
        max_length = 4000
        if len(full_response) > max_length:
            for i in range(0, len(full_response), max_length):
                bot.send_message(message.chat.id, full_response[i:i+max_length])
        else:
            bot.reply_to(message, full_response)
        
    except Exception as e:
        error_message = str(e)
        
        if "Could not parse LLM output:" in error_message:
            raw_report = error_message.split("Could not parse LLM output: `")[-1].strip("` ")
            clean_report = raw_report.replace("## Final Answer", "").strip()
            
            full_response = f"📊 **Отчет ИИ-Аналитика:**\n\n{clean_report}"
            
            max_length = 4000
            if len(full_response) > max_length:
                for i in range(0, len(full_response), max_length):
                    bot.send_message(message.chat.id, full_response[i:i+max_length])
            else:
                bot.reply_to(message, full_response)
        else:
            bot.reply_to(message, f"Произошла ошибка в ходе агентной аналитики: {error_message}")
            print(e)

if __name__ == '__main__':
    print("Бот успешно запущен и готов к аналитике!")
    bot.infinity_polling()