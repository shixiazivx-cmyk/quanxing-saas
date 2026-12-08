import streamlit as st
import requests
import os
# 优先读取云端配置的环境变量，如果没有（比如在本地跑），就默认连本地
# ================= 页面全局配置 =================
st.set_page_config(
    page_title="全幸 - 企业级智能文档审计平台",
    page_icon="🍀",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

# ================= 状态管理 =================
if "token" not in st.session_state:
    st.session_state.token = None
if "email" not in st.session_state:
    st.session_state.email = None
if "show_register" not in st.session_state:
    st.session_state.show_register = False

# ================= 左侧侧边栏（登录与控制台） =================
with st.sidebar:
    st.title("🍀 全幸 SaaS 控制台")
    st.markdown("---")
    
    # 1. 未登录状态：显示登录/注册表单
    if st.session_state.token is None:
        st.subheader("账号登录")
        email = st.text_input("邮箱", placeholder="test2@test.com")
        password = st.text_input("密码", type="password", placeholder="123456")
        
        col1, col2 = st.columns(2)
        
        # 登录逻辑
        if col1.button("登录", use_container_width=True):
            response = requests.post(
                f"{API_BASE_URL}/auth/login",
                json={"email": email, "password": password}
            )
            if response.status_code == 200:
                st.session_state.token = response.json()["access_token"]
                st.session_state.email = email
                st.session_state.show_register = False # 登录成功关闭注册页
                st.success("登录成功！")
                st.rerun()
            else:
                st.error("登录失败，请检查账号密码。")
                
        # 切换注册表单逻辑
        if col2.button("注册新账号", use_container_width=True):
            st.session_state.show_register = not st.session_state.show_register
            st.rerun()

        # 如果用户点击了注册，展示注册表单
        if st.session_state.show_register:
            st.markdown("---")
            st.subheader("📝 注册新租户")
            reg_email = st.text_input("注册邮箱", key="reg_email", placeholder="例如：boss@company.com")
            reg_password = st.text_input("设置密码", type="password", key="reg_password")
            reg_tenant = st.text_input("公司/团队名称", key="reg_tenant", placeholder="例如：全幸科技有限公司")
            
            if st.button("确认注册", use_container_width=True):
                if not reg_email or not reg_password or not reg_tenant:
                    st.warning("请填写完整的注册信息。")
                else:
                    response = requests.post(
                        f"{API_BASE_URL}/auth/register",
                        json={"email": reg_email, "password": reg_password, "tenant_name": reg_tenant}
                    )
                    if response.status_code == 200:
                        st.success("🎉 注册成功！请在上方使用新账号登录。")
                        st.session_state.show_register = False
                        st.rerun()
                    else:
                        st.error(f"注册失败：{response.json().get('detail', '未知错误')}")

    # 2. 已登录状态：显示文档上传区
    else:
        st.success(f"已登录：{st.session_state.email}")
        
        st.subheader("📁 知识库管理")
        uploaded_file = st.file_uploader(
            "请导入您的审计文档", 
            type=["pdf", "docx", "txt"],
            help="支持 PDF、Word 和 TXT 格式"
        )
        
        if uploaded_file is not None:
            if st.button("开始解析并入库", use_container_width=True):
                with st.spinner("AI 正在深度阅读您的文档，这可能需要几分钟..."):
                    headers = {"Authorization": f"Bearer {st.session_state.token}"}
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    
                    response = requests.post(f"{API_BASE_URL}/documents/upload", headers=headers, files=files)
                    
                    if response.status_code == 200:
                        data = response.json()
                        st.success(f"✅ 解析成功！已生成 {data['chunks_count']} 个知识片段。")
                    else:
                        st.error(f"解析失败：{response.text}")
        
        st.markdown("---")
        # 已上传文档列表
        st.subheader("📚 已导入文档")
        headers = {"Authorization": f"Bearer {st.session_state.token}"}
        doc_res = requests.get(f"{API_BASE_URL}/documents/list", headers=headers)
        if doc_res.status_code == 200:
            docs = doc_res.json().get("documents", [])
            if docs:
                for doc in docs:
                    st.markdown(f"- {doc}")
            else:
                st.info("暂无文档，请先上传。")
                
        # 退出登录
        if st.button("退出登录", use_container_width=True):
            st.session_state.token = None
            st.session_state.email = None
            st.session_state.messages = []
            st.session_state.show_register = False
            st.rerun()

# ================= 右侧主界面（聊天区） =================
if st.session_state.token is None:
    st.title("👋 欢迎使用全幸 SaaS")
    st.info("请在左侧边栏登录您的账号以开始使用。")
else:
    st.title("💬 全幸智能问答助手")
    
    # 1. 初始化聊天记录
    if "messages" not in st.session_state:
        st.session_state.messages = []
        st.session_state.messages.append({
            "role": "assistant", 
            "content": "您好！我是全幸文档审计专家。请在左侧导入文档，然后在下方输入您的问题。", 
            "sources": []
        })

    # 2. 渲染历史聊天记录
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("sources"):
                with st.expander("📄 查看引用的原文片段"):
                    for src in msg["sources"]:
                        st.markdown(f"- `{src}`")

    # 3. 底部输入框与交互逻辑
    if prompt := st.chat_input("请输入您的问题，按回车发送..."):
        # 展示用户提问
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 调用后端接口生成回答
        with st.chat_message("assistant"):
            with st.spinner("AI 正在查阅文档..."):
                headers = {"Authorization": f"Bearer {st.session_state.token}"}
                try:
                    response = requests.post(
                        f"{API_BASE_URL}/chat/search", 
                        headers=headers, 
                        json={"query": prompt},
                        timeout=60
                    )
                    
                    if response.status_code == 200:
                        data = response.json()
                        answer = data.get("answer", "抱歉，没有找到答案。")
                        sources = data.get("source_files", [])
                        
                        st.markdown(answer)
                        if sources:
                            with st.expander("📄 查看引用的原文片段"):
                                for src in sources:
                                    st.markdown(f"- `{src}`")
                        
                        st.session_state.messages.append({"role": "assistant", "content": answer, "sources": sources})
                    else:
                        st.error(f"请求失败：{response.text}")
                except requests.exceptions.RequestException as e:
                    st.error(f"网络连接异常，请确认后端服务是否开启：{e}")