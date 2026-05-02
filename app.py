import streamlit as st
import google.generativeai as genai
import random

# --- 1. إعدادات الصفحة والجماليات ---
st.set_page_config(page_title="منصة التعلّم باللعب", page_icon="🎮", layout="centered")

# إضافة تنسيق CSS مخصص لجعل الواجهة مبهجة
st.markdown("""
    <style>
    .stApp { background-color: #f0f2f6; }
    .main-title { color: #2E4053; text-align: center; font-family: 'Arial'; }
    .score-box { background-color: #ffffff; padding: 20px; border-radius: 15px; border: 2px solid #3498db; }
    </style>
    """, unsafe_allow_html=True)

# --- 2. إعداد مفاتيح الاتصال (API) ---
# تأكدي من إضافة المفتاح في ملف secrets.toml أو إعدادات Streamlit Cloud
try:
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
    model = genai.GenerativeModel('gemini-pro')
except:
    st.error("⚠️ لم يتم العثور على مفتاح API. تأكدي من ضبط الإعدادات.")

# --- 3. تهيئة مخزن البيانات (Session State) ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "score" not in st.session_state:
    st.session_state.score = 0
if "user_level" not in st.session_state:
    st.session_state.user_level = "مستكشف مبتدئ 🌱"

# --- 4. الشريط الجانبي (Sidebar) - لوحة التحكم ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3069/3069172.png", width=100)
    st.title("🏆 لوحة الأبطال")
    st.metric(label="نقاطك الحالية", value=st.session_state.score)
    st.info(f"الرتبة: {st.session_state.user_level}")
    
    st.divider()
    st.subheader("🎡 ركن الترفيه السريع")
    if st.button("🧩 لغز سريع"):
        st.session_state.fun_mode = "riddle"
        st.toast("جاري تحضير لغز ذكي...")
    if st.button("😂 نكتة تعليمية"):
        st.session_state.fun_mode = "joke"
        st.toast("نكتة في الطريق!")

# --- 5. الواجهة الرئيسية باستخدام التبويبات ---
st.markdown("<h1 class='main-title'>🎮 شات بوت التعلّم باللعب</h1>", unsafe_allow_html=True)
tab1, tab2 = st.tabs(["💬 رحلة التعلّم", "🏆 المهام والإنجازات"])

with tab1:
    # عرض الرسائل
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # محرك الدردشة
    if prompt := st.chat_input("ماذا سنكتشف اليوم؟"):
        # عرض رسالة المستخدم
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # تحضير تعليمات النظام (System Prompt)
        system_instruction = f"""
        أنت رفيق تعليمي ذكي لمشروع 'التعلم باللعب'.
        حول الدرس إلى قصة أو تحدي. 
        إذا كانت إجابة المستخدم صحيحة، أضف كلمة [WIN] في نهاية ردك.
        اجعل أسلوبك مرحاً ومليئاً بالرموز التعبيرية.
        الرصيد الحالي للمستخدم: {st.session_state.score}
        """

        with st.chat_message("assistant"):
            full_prompt = f"{system_instruction}\nالمستخدم يقول: {prompt}"
            response = model.generate_content(full_prompt)
            response_text = response.text
            
            # منطق النقاط والاحتفال
            if "[WIN]" in response_text:
                st.session_state.score += 20
                response_text = response_text.replace("[WIN]", "🎊 مذهل! +20 نقطة!")
                st.balloons()
            
            st.markdown(response_text)
            st.session_state.messages.append({"role": "assistant", "content": response_text})

with tab2:
    st.header("🌟 سجل إنجازاتك")
    st.write("كلما تفاعلت أكثر، زادت رتبتك في المنصة!")
    
    # محاكاة لشريط التقدم
    progress = min(st.session_state.score / 100, 1.0)
    st.progress(progress)
    st.write(f"أنت الآن على بعد {100 - st.session_state.score} نقطة من المستوى التالي!")
    
    # تحديث الرتبة برمجياً
    if st.session_state.score >= 100:
        st.session_state.user_level = "عبقري متوهج 🔥"
    elif st.session_state.score >= 50:
        st.session_state.user_level = "باحث مغامر 🏹"

# --- 6. منطق الألغاز والنكات (المنبثقة) ---
if "fun_mode" in st.session_state:
    with st.expander("✨ فقرة التسلية الآن!", expanded=True):
        if st.session_state.fun_mode == "riddle":
            res = model.generate_content("أعطني لغزاً تعليمياً صعباً ومشوقاً.")
            st.write(res.text)
        else:
            res = model.generate_content("أعطني نكتة مضحكة عن الدراسة أو التكنولوجيا.")
            st.write(res.text)
        del st.session_state.fun_mode