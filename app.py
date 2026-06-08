import re
from collections import Counter
from datetime import datetime
import streamlit as st


STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "of", "on", "or", "that", "the", "this", "to", "was", "were",
    "will", "with", "we", "you", "our", "their", "they", "them", "but", "not", "can",
    "if", "so", "then", "there", "about", "into", "than", "also", "next", "today"
}

ACTION_WORDS = [
    "action", "todo", "to-do", "follow up", "follow-up", "owner", "assigned",
    "need to", "needs to", "must", "should", "will", "send", "prepare", "review",
    "schedule", "create", "update", "share", "confirm", "finish"
]

DECISION_WORDS = [
    "decided", "decision", "agreed", "approved", "confirmed", "resolved",
    "we will", "we'll", "chosen", "selected", "finalized", "go with"
]


st.set_page_config(
    page_title="AI Meeting Assistant",
    page_icon="AM",
    layout="wide",
)


@st.cache_data
def split_sentences(text: str) -> list[str]:
    """Break long meeting text into readable sentences."""
    clean_text = re.sub(r"\s+", " ", text.strip())
    if not clean_text:
        return []
    return [sentence.strip() for sentence in re.split(r"(?<=[.!?])\s+", clean_text) if sentence.strip()]


def tokenize(text: str) -> list[str]:
    """Turn text into simple lowercase words."""
    return re.findall(r"[a-zA-Z']+", text.lower())


def extract_keywords(text: str, limit: int = 8) -> list[str]:
    """Find repeated important words, skipping common words like 'the' and 'and'."""
    words = [word for word in tokenize(text) if len(word) > 2 and word not in STOP_WORDS]
    return [word for word, _count in Counter(words).most_common(limit)]


def summarize_meeting(text: str, max_sentences: int = 4) -> list[str]:
    """Create a simple extractive summary by selecting high-scoring sentences."""
    sentences = split_sentences(text)
    if len(sentences) <= max_sentences:
        return sentences

    words = [word for word in tokenize(text) if len(word) > 2 and word not in STOP_WORDS]
    word_scores = Counter(words)

    scored_sentences = []
    for index, sentence in enumerate(sentences):
        sentence_words = [word for word in tokenize(sentence) if word not in STOP_WORDS]
        if not sentence_words:
            continue
        score = sum(word_scores[word] for word in sentence_words) / len(sentence_words)
        scored_sentences.append((score, index, sentence))

    best_sentences = sorted(scored_sentences, reverse=True)[:max_sentences]
    return [sentence for _score, _index, sentence in sorted(best_sentences, key=lambda item: item[1])]


def find_matching_sentences(text: str, keywords: list[str]) -> list[str]:
    """Return sentences that contain any word or phrase from a keyword list."""
    matches = []
    for sentence in split_sentences(text):
        lower_sentence = sentence.lower()
        if any(keyword in lower_sentence for keyword in keywords):
            matches.append(sentence)
    return matches


def make_markdown_report(title: str, text: str, summary: list[str], actions: list[str], decisions: list[str], keywords: list[str]) -> str:
    """Build a downloadable meeting report in Markdown format."""
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    def bullet_list(items: list[str], empty_message: str) -> str:
        if not items:
            return f"- {empty_message}"
        return "\n".join(f"- {item}" for item in items)

    return f"""# {title}

Generated: {created_at}

## Summary
{bullet_list(summary, "No summary available yet.")}

## Action Items
{bullet_list(actions, "No action items detected.")}

## Decisions
{bullet_list(decisions, "No decisions detected.")}

## Keywords
{bullet_list(keywords, "No keywords detected.")}

## Original Notes
{text.strip()}
"""


st.title("AI Meeting Assistant")
st.caption("Version 1: paste or upload meeting notes, then generate a clear meeting report.")

with st.sidebar:
    st.header("Meeting setup")
    meeting_title = st.text_input("Meeting title", value="Team Meeting")
    summary_length = st.slider("Summary length", min_value=2, max_value=8, value=4)
    st.divider()
    st.write("This first version uses local Python logic, so you do not need an API key.")

uploaded_file = st.file_uploader("Upload a .txt meeting transcript or notes file", type=["txt"])

uploaded_text = ""
if uploaded_file is not None:
    uploaded_text = uploaded_file.read().decode("utf-8", errors="ignore")

notes = st.text_area(
    "Meeting transcript or notes",
    value=uploaded_text,
    height=260,
    placeholder="Paste meeting notes here. Example: Sarah will send the project timeline by Friday. The team agreed to launch the beta next month.",
)

analyze_button = st.button("Generate meeting report", type="primary")

if analyze_button:
    if not notes.strip():
        st.warning("Please paste meeting notes or upload a text file first.")
    else:
        summary = summarize_meeting(notes, max_sentences=summary_length)
        actions = find_matching_sentences(notes, ACTION_WORDS)
        decisions = find_matching_sentences(notes, DECISION_WORDS)
        keywords = extract_keywords(notes)
        report = make_markdown_report(meeting_title, notes, summary, actions, decisions, keywords)

        st.success("Meeting report generated.")

        metric_1, metric_2, metric_3, metric_4 = st.columns(4)
        metric_1.metric("Words", len(tokenize(notes)))
        metric_2.metric("Summary points", len(summary))
        metric_3.metric("Action items", len(actions))
        metric_4.metric("Decisions", len(decisions))

        tab_summary, tab_actions, tab_decisions, tab_report = st.tabs([
            "Summary", "Action Items", "Decisions", "Full Report"
        ])

        with tab_summary:
            st.subheader("Summary")
            for item in summary:
                st.write(f"- {item}")

            st.subheader("Keywords")
            if keywords:
                st.write(", ".join(keywords))
            else:
                st.write("No keywords detected.")

        with tab_actions:
            st.subheader("Action Items")
            if actions:
                for item in actions:
                    st.checkbox(item, value=False)
            else:
                st.info("No action items detected. Try using words like 'will', 'follow up', 'send', or 'review'.")

        with tab_decisions:
            st.subheader("Decisions")
            if decisions:
                for item in decisions:
                    st.write(f"- {item}")
            else:
                st.info("No decisions detected. Try using words like 'agreed', 'decided', or 'approved'.")

        with tab_report:
            st.subheader("Markdown Report")
            st.code(report, language="markdown")
            st.download_button(
                label="Download report",
                data=report,
                file_name=f"{meeting_title.lower().replace(' ', '-')}-report.md",
                mime="text/markdown",
            )
else:
    st.info("Add meeting notes, then click Generate meeting report.")

