import streamlit as st
from langchain_core.messages import HumanMessage
import uuid
from langgraph_backend import chatbot,retrieve_all_threads



# ---------- Helpers ---------- #
def generate_thread_id():
    return str(uuid.uuid4())


def add_thread(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)


def reset_chat():
    new_id = generate_thread_id()
    st.session_state["thread_id"] = new_id
    st.session_state["threads_data"][new_id] = []
    add_thread(new_id)


# ---------- Session State Init ---------- #
if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = retrieve_all_threads()

if "threads_data" not in st.session_state:
    st.session_state["threads_data"] = {}

# always make sure current thread exists
if st.session_state["thread_id"] not in st.session_state["threads_data"]:
    st.session_state["threads_data"][st.session_state["thread_id"]] = []

add_thread(st.session_state["thread_id"])
 

# ---------- Sidebar ---------- #
st.sidebar.title("Langgraph Chatbot")

if st.sidebar.button("New Chat"):
    reset_chat()

st.sidebar.header("My Conversation")

for tid in st.session_state["chat_threads"]:
    if st.sidebar.button(str(tid)):
        st.session_state["thread_id"] = tid


# ---------- Display Current Thread Messages ---------- #
thread = st.session_state["thread_id"]

if thread not in st.session_state["threads_data"]:
    st.session_state["threads_data"][thread] = []

messages = st.session_state["threads_data"][thread]

for message in messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# ---------- Chat Input ---------- #
user_input = st.chat_input("Type here")

if user_input:

    # store user message
    st.session_state["threads_data"][thread].append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.write(user_input)

    # stream bot reply
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_reply = ""

        for msg, meta in chatbot.stream(
            {"messages": [HumanMessage(content=user_input)]},
            config={"configurable": {"thread_id": thread}},
            stream_mode="messages",
        ):
            if hasattr(msg, "content"):
                full_reply += msg.content
                placeholder.markdown(full_reply)

    # save assistant reply
    st.session_state["threads_data"][thread].append(
        {"role": "assistant", "content": full_reply}
    )
