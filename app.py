"""Web entry point. Run with: python app.py"""

from pathlib import Path

from flask import Flask, render_template, request

from note_assistant import NoteAssistant


BASE_DIR = Path(__file__).resolve().parent


def create_app(notes_dir=None):
    app = Flask(__name__)
    assistant = NoteAssistant(notes_dir or BASE_DIR / "notes")

    @app.route("/", methods=["GET", "POST"])
    def home():
        question = ""
        hits = []
        answer = None
        error = None
        mode = "search"

        if request.method == "POST":
            question = request.form.get("question", "").strip()
            mode = request.form.get("mode", "search")
            if not question:
                error = "Please enter a question."
            elif len(question) > 300:
                error = "Keep the question under 300 characters."
            else:
                hits = assistant.search(question)
                if mode == "answer":
                    try:
                        answer = assistant.generate_answer(question, hits)
                    except RuntimeError as exc:
                        error = str(exc)

        return render_template(
            "index.html",
            question=question,
            hits=hits,
            answer=answer,
            error=error,
            mode=mode,
            source_count=assistant.source_count,
            chunk_count=assistant.chunk_count,
        )

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
