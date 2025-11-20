import google.generativeai as genai

# 請貼上你的 API Key
GOOGLE_API_KEY = "AIzaSyBJYxfrpS9Ux41GfA2o9hn1Q1aMTMRTAEU"
genai.configure(api_key=GOOGLE_API_KEY)

print("正在查詢您的 API Key 可用的模型列表...")
print("-" * 30)

try:
    for m in genai.list_models():
        # 只列出可以生成文字(generateContent)的模型
        if 'generateContent' in m.supported_generation_methods:
            print(f"✅ 可用模型: {m.name}")
except Exception as e:
    print("❌ 查詢失敗:", e)

print("-" * 30)