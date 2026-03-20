import telebot
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
import os

# --- CONFIGURATION ---
# Replace with your actual bot token from BotFather
API_TOKEN = os.environ.get('BOT_TOKEN', 'YOUR_BOT_TOKEN_HERE') 

# Replace with your channel username (must include the '@' symbol)
# Ensure your bot is an ADMINISTRATOR in this channel!
CHANNEL_USERNAME = os.environ.get('CHANNEL_USERNAME', '@YOUR_CHANNEL_USERNAME') 

# Initialize bot
bot = telebot.TeleBot(API_TOKEN)

def check_membership(user_id):
    """Checks if the user is a member of the required channel."""
    try:
        # get_chat_member returns the user's status in the chat
        member = bot.get_chat_member(CHANNEL_USERNAME, user_id)
        # Statuses that indicate the user is in the channel
        if member.status in ['member', 'administrator', 'creator']:
            return True
        else:
            return False
    except Exception as e:
        print(f"Error checking membership: {e}")
        # If there's an error (e.g., bot is not admin), default to False
        return False

@bot.message_handler(commands=['start'])
def send_welcome(message):
    """Handles the /start command."""
    user_id = message.from_user.id
    
    if check_membership(user_id):
        # User is in the channel -> Grant access
        bot.reply_to(message, "✅ Welcome! You are a member of the channel. You can now use the bot.")
        # Add your bot's main features or menu here!
        
    else:
        # User is NOT in the channel -> Force Join
        markup = InlineKeyboardMarkup()
        
        # Create a button that links to your channel
        channel_url = f"https://t.me/{CHANNEL_USERNAME.replace('@', '')}"
        join_btn = InlineKeyboardButton("📢 Join Channel", url=channel_url)
        
        # Create a button for the user to verify they joined
        check_btn = InlineKeyboardButton("✅ I have joined", callback_data="check_join")
        
        markup.add(join_btn)
        markup.add(check_btn)
        
        bot.reply_to(
            message, 
            "⚠️ **Access Denied!**\n\nYou must join our official channel to use this bot. Click the button below to join, then click 'I have joined'.", 
            reply_markup=markup,
            parse_mode="Markdown"
        )

@bot.callback_query_handler(func=lambda call: call.data == "check_join")
def callback_check(call):
    """Handles the 'I have joined' button click."""
    user_id = call.from_user.id
    
    if check_membership(user_id):
        # Answer the callback query to stop the loading animation on the button
        bot.answer_callback_query(call.id, "Thank you for joining!")
        
        # Send a success message and edit out the inline buttons
        bot.edit_message_text(
            "✅ Access granted! Send /start again to begin.",
            chat_id=call.message.chat.id,
            message_id=call.message.message_id
        )
    else:
        # Show a popup alert telling them they haven't joined yet
        bot.answer_callback_query(call.id, "❌ You haven't joined the channel yet! Please join first.", show_alert=True)

if __name__ == '__main__':
    print("Bot is starting...")
    # infinity_polling keeps the bot running continuously
    bot.infinity_polling()
