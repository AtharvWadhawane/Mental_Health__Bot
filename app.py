from flask import Flask, render_template, jsonify, request
from src.helper import download_HF_embeddings
from langchain_pinecone import PineconeVectorStore
from langchain_google_genai import ChatGoogleGenerativeAI  
from langchain.chains import create_retrieval_chain
from langchain.chains.combine_documents import create_stuff_documents_chain
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
from src.prompt import *
import os
import re  
import base64
from io import BytesIO
from PIL import Image
from models.Loader import PredictImg, ConfidenceScore  

# ---- Flask App Initialization ----
app = Flask(__name__)

# ---- Load Environment Variables ----
load_dotenv()

PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not PINECONE_API_KEY or not GEMINI_API_KEY:
    raise ValueError("Missing API keys. Please check your .env file.")

os.environ["PINECONE_API_KEY"] = PINECONE_API_KEY
os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY

# ---- Load Pinecone Embeddings & Retriever ----
embeddings = download_HF_embeddings()
index_name = 'mentalcarebot'

docsearch = PineconeVectorStore.from_existing_index(
    index_name=index_name,
    embedding=embeddings,
)
golden_retriever = docsearch.as_retriever(search_type="similarity", search_kwargs={"k": 3})

# ---- Load Gemini LLM ----
try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-pro",  
        temperature=0.4,
        google_api_key=GEMINI_API_KEY,
        max_output_tokens=80
    )
except Exception as e:
    print(f"Error initializing Gemini LLM: {e}")
    raise

# ---- Prompt Template ----
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a supportive mental health assistant. Your goal is to provide clear, helpful, and supportive answers to users' "
        "mental health concerns. Use retrieved information when available, but if no relevant context is found, use general knowledge. "
        "If a question is outside your scope, encourage the user to seek professional help. Give short, clear, and engaging responses. Use a new line for each point. Keep it brief and helpful."
    ),
    (
        "human",
        "User Question: {input}\nRelevant Information: {context}\nProvide a caring and helpful response:"
    )
])

# ---- Chains ----
question_answer_chain = create_stuff_documents_chain(llm, prompt)
rag_chain = create_retrieval_chain(golden_retriever, question_answer_chain)

# ---- Predefined Recommendations for MRI classes ----
MRI_RECOMMENDATIONS = {
    "No Impairment": {
        "description": "The scan shows no visible signs of cognitive impairment. Your brain health appears normal.",
        "recommendation": "Continue with a healthy lifestyle and regular checkups."
    },
    "Mild Impairment": {
        "description": "The scan indicates mild signs of cognitive impairment. This may indicate early signs of memory decline.",
        "recommendation": "Consider regular cognitive exercises and consult a neurologist if symptoms persist."
    },
    "Very Mild Impairment": {
        "description": "There are very mild signs of cognitive decline, but it may not significantly impact daily life.",
        "recommendation": "Maintain a healthy diet, stay physically and mentally active, and monitor symptoms regularly."
    },
    "Moderate Impairment": {
        "description": "Moderate signs of cognitive impairment detected. It may indicate a potential neurological condition.",
        "recommendation": "Schedule an appointment with a neurologist for a detailed evaluation and consider cognitive therapy."
    }
}

# ---- Routes ----

@app.route("/")
def index():
    """Render the main landing page."""
    return render_template('bot.html')


@app.route("/chat", methods=["POST"])
def bot():
    """Chat endpoint for text-based interactions."""
    data = request.get_json()
    msg = data.get("message", "").strip().lower()

    print("User Input:", msg)

    restricted_topics = ["sports", "movies", "technology", "coding", "history", "politics"]
    if any(topic in msg for topic in restricted_topics):
        return jsonify({"response": "I specialize in mental health topics. Please ask something related to mental well-being."})

    greetings = ["hello", "hi", "hey", "hola", "namaste", "yo"]
    if msg in greetings:
        return jsonify({"response": "Hello! How are you feeling today?"})

    try:
        retrieved_docs = golden_retriever.invoke(msg)

        if not retrieved_docs:
            print("⚠️ No relevant context found in Pinecone.")
            response = llm.invoke(msg)
        else:
            print("✅ Retrieved Documents from Pinecone:")
            for doc in retrieved_docs:
                print(f"ID: {doc.metadata.get('id', 'Unknown')} | Content: {doc.page_content[:200]}...")
            retrieved_texts = "\n".join([doc.page_content for doc in retrieved_docs])
            response = rag_chain.invoke({"input": msg, "context": retrieved_texts})

        if isinstance(response, dict):
            reply = response.get("answer", "").strip()
        else:
            reply = "Sorry, I couldn't generate a response."

        # Clean the response
        reply = re.sub(r"[*_]+", "", reply)
        reply = re.sub(r"\n\s*\n", "\n", reply)

        # Truncate to 4 sentences
        sentences = re.split(r"(?<!\w\.\w)(?<=\w[\w)])\. ", reply)
        truncated_reply = ". ".join(sentences[:4]).strip()

        return jsonify({"response": truncated_reply})

    except Exception as e:
        print(f"Error during response generation: {e}")
        return jsonify({"response": "Sorry, an error occurred while processing your request."})


@app.route("/image-predict", methods=["POST"])
def image_predict():
    """MRI image classification endpoint."""
    try:
        data = request.get_json()
        image_data = data.get("image")

        # Decode base64 image
        image_bytes = BytesIO(base64.b64decode(image_data.split(",")[1]))
        image = Image.open(image_bytes).convert("RGB")

        # Perform prediction
        class_name = PredictImg(image)  
        confidence = ConfidenceScore(image) 

        # Get diagnosis details
        diagnosis = MRI_RECOMMENDATIONS.get(class_name, {
            "description": "No description available.",
            "recommendation": "No recommendation available."
        })

        return jsonify({
            "class": class_name,
            "confidence": f"{confidence:.2f}%",
            "description": diagnosis["description"],
            "recommendation": diagnosis["recommendation"]
        })

    except Exception as e:
        print(f"Error during image prediction: {e}")
        return jsonify({
            "class": "Error",
            "description": "Failed to analyze image.",
            "recommendation": "Please try again later."
        })


# ---- Run the Server ----
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=8080, debug=True)
