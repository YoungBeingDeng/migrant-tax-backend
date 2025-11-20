import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import google.generativeai as genai
from fastapi.middleware.cors import CORSMiddleware

# --- 修改開始 ---
# 從環境變數讀取金鑰 (更安全)
# 如果讀不到 (例如在本地測試沒設定)，就印出警告
GOOGLE_API_KEY = os.environ.get("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    print("⚠️ 警告：找不到 GOOGLE_API_KEY，AI 功能將無法使用")
else:
    genai.configure(api_key=GOOGLE_API_KEY)
# --- 修改結束 ---

# 選擇模型 (使用你剛剛測試成功的 2.0 Flash)
model = genai.GenerativeModel('gemini-2.0-flash')

# 2. 建立 FastAPI APP
app = FastAPI()

# 3. 設定 CORS (允許跨網域連線)
# 這一步非常重要！這讓你的 Vercel 前端可以連到這裡
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允許所有來源 (開發階段先全開)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 定義資料格式 (前端傳過來的資料長怎樣)
class ChatRequest(BaseModel):
    message: str

# 4. 建立 API 接口
@app.get("/")
def read_root():
    return {"status": "Server is running", "message": "Hello from Migrant Tax AI Backend!"}

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        user_message = request.message
        print(f"收到問題: {user_message}")
        
        # 發送給 Gemini
        response = model.generate_content(user_message)
        bot_reply = response.text
        
        print(f"AI 回答: {bot_reply[:50]}...") # 只印前50字避免洗版
        return {"reply": bot_reply}
        
    except Exception as e:
        print(f"錯誤: {e}")
        raise HTTPException(status_code=500, detail=str(e))