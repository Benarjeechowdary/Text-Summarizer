from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.prompts import PromptTemplate
from langchain_classic.chains import LLMChain
from langchain_groq import ChatGroq   # or use ChatGroq / Gemini
from dotenv import load_dotenv

load_dotenv()


llm =ChatGroq(model="llama-3.3-70b-versatile")

# 🧩 Step 2: Define Prompts

# Chunk-level summary prompt (MAP)
map_prompt = PromptTemplate(
    input_variables=["text"],
    template="""
Summarize the following text in 3-5 concise sentences.

Instructions:
- Focus on the main event, people, organizations, and outcomes.
- Preserve important dates and numbers.
- Do not introduce new facts or assumptions.
- Do not overemphasize background information.
- Keep the summary neutral and factually accurate.

Text:
{text}

Summary:
"""
)

# Final summary prompt (REDUCE)
reduce_prompt = PromptTemplate(
    input_variables=["text"],
    template="""
Create a final summary from the chunk summaries.

Instructions:
- Focus only on the main event/topic.
- Remove duplicate information.
- Preserve important dates, numbers, people, and organizations.
- Keep the summary factual and neutral.
- Do not include unnecessary background details.
- Write 3-5 concise sentences.

Chunk Summaries:
{text}

Final Summary:
"""
)

# 🧩 Step 3: Create Chains
map_chain = LLMChain(llm=llm, prompt=map_prompt)
reduce_chain = LLMChain(llm=llm, prompt=reduce_prompt)

# 🧩 Step 4: Function to summarize large text
def summarize_large_text(text):

    if len(text)<1000:
        return map_chain.invoke({"text": text})["text"]
    
    # 🔹 Split text into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1500,
        chunk_overlap=200
    )
    
    chunks = splitter.split_text(text)

    print(f"Total chunks created: {len(chunks)}")

    # 🔹 Map Step: Summarize each chunk
    summaries = []
    for chunk in chunks:
        summary = map_chain.run(chunk)
        summaries.append(summary)

    # 🔹 Reduce Step: Combine summaries
    combined_text = "\n".join(summaries)
    final_summary = reduce_chain.run(combined_text)

    return final_summary


# 🧪 Step 5: Test
if __name__ == "__main__":
    text=input("Please enter text:")
    result = summarize_large_text(text)
    print("\nFinal Summary:\n", result)