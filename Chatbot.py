import os

from openai import OpenAI
import streamlit as st

with st.sidebar:
    st.markdown("[获取 DeepSeek API 密钥](https://platform.deepseek.com/)")
    st.markdown("[查看源代码](https://github.com/streamlit/llm-examples/blob/main/Chatbot.py)")
    st.markdown(
        "[![在 GitHub Codespaces 中打开](https://github.com/codespaces/badge.svg)](https://codespaces.new/streamlit/llm-examples?quickstart=1)"
    )
    st.divider()
    sidebar_api_key = st.text_input(
        "DeepSeek API Key",
        type="password",
        help="优先使用此处输入；留空则读取系统环境变量 DEEPSEEK_API_KEY。",
    )

st.title("💬 聊天助手")
st.caption("🚀 由 DeepSeek 驱动的 Streamlit 聊天应用")

welcome = "您好，有什么可以帮您？"
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "assistant", "content": welcome, "char_count": len(welcome)}
    ]

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg["role"] == "assistant" and "char_count" in msg:
            st.caption(f"本段回复共 **{msg['char_count']}** 个字符")

if prompt := st.chat_input(placeholder="输入消息…"):
    api_key = (sidebar_api_key or "").strip() or os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        st.info("请在侧边栏填写 DeepSeek API Key，或在系统环境变量中设置 DEEPSEEK_API_KEY 后继续。")
        st.stop()

    client = OpenAI(api_key=api_key, base_url="https://api.deepseek.com")
    st.session_state.messages.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    api_messages = [
        {"role": m["role"], "content": m["content"]} for m in st.session_state.messages
    ]
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=api_messages,
        )
        reply = response.choices[0].message.content
    except Exception as e:
        msg = str(e)
        if "Error code: 402" in msg and "Insufficient Balance" in msg:
            st.error(
                "DeepSeek 返回 402：Insufficient Balance（余额/配额不足）。\n\n"
                "请登录 DeepSeek 控制台充值/开通套餐后重试。"
            )
            st.stop()
        st.exception(e)
        st.stop()
    char_count = len(reply)
    st.session_state.messages.append(
        {"role": "assistant", "content": reply, "char_count": char_count}
    )
    with st.chat_message("assistant"):
        st.write(reply)
        st.caption(f"本段回复共 **{char_count}** 个字符")
