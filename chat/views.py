from django.shortcuts import render
from django.http import JsonResponse
import os, re, json
from dotenv import load_dotenv
import google.generativeai as genai
from django.views.decorators.csrf import csrf_exempt

load_dotenv()
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

# Initialize model (chat session created per request to avoid cross-user contamination)
model = genai.GenerativeModel('gemini-2.0-flash')

# Store chat sessions per user session
chat_sessions = {}

# TRESA shop information
TRESA_CONTEXT = """
TRESA is a customizable clothing Shopify store located at https://tresaaa.myshopify.com/

Key features:
- Customers can upload and use their own designs
- Customers can order pre-made designs from other customers (with permission)
- Customers can order from TRESA's own collection
- TRESA asks permission before posting customer designs on the Shopify site
- Focus: Customizable clothing with personalized design options

Store link: https://tresaaa.myshopify.com/
"""

def homepage(request):
    """Welcome page for the chatbot"""
    return render(request, 'chat/homepage.html')

def bot_reply_basic(message):
    msg = message.strip().lower()
    
    # Greetings - IMPROVED with direction
    if re.search(r'\b(hi|hello|hey|yo|start|begin)\b', msg):
        return """👋 Hey there! I'm TresaBot, your personal clothing assistant! 

Ready to design something unique or explore our TRESA collection? 🧵✨

You can say things like:
• "I want to upload my own design"
• "Show me community designs"  
• "What's in the TRESA collection?"
• Or just ask me anything about TRESA!"""
    
    # About TRESA - ENHANCED
    elif any(word in msg for word in ['about', 'what is tresa', 'tell me about tresa']):
        return """🧵 TRESA is where creativity meets fashion!

We're a customizable clothing store where:
👕 Your Own Designs - Upload your design and we'll make it real!
🎨 Community Designs - Browse amazing designs by other creators
🏪 TRESA Collection - Our curated, unique styles

Visit us: https://tresaaa.myshopify.com/
What would you like to explore first?"""
    
    # Custom design questions - ENHANCED
    elif any(word in msg for word in ['custom', 'my own design', 'upload design', 'personal design']):
        return """🧵 Awesome choice! Upload your custom design and we'll turn it into a TRESA masterpiece! 😎

Here's how:
1. Visit https://tresaaa.myshopify.com/
2. Upload your design to our Shopify store
3. Choose your clothing item (t-shirt, hoodie, etc.)
4. Complete your order
5. We'll create your one-of-a-kind piece! ✨

Got a design ready to upload?"""
    
    # Customer designs - ENHANCED
    elif any(word in msg for word in ['customer design', 'other people', 'community', 'browse design']):
        return """🎨 Great question! You can purchase clothing with designs from other awesome creators!

✨ Here's how it works:
- We only post customer designs after getting their permission
- You can browse and order any of these approved designs  
- The original designer gets credit for their work

🔗 Visit https://tresaaa.myshopify.com/ to browse available designs!
Want to see our community gallery?"""
    
    # TRESA collection - ENHANCED
    elif any(word in msg for word in ['tresa design', 'your design', 'collection', 'catalog']):
        return """🏪 Our TRESA Collection features our own unique designs! 

🎨 What you can do:
- Browse our curated selection
- Order items directly from our collection
- Combine our designs with your custom touches
- Mix and match to create your style

Check it out: https://tresaaa.myshopify.com/
Which style are you into?"""
    
    # Shopify link - ENHANCED
    elif any(word in msg for word in ['shop', 'website', 'link', 'url', 'where to buy', 'store', 'purchase', 'buy']):
        return """🛍️ Ready to shop? Awesome!

🔗 Visit us at: https://tresaaa.myshopify.com/

✨ At our store you can:
- Upload your custom designs
- Browse and order from our collection
- Explore amazing community designs
- Create your perfect style

What would you like to do first?"""
    
    # Help - ENHANCED
    elif any(word in msg for word in ['help', 'what can you do', 'options', 'commands']):
        return """🤖 I'm TresaBot, and I'm here to help with all things TRESA! 

Here's what I can help you with:
👕 Custom designs - Upload your own designs
🎨 Community designs - Browse other customers' designs  
🏪 TRESA Collection - See our curated designs
🛍️ Shopping - Visit https://tresaaa.myshopify.com/
❓ Questions - Ask me anything about TRESA

What would you like to know? """
    
    return None

def chatbot_response(user_message, session_key=None):
    """Generate chatbot response using Gemini AI chat session"""
    
    # Get or create chat session for this user
    if session_key is None:
        session_key = "default"
    
    if session_key not in chat_sessions:
        chat_sessions[session_key] = model.start_chat(history=[])
    
    chat = chat_sessions[session_key]
    
    prompt = f"""You are TresaBot, a helpful and friendly assistant for TRESA (a customizable clothing Shopify store).

{TRESA_CONTEXT}

Be friendly, helpful, and focus on TRESA's customizable clothing offerings. If asked about topics outside of fashion, clothing, or TRESA, politely redirect to TRESA's services.

Respond naturally and conversationally.

User: {user_message}
Assistant:"""
    
    # Send message through chat session (maintains conversation history)
    response = chat.send_message(prompt)
    return response.text

def index(request):
    return render(request, 'chat/index.html')

@csrf_exempt
def get_response(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user_message = data.get('message', '')
            print(f"Received message: {user_message}")  # Debug
            
            reply = bot_reply_basic(user_message)
            if not reply:
                api_key = os.getenv('GEMINI_API_KEY')
                if not api_key:
                    reply = "⚠️ Gemini API key not configured. Please add GEMINI_API_KEY to your .env file."
                else:
                    try:
                        # Get session key for this user
                        session_key = request.session.session_key or 'default'
                        if not request.session.session_key:
                            request.session.save()
                        
                        reply = chatbot_response(user_message, session_key=request.session.session_key)
                        if not reply:
                            reply = "Sorry, I couldn't generate a reply. How else can I help you with TRESA?"
                    except Exception as e:
                        print('Gemini error:', e)
                        reply = "Oops — I'm having trouble connecting. But I can still help! Feel free to ask about TRESA's customizable clothing, our Shopify store, or how to upload your own designs."
            
            print(f"Sending reply: {reply}")  # Debug
            return JsonResponse({'reply': reply})
        except Exception as e:
            print(f"Error in get_response: {e}")  # Debug
            return JsonResponse({'reply': f'Error: {str(e)}'}, status=500)
    return JsonResponse({'reply': 'Method not allowed'}, status=405)
