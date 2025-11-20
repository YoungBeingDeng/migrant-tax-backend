import google.generativeai as genai

# 1. 設定金鑰 (請把你的 API Key 貼在引號裡面)
GOOGLE_API_KEY = "AIzaSyBJYxfrpS9Ux41GfA2o9hn1Q1aMTMRTAEU"
genai.configure(api_key=GOOGLE_API_KEY)

# 2. 選擇模型 (使用免費且快速的 Gemini 1.5 Flash)
model = genai.GenerativeModel('gemini-2.0-flash')

# 3. 準備問題
question = "我是剛到台灣的外籍移工，請問我的薪水如果不到基本工資，需要扣稅嗎？請用繁體中文簡單回答。"

print(f"正在詢問 Gemini: {question} ...")
print("-" * 30)

# 4. 發送給 Google 並取得回答
try:
    response = model.generate_content(question)
    print(response.text)
    print("-" * 30)
    print("🎉 測試成功！AI 大腦連線正常！")
except Exception as e:
    print("❌ 發生錯誤：", e)