import gradio as gr
import os
import gc
import time
import json
import re
import shutil

from dotenv import load_dotenv
from groq import Groq
from graph import generate_graph

from session import create_session, delete_session
from rag import load_document, retrieve_context
from mcp import create_prompt


# -----------------------------
# Load Environment
# -----------------------------

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


# -----------------------------
# Graph Intent Keywords
# -----------------------------

GRAPH_INTENT = [
    "show graph",
    "show chart",
    "plot",
    "draw graph",
    "visualize",
    "give graph",
    "create graph",
    "display graph"
]


# -----------------------------
# Chat Function
# -----------------------------

def chat_response(message, history, file, session_state):

    if history is None:
        history = []

    if not session_state:

        history.append({
            "role": "user",
            "content": message
        })

        history.append({
            "role": "assistant",
            "content": "Please upload a document first"
        })

        return "", history, session_state

    try:

        vector_db = session_state["vector"]
        context = retrieve_context(vector_db, message)

        # -----------------------------
        # Detect Graph Intent
        # -----------------------------

        is_graph = any(
            word in message.lower()
            for word in GRAPH_INTENT
        )

        # -----------------------------
        # Detect Graph Type
        # -----------------------------

        graph_type = "line"

        if "bar" in message.lower():
            graph_type = "bar"

        elif "pie" in message.lower():
            graph_type = "pie"

        elif "scatter" in message.lower():
            graph_type = "scatter"

        elif "line" in message.lower():
            graph_type = "line"


        # -----------------------------
        # Graph Generation
        # -----------------------------

        if is_graph:

            try:

                graph_prompt = f"""
Extract year wise numerical values from:

{context}

Return format:

Year 2020 - 100
Year 2021 - 150
Year 2022 - 200
"""

                graph_response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "user", "content": graph_prompt}
                    ]
                )

                raw_data = graph_response.choices[0].message.content

                pairs = re.findall(
                    r'(\d{4}).*?(\d+(?:\.\d+)?)',
                    raw_data
                )

                if len(pairs) > 1:

                    x = [p[0] for p in pairs]
                    y = [float(p[1]) for p in pairs]

                    graph_path = generate_graph(
                        {
                            "x": x,
                            "y": y
                        },
                        title="Financial Analysis",
                        graph_type=graph_type
                    )

                    history = history + [
                        {
                            "role": "user",
                            "content": message
                        },
                        {
                            "role": "assistant",
                            "content": [
                                "Here is the generated analysis graph",
                                gr.Image(graph_path)
                            ]
                        }
                    ]

                    return "", history, session_state

            except Exception as e:
                print("Graph generation retry:", e)

        # -----------------------------
        # Normal Response
        # -----------------------------

        prompt = create_prompt(context, message)

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        answer = response.choices[0].message.content

    except Exception as e:
        answer = f"Error generating response: {str(e)}"


    history = history + [
        {
            "role": "user",
            "content": message
        },
        {
            "role": "assistant",
            "content": answer
        }
    ]

    return "", history, session_state


# -----------------------------
# Upload Processing
# -----------------------------

def process_upload(file, session_state):

    if file is None:
        yield None, """
        <div class="status-box">
        Upload a document to begin...
        </div>
        """
        return

    yield None, """
    <div class="status-box">
    Processing Document...

    <div class="skeleton"></div>
    <div class="skeleton"></div>
    <div class="skeleton"></div>

    Analyzing Deal Intelligence...
    </div>
    """

    try:

        if session_state:

            if "vector" in session_state:
                del session_state["vector"]

            gc.collect()
            time.sleep(1)

    except Exception as e:
        print("Cleanup error:", e)

    session_id, session_path = create_session()

    vector_db = load_document(file.name, session_path)

    session_state = {
        "id": session_id,
        "path": session_path,
        "vector": vector_db
    }

    yield session_state, """
    <div class="status-box">
    ✅ Document Processed Successfully  
    You can now start asking questions
    </div>
    """


# -----------------------------
# Clear Session
# -----------------------------

def clear_session(session_state):

    if session_state:

        if "vector" in session_state:
            del session_state["vector"]

        gc.collect()

        try:
            delete_session(session_state["id"])
        except:
            pass

    return None, [], """
    <div class="status-box">
    Session Cleared
    </div>
    """


# -----------------------------
# CSS
# -----------------------------

css = """
.header {
    font-size: 26px;
    font-weight: 600;
    margin-bottom: 5px;
}

.subheader {
    color: #666;
    margin-bottom: 20px;
}

.status-box {
    padding: 12px;
    border-radius: 8px;
    background: #f5f7fb;
    font-size: 14px;
}

.skeleton {
    height: 14px;
    background: linear-gradient(90deg,#eee,#f5f5f5,#eee);
    animation: shimmer 1.5s infinite;
    border-radius: 4px;
    margin-bottom: 8px;
}

@keyframes shimmer {
0% {background-position:-200px 0}
100% {background-position:200px 0}
}
"""


# -----------------------------
# UI
# -----------------------------

with gr.Blocks() as demo:

    gr.Markdown(
        """
        <div class="header">
        DealZebra AI Intelligence
        </div>

        <div class="subheader">
        Upload deal documents and generate intelligent insights instantly
        </div>
        """
    )

    with gr.Row():

        with gr.Column(scale=1):

            gr.Markdown("### Upload Document")

            file_upload = gr.File(
                label="Upload PDF",
                file_types=[".pdf"]
            )

            status = gr.Markdown(
                """
                <div class="status-box">
                Waiting for document upload...
                </div>
                """
            )

            state = gr.State(None)

            file_upload.change(
                process_upload,
                inputs=[file_upload, state],
                outputs=[state, status]
            )

            clear = gr.Button("Refresh Session")

        with gr.Column(scale=3):

            chatbot = gr.Chatbot(
                height="55vh"
            )

            msg = gr.Textbox(
                placeholder="Ask anything about the uploaded document...",
                container=False
            )

            msg.submit(
                chat_response,
                inputs=[msg, chatbot, file_upload, state],
                outputs=[msg, chatbot, state]
            )

    clear.click(
        clear_session,
        inputs=[state],
        outputs=[state, chatbot, status]
    )


demo.launch(
    theme=gr.themes.Soft(),
    css=css
)