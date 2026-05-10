import os
import sys
import hashlib
import time
import random
from datetime import datetime
from flask import Flask, request, make_response
import xml.etree.ElementTree as ET

app = Flask(__name__)

TOKEN = os.environ.get('WECHAT_TOKEN', 'your_token_here')

ZODIAC_SIGNS = {
    "白羊座": {"date": "3.21-4.19", "element": "火", "feature": "勇敢、冲动、热情", "lucky": "红色"},
    "金牛座": {"date": "4.20-5.20", "element": "土", "feature": "稳重、固执、有耐心", "lucky": "金色"},
    "双子座": {"date": "5.21-6.21", "element": "风", "feature": "灵活、善变、好奇心", "lucky": "银色"},
    "巨蟹座": {"date": "6.22-7.22", "element": "水", "feature": "温柔、敏感、家庭心", "lucky": "白色"},
    "狮子座": {"date": "7.23-8.22", "element": "火", "feature": "自信、慷慨、领导力", "lucky": "橙色"},
    "处女座": {"date": "8.23-9.22", "element": "土", "feature": "完美主义、分析力强", "lucky": "灰色"},
    "天秤座": {"date": "9.23-10.23", "element": "风", "feature": "和谐、公正、社交", "lucky": "粉色"},
    "天蝎座": {"date": "10.24-11.22", "element": "水", "feature": "神秘、深沉、专注", "lucky": "黑色"},
    "射手座": {"date": "11.23-12.21", "element": "火", "feature": "乐观、爱自由、坦率", "lucky": "紫色"},
    "摩羯座": {"date": "12.22-1.19", "element": "土", "feature": "务实、忍耐、责任", "lucky": "棕色"},
    "水瓶座": {"date": "1.20-2.18", "element": "风", "feature": "创新、独立、人道主义", "lucky": "蓝色"},
    "双鱼座": {"date": "2.19-3.20", "element": "水", "feature": "浪漫、艺术、同情心", "lucky": "海蓝色"}
}

JOKES = [
    "为什么程序员分手后不会难过？因为他们会把前任标记为deprecated！",
    "程序员去相亲，女方问：你有房吗？程序员说：有的，只是还没分配内存。",
    "为什么程序员喜欢加班？因为他们沉迷于debugging的快感无法自拔！",
    "程序员的读书顺序：先看最后一章，确认没有bug再从头开始！",
    "程序员最讨厌的两件事：写文档和别人的代码！",
    "为什么程序员不懂浪漫？因为他们的爱情都是if-else结构！",
    "程序员的自拍：永远只有屏幕和键盘，因为那才是他们的全部！",
    "代码写得好，Bug那是特色；代码写得差，Bug那是正常发挥！",
    "程序员三大错觉：这个Bug很简单、这段代码不用注释、下班之前能搞定！",
    "为什么程序员的女朋友都不黏人？因为她们知道，程序员永远在加班！"
]

FORTUNES = ["大吉", "中吉", "小吉", "吉", "平", "凶", "大凶"]
FORTUNE_EMOJIS = {"大吉": "🌟🌟🌟", "中吉": "🌟🌟", "小吉": "🌟", "吉": "✨", "平": "➖", "凶": "💔", "大凶": "💀"}

MOTIVATIONS = [
    "今天的你，思路清晰，代码如有神助！",
    "保持微笑，调试代码需要好心情！",
    "遇到Bug不要慌，深呼吸，慢慢来！",
    "今天的运气爆棚，提交代码一次过！",
    "记住，程序员的快乐就是代码能跑！",
    "今天是学习新技能的好日子！",
    "相信自己，你写的代码是世界第一！",
    "别忘了站起来活动一下，身体是敲代码的本钱！"
]

def check_signature(token, signature, timestamp, nonce):
    if not all([token, signature, timestamp, nonce]):
        return False
    lst = [token, timestamp, nonce]
    lst.sort()
    sha1 = hashlib.sha1("".join(lst).encode()).hexdigest()
    return sha1 == signature

def parse_xml(xml_data):
    try:
        root = ET.fromstring(xml_data)
        msg = {}
        for child in root:
            msg[child.tag] = child.text or ""
        return msg
    except:
        return None

def format_reply(to_user, from_user, content):
    return f"<xml><ToUserName><![CDATA[{to_user}]]></ToUserName><FromUserName><![CDATA[{from_user}]]></FromUserName><CreateTime>{int(time.time())}</CreateTime><MsgType><![CDATA[text]]></MsgType><Content><![CDATA[{content}]]></Content></xml>"

def get_zodiac_reply(sign_name):
    if sign_name in ZODIAC_SIGNS:
        sign = ZODIAC_SIGNS[sign_name]
        fortune = random.choice(FORTUNES)
        emoji = FORTUNE_EMOJIS[fortune]
        love = random.choice(["85%", "90%", "78%", "92%", "88%", "95%"])
        work = random.choice(["85%", "90%", "78%", "92%", "88%", "95%"])
        money = random.choice(["80%", "85%", "75%", "90%", "88%", "95%"])
        return f"✨ {sign_name}运势\n━━━━━━━━━━━━━━━\n📅 日期：{sign['date']}\n🧬 元素：{sign['element']}\n💫 性格：{sign['feature']}\n━━━━━━━━━━━━━━━\n🔮 今日运势：{fortune} {emoji}\n━━━━━━━━━━━━━━━\n💕 桃花运势：{love}\n💼 工作运势：{work}\n💰 财运指数：{money}\n━━━━━━━━━━━━━━━\n📝 综合建议：\n{random.choice(MOTIVATIONS)}"
    else:
        signs = "、".join(ZODIAC_SIGNS.keys())
        return f"未找到「{sign_name}」，请发送正确的星座名称！\n\n支持的星座：\n{signs}\n\n例如：发送「白羊座」查看今日运势"

def get_joke():
    joke = random.choice(JOKES)
    return f"😄 每日一笑\n━━━━━━━━━━━━━━━\n{joke}\n━━━━━━━━━━━━━━━\n发送「再来一个」继续笑~"

def get_fortune():
    fortune = random.choice(FORTUNES)
    emoji = FORTUNE_EMOJIS[fortune]
    return f"🔮 今日运势\n━━━━━━━━━━━━━━━\n📅 {datetime.now().strftime('%Y年%m月%d日')}\n🌟 运势：{fortune} {emoji}\n━━━━━━━━━━━━━━━\n{random.choice(MOTIVATIONS)}"

def get_help():
    return """🎮 功能菜单

━━━━━━━━━━━━━━━
✨ 星座运势
星座+名字 | 例如：白羊座

━━━━━━━━━━━━━━━
🎲 今日运势
发送「运势」

━━━━━━━━━━━━━━━
😄 笑话
发送「笑话」

━━━━━━━━━━━━━━━
📅 日期查询
发送「日期」

━━━━━━━━━━━━━━━
💬 聊天互动
发送「你好」「加油」等
━━━━━━━━━━━━━━━
发送「菜单」查看本菜单"""

def handle_content(content, from_user):
    content = content.strip()

    if content == "帮助" or content == "菜单":
        return get_help()

    if content == "笑话":
        return get_joke()

    if content == "再来一个":
        return get_joke()

    if content == "运势" or content == "今日运势":
        return get_fortune()

    if content == "日期" or content == "时间":
        now = datetime.now()
        weekday = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        return f"📅 当前时间\n━━━━━━━━━━━━━━━\n{now.strftime('%Y年%m月%d日')}\n{weekday[now.weekday()]}\n{now.strftime('%H:%M:%S')}\n━━━━━━━━━━━━━━━\n{random.choice(MOTIVATIONS)}"

    for sign in ZODIAC_SIGNS:
        if content == sign:
            return get_zodiac_reply(sign)

    if content.startswith("星座"):
        sign_name = content.replace("星座", "").strip()
        return get_zodiac_reply(sign_name)

    responses = {
        "你好": "👋 你好呀！有什么我可以帮你的吗？\n\n发送「菜单」查看所有功能~",
        "在吗": "在的在的！😊 找我有什么事？\n\n发送「菜单」看看我能做什么~",
        "加油": f"💪 加油！{random.choice(MOTIVATIONS)}",
        "累": "休息一下，站起来动一动！🚶\n\n{random.choice(MOTIVATIONS)}",
        "开心": "太棒了！继续保持好心情！🌈",
        "难过": "别难过，一切都会好起来的！💗\n\n{random.choice(MOTIVATIONS)}",
        "无聊": "来找我玩呀！发送「菜单」看看有什么有趣的~",
        "谢谢": "不客气！😊 很高兴能帮到你！",
        "晚安": "🌙 晚安~ 好梦！明天见！",
        "早安": "☀️ 早安！新的一天开始了！今天会有好事发生哦~"
    }

    if content in responses:
        return responses[content]

    return f"🤔 我不太明白「{content}」\n\n发送「帮助」或「菜单」查看我能做什么~"

@app.route('/', methods=['GET', 'POST'])
def wechat():
    if request.method == 'GET':
        signature = request.args.get('signature', '')
        timestamp = request.args.get('timestamp', '')
        nonce = request.args.get('nonce', '')
        echostr = request.args.get('echostr', '')
        if check_signature(TOKEN, signature, timestamp, nonce):
            return echostr
        return 'signature error'

    xml_data = request.data
    msg = parse_xml(xml_data)
    if not msg or msg.get('MsgType') != 'text':
        return 'success'

    from_user = msg.get('FromUserName', '')
    to_user = msg.get('ToUserName', '')
    content = msg.get('Content', '')

    reply_content = handle_content(content)
    reply_xml = format_reply(to_user, from_user, reply_content)

    response = make_response(reply_xml)
    response.content_type = 'application/xml'
    return response

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port)
