import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai
from fastapi.middleware.cors import CORSMiddleware

# 讀取金鑰
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("⚠️ 警告：找不到 GOOGLE_API_KEY")
else:
    genai.configure(api_key=GOOGLE_API_KEY)

model = genai.GenerativeModel('gemini-2.0-flash')

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

# --- 修改開始：讀取知識庫 ---
# 定義一個變數來存知識
TAX_KNOWLEDGE = ""

# 在伺服器啟動時，讀取 knowledge.txt
try:
    with open("knowledge.txt", "r", encoding="utf-8") as f:
        TAX_KNOWLEDGE = f.read()
    print("✅ 成功載入稅務知識庫！")
except Exception as e:
    print(f"⚠️ 無法讀取知識庫: {e}")
    TAX_KNOWLEDGE = "目前無法讀取詳細稅務規則，請依據一般常識回答。"
# --- 修改結束 ---

@app.get("/")
def read_root():
    return {"status": "Server is running"}

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        user_message = request.message
        
        # --- 修改開始：RAG 提示詞工程 ---
        # 我們把知識庫 + 使用者問題，組合成一個超級指令
        prompt = f"""
你是一位專業的台灣移工稅務顧問。請「嚴格根據」以下的【稅務知識庫】內容來回答使用者的問題。
如果知識庫裡沒有答案，請誠實說「資料庫中無相關資訊，建議諮詢國稅局」，不要自己編造法規。

【稅務知識庫】：
{TAX_KNOWLEDGE}

【使用者問題】：
{user_message}

回答要求：
1. 請用繁體中文。
2. 語氣親切、簡單易懂。
3. 直接引用知識庫中的數據（如 183 天、6%、18%）。
"""
        # --- 修改結束 ---

        response = model.generate_content(prompt)
        return {"reply": response.text}
        
    except Exception as e:
        print(f"錯誤: {e}")
        raise HTTPException(status_code=500, detail=str(e))