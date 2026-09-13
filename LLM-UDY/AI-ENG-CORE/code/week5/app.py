import gradio as gr
from dotenv import load_dotenv
from gradio.themes import Soft

from implementation.answer import answer_question

load_dotenv(override=True)


def message_text(content) -> str:
    """Gradio 6 Chatbot may pass content as a string or a list of typed parts."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, str):
                parts.append(item)
            elif isinstance(item, dict) and item.get("text"):
                parts.append(str(item["text"]))
        return "\n".join(parts)
    return str(content)


def normalize_history(history: list[dict]) -> list[dict]:
    return [{"role": m["role"], "content": message_text(m["content"])} for m in history]


def format_context(context):
    result = "<h2 style='color: #ff7800;'>Relevant Context</h2>\n\n"
    for doc in context:
        result += f"<span style='color: #ff7800;'>Source: {doc.metadata['source']}</span>\n\n"
        result += doc.page_content + "\n\n"
    return result


def chat(history):
    normalized = normalize_history(history)
    last_message = normalized[-1]["content"]
    prior = normalized[:-1]
    answer, context = answer_question(last_message, prior)
    history = list(history) + [{"role": "assistant", "content": answer}]
    return history, format_context(context)


def main():
    def put_message_in_chatbot(message, history):
        return "", history + [{"role": "user", "content": message}]

    theme = Soft(font=["Inter", "system-ui", "sans-serif"])

    with gr.Blocks(title="T-REX RIDERS") as ui:
        gr.Markdown("# T-REX RIDERS ASSISTANT\nAsk me anything about T-Rex Riders!")

        with gr.Row():
            with gr.Column(scale=1):
                chatbot = gr.Chatbot(
                    label="💬 Conversation", height=600, buttons=["copy"]
                )
                message = gr.Textbox(
                    label="Your Question",
                    placeholder="Ask me anything about T-Rex Riders...",
                    show_label=False,
                )

            with gr.Column(scale=1):
                context_markdown = gr.Markdown(
                    label="📚 Retrieved Context",
                    value="*Retrieved context will appear here*",
                    container=True,
                    height=600,
                )

        message.submit(
            put_message_in_chatbot, inputs=[message, chatbot], outputs=[message, chatbot]
        ).then(chat, inputs=chatbot, outputs=[chatbot, context_markdown])

    ui.launch(theme=theme, inbrowser=True)


if __name__ == "__main__":
    main()
