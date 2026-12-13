import os, threading, sqlite3, random, json, hmac, hashlib, time
from urllib.parse import parse_qsl
from flask import Flask, request, jsonify, send_from_directory
import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from dotenv import load_dotenv
load_dotenv(); TOKEN=os.environ['BOT_TOKEN']; URL=os.getenv('WEBAPP_URL',''); app=Flask(__name__); bot=telebot.TeleBot(TOKEN)
CASES=['Кейс на сдачу', 'Бродяга', 'Заначка', 'Новичок', 'Уличный стиль', 'Халявщик', 'Токсик', 'Песчаная буря', 'Ледяной шторм', 'Гром', 'Вулкан', 'Тёмная материя', 'Призрак', 'Чёрный волк', 'Самурай', 'Феникс', 'Анубис', 'Дракон', 'Киберпанк', 'Неоновый город', 'Геймер', 'Секретная лаборатория', 'Перчаточный', 'Ножевой', 'Кейс богача', 'Мафия', 'Золотой сейф', 'Миллионер', 'Император', 'StandLuck Exclusive']
SKINS=['Sand','Forest','Ice','Neon','Inferno','Gold']; WEIGHTS=[40,25,20,10,4,1]
def user():
 d=dict(parse_qsl(request.headers.get('X-Telegram-Data',''))); sig=d.pop('hash',''); key=hmac.new(b'WebAppData',TOKEN.encode(),hashlib.sha256).digest(); check='\n'.join(f'{k}={v}' for k,v in sorted(d.items()));
 if not hmac.compare_digest(sig,hmac.new(key,check.encode(),hashlib.sha256).hexdigest()) or abs(time.time()-int(d.get('auth_date','0')))>86400: return None
 return str(json.loads(d['user'])['id'])
def db():
 c=sqlite3.connect('standluck.db'); c.execute('CREATE TABLE IF NOT EXISTS inventory (uid TEXT, item TEXT)'); return c
@app.get('/')
def home(): return send_from_directory('.', 'index.html')
@app.get('/api/inventory')
def inventory():
 u=user();
 if not u:return jsonify(error='Открой через Telegram'),403
 with db() as c:return jsonify([r[0] for r in c.execute('SELECT item FROM inventory WHERE uid=?',(u,))])
@app.post('/api/open')
def opening():
 u=user();
 if not u:return jsonify(error='Открой через Telegram'),403
 i=request.json.get('case');
 if not isinstance(i,int) or not 0<=i<len(CASES):return jsonify(error='Invalid case'),400
 item=random.choices(SKINS,WEIGHTS)[0]
 with db() as c:c.execute('INSERT INTO inventory VALUES (?,?)',(u,item))
 return jsonify(item=item)
@bot.message_handler(commands=['start'])
def start(m):
 if not URL:bot.reply_to(m,'Укажи WEBAPP_URL в .env');return
 k=InlineKeyboardMarkup();k.add(InlineKeyboardButton('Открыть StandLuck',web_app=WebAppInfo(URL)));bot.send_message(m.chat.id,'Добро пожаловать в StandLuck! Бесплатный симулятор.',reply_markup=k)
if __name__=='__main__':
 threading.Thread(target=lambda:bot.infinity_polling(),daemon=True).start();app.run(host='127.0.0.1',port=8080)
