import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai
from fastapi.middleware.cors import CORSMiddleware

# 讀取環境變數中的 API Key
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("⚠️ 警告：找不到 GOOGLE_API_KEY")
else:
    genai.configure(api_key=GOOGLE_API_KEY)

# 使用 Gemini 2.0 Flash 模型
model = genai.GenerativeModel('gemini-2.0-flash')

app = FastAPI()

# 設定 CORS，允許前端連線
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 定義請求資料模型 (新增 language) ---
class ChatRequest(BaseModel):
    message: str
    language: str = "zh"  # 預設為中文

# --- 載入知識庫 ---
TAX_KNOWLEDGE = ""
try:
    # 嘗試讀取 knowledge.txt
    with open("knowledge.txt", "r", encoding="utf-8") as f:
        TAX_KNOWLEDGE = f.read()
    print("✅ 成功載入稅務知識庫！")
except Exception as e:
    print(f"⚠️ 無法讀取知識庫: {e}")
    TAX_KNOWLEDGE = "目前無法讀取詳細稅務規則，請依據一般常識回答。"


@app.get("/")
def read_root():
    return {"status": "Server is running"}


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        user_message = request.message
        user_lang_code = request.language

        # --- 定義語言對照表 ---
        lang_map = {
            "zh": "Traditional Chinese (繁體中文)",
            "en": "English",
            "vi": "Vietnamese (Tiếng Việt)",
            "id": "Indonesian (Bahasa Indonesia)",
            "th": "Thai (ภาษาไทย)"
        }
        # 取得目標語言名稱
        target_language = lang_map.get(user_lang_code, "Traditional Chinese")

        # --- 建構 RAG Prompt (強制要求用目標語言回答) ---
        prompt = f"""
你是一位專業的台灣移工稅務顧問。
請閱讀以下的【中文稅務知識庫】，並針對【使用者問題】進行回答。

重要規則：
1. 知識庫內容雖然是中文的，但請你務必使用「{target_language}」來回答使用者。
2. 即使使用者的問題是中文，如果目標語言設定為 {target_language}，也要翻譯成 {target_language} 回答。
3. 語氣要親切、簡單易懂，適合外籍移工閱讀。
4. 請嚴格依據知識庫內容回答，不要編造法律。

【稅務知識庫 (Source Context)】：
{TAX_KNOWLEDGE}

【使用者問題】：
{user_message}

請開始用 {target_language} 回答：
"""

        # 發送給 AI
        response = model.generate_content(prompt)
        return {"reply": response.text}

    except Exception as e:
        print(f"錯誤: {e}")
        raise HTTPException(status_code=500, detail=str(e))