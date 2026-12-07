import os
from pathlib import Path

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from langchain_redis import RedisChatMessageHistory

load_dotenv()

# Configuration
OLLAMA_URL = os.getenv("OLLAMA_BASE_URL")
CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL")
EMBEDDING_MODEL = os.getenv("OLLAMA_EMBEDDING_MODEL")

DOCUMENTS_DIR = Path("documents")
STORAGE_DIR = Path("storage")

# Initialize models
embeddings = OllamaEmbeddings(
    model=EMBEDDING_MODEL,
    base_url=OLLAMA_URL
)

llm = ChatOllama(
    model=CHAT_MODEL,
    base_url=OLLAMA_URL,
    temperature=0
)


def load_documents():
    documents = []

    for pdf_file in DOCUMENTS_DIR.glob("*.pdf"):
        loader = PyPDFLoader(str(pdf_file))
        documents.extend(loader.load())

    if not documents:
        raise ValueError("No PDF documents found in documents folder.")

    print(f"Loaded {len(documents)} pages.")
    return documents


def create_vectorstore():
    documents = load_documents()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks.")

    vectorstore = FAISS.from_documents(chunks, embeddings)

    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(STORAGE_DIR / "faiss_index"))

    print("FAISS index created and saved.")
    return vectorstore


def load_vectorstore():
    index_path = STORAGE_DIR / "faiss_index"

    if (index_path / "index.faiss").exists():
        print("Loading existing FAISS index...")
        return FAISS.load_local(
            str(index_path),
            embeddings,
            allow_dangerous_deserialization=True
        )

    return create_vectorstore()


def ask_question(question, chat_history, retriever):

    # Get previous conversation from Redis
    previous_messages = chat_history.messages

    # Rewrite follow-up questions
    rewrite_prompt = ChatPromptTemplate.from_messages([
        ("system", "Rewrite the latest question as a standalone question using the conversation history. If it is already standalone, return it unchanged. Return only the question."),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}")
    ])

    rewritten_question = (rewrite_prompt | llm).invoke({
        "chat_history": previous_messages,
        "question": question
    }).content

    # Retrieve relevant document chunks
    relevant_docs = retriever.invoke(rewritten_question)

    print("\n--- RETRIEVED DOCUMENTS ---")

    for i, doc in enumerate(relevant_docs):
        print(f"\nChunk {i + 1}:")
        print("Source:", doc.metadata)
        print("Content:", doc.page_content)

    context = "\n\n".join(
        doc.page_content for doc in relevant_docs
    )

    # Generate answer
    prompt = ChatPromptTemplate.from_messages([
        ("system", """
You are a company knowledge assistant.
Answer using the provided document context and conversation history.
If the answer is not available in the documents, say so clearly.
Do not invent information.

Document context:
{context}
"""),
        MessagesPlaceholder("chat_history"),
        ("human", "{question}")
    ])

    answer = (prompt | llm).invoke({
        "context": context,
        "chat_history": previous_messages,
        "question": question
    }).content

    # Save conversation in Redis
    chat_history.add_user_message(question)
    chat_history.add_ai_message(answer)
    print("\n--- REDIS CHAT HISTORY ---")

    # Handle exact previous-question requests
    if "repeat my first question" in question.lower():
        user_messages = [
            msg.content
            for msg in chat_history.messages
            if msg.type == "human"
        ]

        if len(user_messages) >= 2:
            return f'Your first question was: "{user_messages[0]}"'

    return answer

def main():
    print("\nStarting Conversational RAG...")

    vectorstore = load_vectorstore()
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})

    chat_history = RedisChatMessageHistory(
    session_id="user-session-1",
    redis_url="redis://redis:6379"
)

    print("\nAssistant ready! Type 'exit' to stop.")

    while True:
        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        if not question:
            continue

        try:
            answer = ask_question(
                question,
                chat_history,
                retriever
            )
            print("\nAssistant:", answer)

        except Exception as error:
            print("Error:", error)
            print("Hailing back to the main loop. Please try again.")


if __name__ == "__main__":
    main()