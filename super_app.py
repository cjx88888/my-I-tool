import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import streamlit as st
from openai import OpenAI

st.set_page_config(page_title="超级AI助手", page_icon="🚀", layout="wide")
st.title("🚀 我的超级 AI 效率工作台")

# 1. 左侧侧边栏：设置区
with st.sidebar:
    st.header("⚙️ 全局设置")
    api_key =st.secrets["DEEPSEEK_KEY"]

    st.markdown("---")
    st.header("🛠️ 选择工具模式")
    app_mode = st.selectbox(
        "你想让我干什么？",
        ["💬 自由聊天", "📄 智能读文件", "🌐 日语翻译官"]
    )

    if app_mode == "💬 自由聊天":
        persona = st.selectbox("AI 性格", ["幽默大师", "暴躁老哥", "温柔学姐"])

if not api_key:
    st.error("🚨 系统配置错误：未找到后台 API Key。请联系管理员！")
    st.stop()

client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")

# 2. 根据左侧选择的不同模式，展示不同的界面
if app_mode == "💬 自由聊天":
    st.subheader("💬 自由聊天室")

    # 初始化记忆盒子
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # 清空对话的按钮
    if st.button("🗑️ 清空当前对话"):
        st.session_state.messages = []
        st.rerun()

    # 展示历史记录
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # 底部聊天输入框
    user_input = st.chat_input("说点什么吧...")
    if user_input:
        with st.chat_message("user"):
            st.write(user_input)
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.spinner("思考中..."):
            response = client.chat.completions.create(
                model="deepseek-chat",
                messages=[{"role": "system", "content": f"你是{persona}。"}] + st.session_state.messages
            )
            reply = response.choices[0].message.content

            with st.chat_message("assistant"):
                st.write(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})

elif app_mode == "📄 智能读文件":
    # （这里保留你之前的读文件代码，我没动它）
    st.subheader("📄 文件分析中心")
    uploaded_file = st.file_uploader("上传一个 TXT 文件", type=["txt"])
    if uploaded_file is not None:
        text_content = uploaded_file.getvalue().decode("utf-8")
        st.success(f"文件读取成功！共 {len(text_content)} 字")
        action = st.text_input("你想对文件做什么？", placeholder="例如：总结核心观点、提取人名...")
        if st.button("开始处理"):
            with st.spinner("AI 正在疯狂阅读..."):
                res = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system", "content": "你是文档分析助手。"},
                        {"role": "user", "content": f"文件内容：\n{text_content}\n\n任务：{action}"}
                    ]
                )
                st.write(res.choices[0].message.content)

elif app_mode == "🌐 日语翻译官":
    # （这里保留你之前的翻译代码，我没动它）
    st.subheader("🌐 中日互译中心")
    text_to_translate = st.text_area("请输入要翻译的内容（支持长段落）：")
    if st.button("一键翻译"):
        if text_to_translate:
            with st.spinner("翻译官正在推敲用词..."):
                res = client.chat.completions.create(
                    model="deepseek-chat",
                    messages=[
                        {"role": "system",
                         "content": "你是精通中日双语的高级翻译。如果用户输入中文，请翻译成地道的日语；如果输入日语，请翻译成流畅的中文。只输出翻译结果。"},
                        {"role": "user", "content": text_to_translate}
                    ]
                )
                st.success("翻译完成：")
                st.write(res.choices[0].message.content)
        else:
            st.warning("请先输入内容！")
