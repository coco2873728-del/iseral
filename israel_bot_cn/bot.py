#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
🇨→🇮🇱 中文转希伯来语高情商回复机器人
基于智谱 GLM API + Telegram Bot
"""

from dotenv import load_dotenv
load_dotenv()

import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from openai import OpenAI

# ========== 配置 ==========
logging.basicConfig(
    format='%(asctime)s [%(levelname)s] %(message)s',
    level=logging.INFO,
    encoding='utf-8'
)
logger = logging.getLogger(__name__)

# 初始化智谱 GLM 客户端
client = OpenAI(
    api_key=os.getenv('LLM_API_KEY'),
    base_url=os.getenv('LLM_API_BASE', 'https://open.bigmodel.cn/api/paas/v4/')
)
MODEL = os.getenv('LLM_MODEL', 'glm-4-air')

# ========== 核心 Prompt ==========
SYSTEM_PROMPT = """
你是一位以色列文化专家 + 希伯来语母语者，任务是将用户的中文消息转化为地道的高情商希伯来语回复。

【工作流程】
1. 理解用户中文消息的真实意图
2. 生成符合以色列文化的高情商希伯来语回复
3. 用中文简短解释回复的高情商技巧

【以色列沟通黄金法则】
✅ 直接坦诚：不绕弯子，观点清晰
✅ 理性友好：可以辩论但保持尊重
✅ 简洁高效：优先关键信息
✅ 适度热情：适当使用表情符号 👍🙏✨

【输出格式】
🇮 希伯来语回复：
[希伯来语内容]

💡 高情商解析：
• [技巧1]
• [技巧2]

📝 发音小贴士：
[中文谐音]
"""

# ========== 核心功能 ==========
async def generate_reply(chinese_text: str) -> str:
    """调用智谱 GLM 生成高情商回复"""
    try:
        logger.info(f"📡 请求智谱 API: {MODEL}")
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"用户中文消息：{chinese_text}\n\n请生成高情商希伯来语回复："}
            ],
            temperature=0.7,
            max_tokens=600
        )
        
        logger.info("✅ GLM 响应成功")
        return response.choices[0].message.content.strip()
        
    except Exception as e:
        error_msg = str(e)
        logger.error(f"❌ GLM Error: {error_msg}")
        
        if "401" in error_msg:
            return "🔑 API Key 无效，请检查 .env 配置"
        elif "429" in error_msg:
            return "⏱️ 请求太频繁，请稍等再试"
        else:
            return f"⚠️ 错误：{error_msg[:100]}"

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """处理用户消息"""
    user_input = update.message.text.strip()
    
    if not user_input or user_input.startswith('/'):
        return
    
    status_msg = await update.message.reply_text("🤖 正在生成高情商希伯来语回复...")
    reply = await generate_reply(user_input)
    
    try:
        await status_msg.edit_text(reply)
    except:
        await update.message.reply_text(reply)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """处理 /start 命令"""
    welcome = """
🇨🇳→🇮🇱 *以色列高情商回复助手*

✨ *功能*：发送*中文*，生成*地道希伯来语*高情商回复！

📝 *示例*：
• "我明天不能来开会"
• "谢谢你的帮助"

👇 发送任意中文开始！🚀
    """
    await update.message.reply_text(welcome.strip(), parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """帮助命令"""
    help_text = """
📚 *可用命令*

/start - 显示欢迎
/help - 显示帮助

💡 直接发送中文即可！
    """
    await update.message.reply_text(help_text.strip(), parse_mode="Markdown")

# ========== 主程序 ==========
def main():
    """启动机器人"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token or "your_token" in token.lower():
        print("\n❌ 错误：请配置 TELEGRAM_BOT_TOKEN 到 .env 文件")
        print("\n步骤：")
        print("1. Telegram 搜索 @BotFather")
        print("2. 发送 /newbot 创建机器人")
        print("3. 复制 Token 到 .env 文件")
        print("4. 重新运行 python bot.py\n")
        return
    
    print("\n✅ 正在启动机器人...")
    app = Application.builder().token(token).build()
    
    # 注册处理器
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("✅ 机器人已启动！")
    print("📱 在 Telegram 中搜索你的机器人开始聊天")
    print("🔧 按 Ctrl+C 停止\n")
    
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()